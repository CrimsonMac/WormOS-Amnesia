#!/bin/bash
# Publish the core package repository: out/repo (index, index.sig, the
# packages and their deltas, made here by make-deltas.sh) and out/sources
# (from scripts/source-archives.sh) become the assets of the release "core"
# of the public packages repository, the URL in /etc/wh/repo. Assets no longer in either folder are removed, so the
# release always holds exactly one repository state.
#
# Needs the GitHub CLI (gh), logged in with write access to $PACKAGES_REPO.
#
# Usage: scripts/publish-repo.sh

. "$(dirname "$0")/env.sh"

PACKAGES_REPO=${PACKAGES_REPO:-CrimsonMac/wormos-packages}
TAG=core

command -v gh > /dev/null || die "gh is missing (the GitHub CLI)"
[ -f "$REPO/index" ] && [ -f "$REPO/index.sig" ] || die "no signed index in $REPO"
[ -f "$OUT/sources/SHA256SUMS" ] || die "no source archives (run scripts/source-archives.sh)"
grep -qF "github.com/$PACKAGES_REPO/releases/download/$TAG/" \
	"$WORMOS_ROOT/recipes/wh/recipe" || die "/etc/wh/repo does not point at $PACKAGES_REPO"

if ! gh release view "$TAG" -R "$PACKAGES_REPO" > /dev/null 2>&1; then
	msg "Creating the release $TAG"
	gh release create "$TAG" -R "$PACKAGES_REPO" --title "Core packages" \
		--notes "The WormOS core package repository, used by wh. Source archives (*.src.tar) hold each package's recipe and upstream sources."
fi

# A package already published under the same name (version and release)
# stays as published: released images hold an index with its SHA-256, and
# different bytes for it would make wh refuse it there ("does not match
# the package index") until their index is updated. A rebuild of an
# unchanged package may have different archive timestamps. Compare all
# candidate files before replacing any local archive or uploading anything.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
gh api "repos/$PACKAGES_REPO/releases/tags/$TAG" --paginate \
    --jq '.assets[] | .name + " " + (.digest // "")' > "$tmp/assets"
declare -A published
while read -r name sum; do
    [[ $sum =~ ^sha256:[0-9a-f]{64}$ ]] || die "missing digest for $name"
    published[$name]=${sum#sha256:}
done < "$tmp/assets"
(cd "$OUT/sources" && sha256sum --quiet -c SHA256SUMS)
kept=0
for f in "$REPO"/*.wpkg; do
	name=$(basename "$f")
	sum=${published[$name]:-}
	[ -n "$sum" ] && [ "$sum" != "$(sha256sum "$f" | cut -c1-64)" ] || continue
	for try in 1 2 3; do
		gh release download "$TAG" -R "$PACKAGES_REPO" -p "$name" -O "$tmp/$name" \
			--clobber && break
		[ "$try" = 3 ] && die "cannot download the published $name"
		sleep 10
	done
	[ "$(sha256sum "$tmp/$name" | cut -c1-64)" = "$sum" ] || die "the published $name does not match its digest"
	python3 "$WORMOS_ROOT/scripts/compare-package.py" "$tmp/$name" "$f"
	kept=$((kept + 1))
done
if [ "$kept" -gt 0 ]; then
	for f in "$tmp"/*.wpkg; do mv "$f" "$REPO/"; done
	msg "Kept $kept published packages whose version did not change; writing the index again"
	"$WORMOS_ROOT/tools/wrepo" --index-only
fi

# Deltas against the packages published now (only the files that changed).
"$WORMOS_ROOT/scripts/make-deltas.sh"

shopt -s nullglob
local_files=("$REPO"/*.wpkg "$REPO"/*.wdelta "$REPO/index" "$REPO/index.sig" "$OUT/sources"/*)
remote=("${!published[@]}")

# GitHub's upload endpoint sometimes times out: try each file a few times.
upload() {
	local try
	for try in 1 2 3; do
		gh release upload "$TAG" -R "$PACKAGES_REPO" --clobber "$@" && return 0
		msg "Upload failed (attempt $try), trying again"
		sleep 10
	done
	die "could not upload $*"
}

# Packages first, the index and its signature last: a client never sees an
# index naming packages that are not there yet.
n=0
for f in "${local_files[@]}"; do
	name=$(basename "$f")
	case $name in index|index.sig) continue ;; esac
	[ "${published[$name]:-}" = "$(sha256sum "$f" | cut -c1-64)" ] && continue
	upload "$f"
	n=$((n + 1))
done
msg "Uploaded $n changed files of ${#local_files[@]}"
upload "$REPO/index" "$REPO/index.sig"

# Redirects for the unsigned URLs can still serve the old index for
# several minutes. Retain its packages until both new files are visible.
if [ "${#remote[@]}" -gt 0 ]; then
	url="https://github.com/$PACKAGES_REPO/releases/download/$TAG"
	for try in {1..20}; do
		if curl -fsSL --max-time 30 "$url/index" -o "$tmp/index" &&
		   cmp -s "$REPO/index" "$tmp/index" &&
		   curl -fsSL --max-time 30 "$url/index.sig" -o "$tmp/index.sig" &&
		   cmp -s "$REPO/index.sig" "$tmp/index.sig"; then
			break
		fi
		[ "$try" -lt 20 ] || die "new index not visible yet; retained previous assets"
		sleep 15
	done
fi

declare -A keep
for f in "${local_files[@]}"; do
	keep[$(basename "$f")]=1
done
for name in "${remote[@]}"; do
	[ -n "${keep[$name]:-}" ] && continue
	msg "Removing $name"
	gh release delete-asset "$TAG" "$name" -R "$PACKAGES_REPO" -y
done
msg "Published to https://github.com/$PACKAGES_REPO/releases/tag/$TAG"
