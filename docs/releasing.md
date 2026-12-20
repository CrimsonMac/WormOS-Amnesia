# Releasing

How a WormOS release is made, step by step, and how WormOS Amnesia
follows it. The mechanics of each script are in
[internals.md](internals.md#releases) and [building.md](building.md).

## When to release

Release when something significant lands, when enough has changed, or
when asked. Version numbers: `1.N` for a release with new features, `1.N.M`
for a fix release. Every package change must be published to the package
repository, or installed systems cannot get it, even without an image
release.

## How much to test

- **Major release** (the first number changes, such as 2.0): every suite.
  That means boot, desktop, wormholes, apps, VM, ISO, encrypted ISO,
  Secure Boot, deltas, the upgrade from the previous release, and every
  release-image test.
- **Minor release** (such as 1.22 or 1.21.1) or work without a release:
  targeted tests of what changed, plus the release-image checks listed
  below. Run a full suite anyway when asked to, or when a change touches
  many parts of the system.

The suites and their `make` targets are listed in
[building.md](building.md). They run in QEMU with KVM; never test `wh` on
the build host, because it writes fixed system paths.

## WormOS, step by step

All build commands run in the build container (see building.md); `gh`
runs on the host. For a rootless Distrobox where sudo is blocked,
export `WORMOS_IMAGE_ROOT=podman` in the build shell before running
`make release` or `make release-amnesia`. See
[image assembly in Distrobox](building.md#image-assembly-in-distrobox).
Signing and publishing still run as the normal user.

1. **Raise versions.** Every changed package needs a higher `release=` in
   its recipe, or installed systems keep the old one (wh compares version
   and release). For an image release also raise `recipes/base-files`
   (`version=`) and set `VERSION`, `VERSION_ID` and `PRETTY_NAME` in
   `recipes/base-files/files/etc/os-release`. `scripts/release.sh` refuses
   to run when os-release does not match.
2. **Update the docs** in the same commits as the changes (see
   [development.md](development.md)), and add the release to
   [history.md](history.md).
3. **Build and test the development image** (`make image iso`, then the
   tests the depth rule asks for).
4. **Publish the package repository first:** `make sources` in the
   container, then `scripts/publish-repo.sh` on the host. Never run
   `make publish-repo` on the host (it rebuilds, and the host lacks the
   build tools). Never publish while a test is fetching the index. Wait
   until `scripts/check-package-repo.sh` reports "consistent"; GitHub's
   download URLs can serve the old file for a few minutes.
5. **Build the release images:** `make release VERSION=X` writes the ISO,
   the Barebones ISO, the qcow2 and a signed `SHA256SUMS` to
   `out/release`.
6. **Test the release images:** `tests/desktop-test.py --release`, both ISOs
   with `tests/iso-test.py --release` (also `--encrypt` on standard), the Barebones edition test, Secure Boot
   `--release`, and `make test-upgrade FROM=out/old/wormos-PREV.qcow2`
   (the previous release's qcow2 is kept in `out/old`).
7. **Tag and release:** commit, tag `vX`, push, then create the GitHub
   release with the files from `out/release` and release notes. Draft the
   notes in `build/notes-X.md`, not only in a temporary folder.
8. **Watch the GitHub release tests** (`release-tests.yml` runs on the tag)
   until they pass.
9. **Keep the previous image:** replace the qcow2 in `out/old` with the new
   one for the next upgrade test, and delete the local release files you no
   longer need.

The signing keys live outside the repository and must never be committed:
the package and checksum key `~/.config/wormos/core.key` (public half
`keys/core.pub`, `keys/core.pem`) and the Secure Boot key
`~/.config/wormos/secureboot.key` (certificate `keys/secureboot.crt`).

## WormOS Amnesia

Amnesia follows **every** WormOS release with the same version number,
without being asked.

1. In the Amnesia checkout: `git fetch upstream && git merge upstream/main`.
   WormOS removed Amnesia's files long ago and the fork merged that with
   `-s ours`; if WormOS touches those paths again, check the merge.
2. Adapt what Amnesia's promises need (its plan is in Amnesia's
   `docs/amnesia.md`). Amnesia-specific work goes into the fork;
   mechanisms any edition could use go into WormOS first.
3. Raise `recipes/wormos-amnesia` if it changed, and the os-release
   version.
4. Build: `make iso-amnesia` for testing, `make release-amnesia VERSION=X`
   for the release ISO.
5. Test:
   - **Same as WormOS** (nothing Amnesia-specific changed): a build, the
     Amnesia edition test and a release ISO check.
   - **Amnesia changed** (its own changes or adaptations, or a release of
     Amnesia alone): the long tests. That means the dev edition test, the
     `--skew -48` run where time matters, the release test, the update test
     from the previous Amnesia ISO (kept in `out/old`), a USB update and
     reboot with `python3 tests/amnesia-usb-test.py`, and anything that
     touches the change.
6. Fetching upstream brings WormOS's `vX` tag into the fork. Delete it
   locally, tag the fork's own commit, and push the tag normally (a forced
   tag push is refused).
7. `scripts/publish-amnesia.sh VERSION NOTES` creates the release with the
   ISO, `SHA256SUMS`, `amnesia.update` and its signature, and
   `amnesia.latest`. Check the downloaded release with
   `scripts/check-amnesia-release.sh DIR`, and check that
   `releases/latest/download/amnesia.latest` names the new version.
8. Watch Amnesia's `amnesia.yml` workflow on the tag.

Amnesia has no package repository of its own; its images use WormOS's.
