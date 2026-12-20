# Changes since the last release

Work in progress since the last release (1.21). Every change adds a line
here: what was done, why, how it was tested, and what is left. At release
time these entries move into [docs/history.md](docs/history.md). See
[docs/development.md](docs/development.md) for the rules.

## In progress

Claim an area here before starting work on it. Name the files or parts,
the goal, and the date. Remove the entry when the work is done.

- 2026-12-20 CrimsonMac: 1.21.1 release, packaging, update recovery, workflows, tests and documentation.

## Done

- 2026-12-20: Keep previous assets while GitHub refreshes redirects,
  bound checker downloads and test unknown upstream versions. Offline
  tests passed. Confirmed the signed 225-package repository through
  fresh and normal URLs after publication.

- 2026-12-20: Prepare 1.21.1. Compare package contents before replacing
  repacks, fix empty delta lists, ship 13 license texts and check sources
  and recommendations. Keep unresolved upstream versions visible. Test
  installed release disks and fail unavailable upgrades. Add read-only
  live ISO slots for recovery. Offline publication tests and the live
  repository check passed. Release and recovery tests in progress.

- 2026-12-20: Review 1.21 package and release coverage. Verified signed
  metadata, compared published digests and staged file lists, and checked
  workflow results. Document missing license files, incomplete update
  reporting and test gaps. Correct build requirements and source archive
  locations. Package and workflow fixes remain open.

- 2026-12-20: Added optional rootless Podman image assembly for Distrobox
  builds where NoNewPrivs blocks sudo. Tested local 1.21 release builds
  from existing packages, signature verification, failure cleanup, lint
  and QEMU (standard and Barebones live installs 19/19 each, Barebones
  12/12, Secure Boot 5/5). The default sudo path was not exercised here.
  No package changes or new release.

- 2026-12-20: Documentation of the whole project history and of the
  working rules: `docs/history.md`, `docs/decisions.md`,
  `docs/known-issues.md`, `docs/lessons.md`, `docs/releasing.md`,
  `docs/development.md` and this file. No code changes.
