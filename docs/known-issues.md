# Known issues and open work

Open problems, areas that were never tested, and planned work, as of 1.21
(2026-12-20). Remove an entry when it is fixed and mention the fix in
`CHANGES.md`; add one whenever something is found and left open.

## Open problems

- **Stale package contents (1.21).** The published `licenses-1.0-1.wpkg`
  lacks 13 files present in the staged build under
  `usr/share/licenses/{bluez,cryptsetup,device-mapper,iwd,json-c,poppler,popt,sbc}`.
  The eight individual packages also lack these texts. Raise the
  `licenses` release and check the resulting archive before publishing.
  In `scripts/publish-repo.sh`, published files replace changed builds of
  the same version before `scripts/make-deltas.sh` checks for stale
  versions. That check also covers only `localsrc` recipes. Compare
  staged contents before replacement, including generated packages.
- **Update reports can claim full coverage with unknown versions.**
  Issue #3 listed 12 unresolved lookups on 2026-12-20. The workflow
  closes the issue whenever zero packages are known to be behind, even
  if lookups failed. Track unknowns separately and keep the issue open
  until they are resolved.
- **Release test gaps.** Weekly ISO jobs stop after installation
  (`--live-only`), before booting the installed disk or unlocking LUKS.
  The upgrade job can pass with a warning and skip the test if packages
  are unavailable for an hour. Check the Test step in the job itself.
  The 2026-12-14 upgrade job did run and pass.

- **Outdated packages:** about 30 packages have newer upstream releases
  (issue #3, kept up to date weekly by the update workflow). The
  security-relevant ones were updated in 1.21. ncdu, xkeyboard-config and
  vim had no usable release archives when last checked.
- **Wine in `--vm` blackholes** prints harmless "XDG_RUNTIME_DIR is
  invalid" lines.
- **32-bit Windows programs** run only in `--vm` blackholes: namespace
  blackholes kill 32-bit system calls. Once `wine32` is installed, use
  `/usr/lib/wine/wine64` for 64-bit programs in namespace blackholes.
  There is no GUI for Wine in blackholes yet.
- **No GLX in Xwayland** (Mesa is built without it): programs that need
  GLX fail.
- **X11 has no isolation:** root's X11 programs get their own nested X
  server since 1.20, but every X11 program of the user shares one server.
- **Host compiler warnings:** `-Wformat-truncation` warnings in
  `src/wh/whc.c` with the host's GCC.
- **Snapshot integrity** is not anchored in hardware: root can rewrite
  manifests. Sealing (1.20) makes rewrites of past entries detectable, not
  impossible. TPM sealing was rejected (root can seal its own key).
- **Safe mode** lasts until a full restart (soft reboots keep the kernel
  command line). The panic state does not survive a reboot, by design.
- **Tor Browser:** the list of X11 stand-ins must grow if a new release
  imports more X11 symbols. Its signing subkey expires on 2028-11-28
  (refresh `recipes/tor-browser/files/tor-browser-developers.asc`). The
  browser is not sandboxed beyond Firefox's own sandbox. Real browsing
  through the system Tor in anonymous mode is not part of the tests.
- **Blackholes:** the VM terminal size is fixed at start; VM blackholes
  have one console (no joins); root's pasta stays uid 0.
- **Sound:** no RealtimeKit (PipeWire runs at normal priority), no sound on
  the login screen.
- **Accessibility:** no accessibility bus and no screen reader
  (`GTK_A11Y=none`). Translations are not planned yet.
- **Fontconfig cache** is built per user on first use.
- **Clock:** checked over HTTPS every 6 hours; there is no NTP.
- **ISO installer** copies a fresh system; changes made in the live session
  are not carried over.
- **Two small binaries** are in git history from an accidental early
  commit (now ignored).

## Never tested

- **Real hardware** beyond one laptop (HP Victus 15-fa0, 2026-11-27):
  other Wi-Fi and Bluetooth chips, Intel GPUs on real hardware, MokManager
  enrolment by hand on real firmware.
- **VMware** (unsupported since 1.5), **Hyper-V** drivers, **VirtualBox**
  guest drivers and shared folders.
- **Amnesia under Secure Boot** (same signed chain as the WormOS ISO).
- **`worm firmware`** (fwupd) on real hardware.
- **Real SPICE display resize** in virt-manager.

## Planned

- Intel hardware tests on a laptop over SSH, when one is available.
- Translations and accessibility (set aside on purpose for now).
- Remaining items from issue #3 in the next release.
- Amnesia's later stages (see Amnesia's `docs/amnesia.md`).
