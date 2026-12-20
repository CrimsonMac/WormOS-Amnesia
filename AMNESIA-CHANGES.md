# Amnesia changes since the last release

Amnesia-specific work since the last release (1.21). `CHANGES.md` comes
from WormOS through merges and is not edited here. Every Amnesia change
adds a line below saying what was done, why, how it was tested and what is
left. At release time these lines move into
[docs/amnesia-history.md](docs/amnesia-history.md). The rules are in
[docs/development.md](docs/development.md).

## In progress

Claim an area here before starting work on it. Name the files or parts,
the goal and the date. Remove the entry when the work is done.

- 2026-12-20 CrimsonMac: 1.21.1 release, packaging, update recovery, workflows, tests and documentation.

## Done

- 2026-12-20: Alternate verified USB images to retain a bootable system
  across interrupted updates. Clean temporary data, check capacity and
  serialize checks and writes. Synthetic tests passed 12/12. Added a
  guest USB update and reboot test. Release verification in progress.

- 2026-12-20: Document updater recovery and the limits of file-based
  tests. Verified signed 1.21 metadata and ran a synthetic download
  failure and retry (5/5 checks). Failed downloads retained memory.
  Cleanup and a full USB update and reboot test remain open.

- 2026-12-20: Merged rootless Podman image assembly for builds where
  sudo is blocked. Use `WORMOS_IMAGE_ROOT=podman make release-amnesia
  VERSION=X` in Distrobox (see [building.md](docs/building.md#image-assembly-in-distrobox)).
  Rebuilt 1.21 locally from existing packages, verified the checksums,
  update manifest and version signature, and passed 51/51 release checks
  in QEMU. No new release or Amnesia-specific changes needed.

- 2026-12-20: `docs/amnesia-history.md` and this file. WormOS's new
  documentation merged. No code changes.
