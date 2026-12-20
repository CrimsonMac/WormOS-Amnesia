# Project history

What was built, when, and why, release by release. Each entry lists the
requests that started the work, what changed, what was found and fixed on
the way, and the tests the release passed. For how things work today read
[internals.md](internals.md); for open problems read
[known-issues.md](known-issues.md); for the reasoning behind the big choices
read [decisions.md](decisions.md).

Dates are when the work landed. Test counts are "passed/planned"; a count
without a denominator means every check passed. Unless a line says
otherwise, tests ran in QEMU with KVM.

Amnesia (the live, forgetful edition) lives in its own repository,
[WormOS-Amnesia](https://github.com/CrimsonMac/WormOS-Amnesia), since
2026-11-21. It follows every WormOS release with the same version number;
its entries are folded in below.

## Before 1.0: the base system (2026-10-19 to 2026-10-21)

The project started as "newos" and was renamed WormOS on the first day.
Everything above the kernel is the project's own or built from source.

- **Phase 1, bootable base:** cross toolchain, worminit (the init system),
  the build system for a btrfs disk image, a kernel with a framebuffer
  console and anonymised build strings, zstd-compressed root, the first
  boot test.
- **Phase 2, snapshots and packages:** an initramfs that mounts a
  read-only root; `snap` with checksummed snapshots verified before a
  rewind, rewind entries in GRUB, rewinds as soft reboots (switch-root, the
  kernel keeps running); the `.wpkg` package format and a signed (Ed25519)
  repository; `wh`, the package manager, with staged system changes;
  `worm unlock`/`worm lock`; GnuPG and the Debian and Kali keyrings;
  **wormholes** (one container per foreign distribution, running its own
  package manager, commands exported to the host).
- **Phase 3, security baseline:** hardened kernel configuration; nftables
  firewall with default deny; namespace helpers shared between wormholes
  and **blackholes** (disposable sandboxes with seccomp and Landlock);
  sysctl and mount hardening, MAC randomisation, encrypted DNS (unbound over
  TLS); `worm panic`, safe mode, `worm status`; anonymous mode (all traffic
  through Tor).
- **Phase 4, graphics:** kernel modules, udev, firmware and seatd; Wayland
  libraries and Mesa without LLVM in the image; text rendering (freetype,
  harfbuzz, pango, Inter and Hack fonts); wlroots, labwc, foot, grim,
  swaybg; the desktop session with a console first-boot setup; the desktop
  test in QEMU; release images.

## 1.0 (2026-10-21)

First published VM images (qcow2 and a VMware bundle). Desktop on labwc
with the WormOS theme, idle memory about 75 MB with the desktop. Release
image desktop test 34/34.

The first round of user testing produced eight feedback items (graphical
first-boot setup, scaling on a 2K screen, left click opening the menu,
a richer desktop, a new wallpaper, the welcome text in every terminal,
slow installs, no cursor in VMware). All were fixed during phase 5; see the
1.1 entry.

## 1.1 (2026-10-22): phase 5, the desktop

- Desktop fixes from the feedback: left click no longer opens the menu,
  a greeting in every new terminal, a new wallpaper, the screen follows the
  VM window (wlroots patch, open-vm-tools for VMware), software cursor in
  VMware.
- D-Bus (system bus and a session bus per login) and XDG user folders.
- GTK 4 (Wayland only, own SVG renderer) with the WormOS GTK theme,
  gtk4-layer-shell, Adwaita icons and cursors, package hooks that rebuild
  shared caches.
- **worm-shell:** panel (launcher, task list, clock, snapshot, protection
  and network status, power menu with display scale), launcher overlay on
  Super, notification daemon.
- **Snapshots program** (timeline, comments, pins, restore, rewind) with a
  setuid helper that asks for the root password.
- **Graphical login and first-boot setup** (wormlogin and the GTK greeter).
- Sound: PipeWire, WirePlumber, a volume control in the panel.
- **Tor Browser:** first-run download with signature check, then (on
  request) its libraries in the image (GTK 3 Wayland-only, X11 client
  libraries, X11 stand-ins preloaded because libxul binds them at load).
- Faster wormhole installs: a SIGPIPE bug in wh's `run()` had sent every
  later wormhole install through a new Kali wormhole. First `htop` install
  under TCG went from 108 s to 71 s, the next install from 126 s to 5 s.

Tests: boot 216/216, desktop 86/86, Tor Browser (internet) 13/13, release
image desktop 86/86.

## 1.2 (2026-10-22)

VMware with 3D on looped at the login screen (wlroots rejected vmwgfx
buffers). Fixes: wormlogin falls back to the console setup after three
greeter failures; vmwgfx draws with pixman; the shipped VM has 3D off.
The core package repository became public in
[wormos-packages](https://github.com/CrimsonMac/wormos-packages) while the
OS repository stayed private. Make's command-line variables no longer leak
into package builds (`make release VERSION=1.2` had built zstd as 1.2).

Release image desktop 86/86; a public `wh install tcpdump` verified in
QEMU. Build caching followed on 2026-10-23: only packages whose inputs
changed are rebuilt.

## 1.3 (2026-10-28): terminal, clipboard, VMware

Work moved to WSL on Windows for a while to test VMware.

- zsh 5.9 with a hand-written configuration (history, completion,
  autosuggestions, syntax highlighting, prompt showing the snapshot and
  blackhole state), completions for snap, wh, bh and worm.
- Ctrl+Backspace deletes a word (foot sends `^W` instead of `^H`); Caps
  Lock unlocks on press (xkb option).
- `clip`: copy/paste command and a SPICE clipboard agent; VMware clipboard
  through the backdoor protocol.
- `wh search` finds Debian and Kali packages before their wormholes exist.
- VMware: clock fix, 3D through GLES with a vmwgfx DMA-BUF patch, BIOS
  boot, power button (ACPI fixed buttons got no device in 6.18.57).
- zsh had been built so that it never read terminfo (suggestions garbled
  every line).

Tests: boot 219/219, desktop 103/103, VMware test 51/51 in several
hardware configurations, QEMU on Windows 10/10.

## 1.4 (2026-11-11): preinstalled tools

Work moved to a CachyOS host with the build in a distrobox.

- Tor Browser ships in the image and is never run as root (a root terminal
  hands it to the owner of the session).
- Everyday tools preinstalled (bash, less, nano, vim, htop, tmux, git,
  OpenSSH client, rsync, archivers, file, tree, ncdu, jq, lsof, strace,
  WireGuard tools, SQLite, Python 3.13, nmap, binutils, tcpdump). The user
  accepted an image of 1 to 2 GB.
- `worm help`.
- Upgrades replaced `/etc/passwd`, `group` and `shadow` (base-files owns
  them): every account was lost. A keep-accounts hook fixed it, and the
  upgrade test (`make test-upgrade`) was written.
- Uploads only send changed packages and retry failures.

Tests: boot 255/255, desktop 103/103, upgrade 1.3 to 1.4 13/13.

## 1.5 (2026-11-15): ISO, kits, licence

- VMware dropped for now (cannot be tested here); releases ship a live ISO
  with an installer plus the qcow2.
- Security audit of blackholes, firewall, panic and anonymous mode: pty
  relay strips OSC 52, capability bounding set, seccomp socket allowlist,
  Landlock scopes, no ping replies, network only behind the firewall,
  tighter anonymous-mode output rules, panic finds every blackhole.
- Tool kits (`worm kit`, seven kits), `worm time` with tzdata and an HTTPS
  clock check, `worm passwd`, a panic button in the panel, a new logo.
- GPL-3.0-or-later, `SECURITY.md`, [legal.md](legal.md), third-party
  licence texts in `/usr/share/licenses`.

Tests: boot 288/288, desktop 103/103, ISO 36/36, upgrade from 1.4 13/13,
wormholes 41/41.

**1.5.1** (2026-11-16): the random MAC address cut the network on VMware
and on vmxnet3 cards; the MAC is kept there now. **1.5.2** (2026-11-17):
SPICE pointer and display size from the client; time zone and keyboard
layout search in the setup.

## 1.6 (2026-11-17): blackholes reworked

- Root's login shell is zsh, so the root terminal matches the user's.
- Blackholes: several sessions per blackhole, `--net` (pasta, LAN blocked)
  for disposable test environments, `--vm` (kvmtool microVM) against kernel
  escapes, `--from SOURCE`, limits for everyone (4096 tasks, half the
  memory, lower CPU weight, chosen after measuring), a filter on terminal
  escape sequences.
- Windows tooling: Wine in `--vm --from debian` and a `windows` kit.

Tests: boot 313/313, desktop 106/106, wormholes 50/50 after a fix,
upgrade from 1.5.2 14/14.

## 1.7 (2026-11-21): editions

- GNU coreutils, grep, sed, gawk, findutils, diffutils, patch, 7zip, zip,
  wget, iproute2 and more network and USB tools.
- wh lets BusyBox applets give way to full commands and take them back on
  removal.
- **Editions:** standard, **Barebones** (system only; `worm kit install
  basic` adds the tools) and **Amnesia** (live only, Tor from boot, root
  locked).
- Tor never started at boot in anonymous mode (loopback came up after it):
  fixed with `02-loopback`.

Tests: boot 325/325, desktop 106/106, upgrade from 1.6 14/14, editions
tests for Barebones and Amnesia, release ISOs.

## 1.8 to 1.10 (2026-11-21)

**1.8:** Amnesia moved to its own repository. wh gained *recommends*, a
declined list and edition packages, so upgrades bring new programs. New
packages (btop, mc, fastfetch, gdb, yara, ssdeep, smartmontools and
others). `worm anon bridges` with the default bridges from Tor Browser.
Build-path leaks fixed in several packages.

**1.9:** a serial console glitch fixed (worminit waits 1 s before
respawning). wh live mode and a setuid user helper so Amnesia's live user
can install without root. Amnesia's `amnesia-update` (zsync-like, signed
manifest). More packages (bc, screen, aria2, ngrep, macchanger, torsocks,
proxychains-ng, nethogs, ffmpeg, sqlmap and others). Found at release:
Amnesia's image index was signed after the published one, so wh refused the
published index; the image index is now signed with date 0.

**1.10:** both repositories made public after a review and history
rewrite. Amnesia updates come from WormOS-Amnesia's own releases. Amnesia
1.10: keyboard layout on the start screen, no microphone or camera, an
update notice, no longer a preview; memory encryption dropped (the key sat
in the same RAM). Tor isolates streams by destination; `worm time sync`
takes the clock from Tor's skew reports while Tor cannot connect.

GitHub Actions were added after 1.10: CI (lint, GCC and Clang builds, unit
tests), release tests on tags and weekly, package repository check,
upstream update check, and Amnesia's own workflows.

## 1.11 and 1.11.1 (2026-11-22)

- 26 package updates and Linux 6.18.64.
- wh: parallel downloads, file deltas (`.wdelta`), unchanged files left in
  place.
- Amnesia: grey start screen, updater writes only changed 64 KiB pieces,
  8 KiB blocks (63% reused from 1.10 instead of 30%).
- **1.11.1:** `wh install ghidra` failed (wormholes leave out man pages, so
  `update-alternatives` broke Java's setup); wh repairs a wormhole before
  each change and retries once. Rendering bands in virt-manager turned out to
  be SPICE 2D, not WormOS; the session now detects virgl and the guide
  recommends OpenGL. wh's own release had not been raised, so upgraded
  systems kept the old wh; the delta script now refuses that.

## 1.12 (2026-11-22): XWayland and window management

- XWayland 24.1 and the X libraries it needs (Ghidra and other Java and X11
  programs open windows).
- Snapping: corner and edge regions, thirds, resistance, Super+arrow
  tiling, Super+F, Super+C.
- Display scales below 100% (75, 80, 90%) for large screens.
- NVIDIA and iGPU rendering for QEMU's OpenGL documented (libvirt hides
  `/dev/nvidia*` unless `qemu.conf` allows it).
- After 1.12: the tool-menus package (Kali-style menu sections for every
  tool) and a rewritten launcher.

## 1.13 (2026-11-24): an app runtime for wormholes

Request: most programs from kits failed to open or to open their terminal;
fix it generally, not per program.

- whc app environment (fallbacks for Qt, GTK, Java), runtime rules,
  documentation kept where programs need it, a FIFO bridge for `pkexec`,
  `sudo` and `xdg-open` to leave a wormhole, exports for metapackages and
  alternatives, MIME cache, generated entries for command-line packages.
- `worm kit install A B` and `all`.
- `tests/apps-test.py` (`make test-apps`) starts every desktop entry and
  every exported command in a real session.
- After release, `worm kit install all` failed on 1.13: every `make repo`
  repacked packages with new bytes and the republish replaced same-version
  packages. wpack became reproducible, and publishing keeps any published
  package with the same file name.

Tests: boot 345/345, desktop 110/110, upgrade 1.12 to 1.13 21/21, apps
566/566.

## 1.14 and 1.14.1 (2026-11-25): VMs and settings

- `worm vm` detects the hypervisor and applies base settings per
  hypervisor (renderer, cursor, scale, I/O tuning, shared folders); an own
  QEMU guest agent without exec or file commands; `worm hostname`;
  VirtualBox guest drivers (untested).
- **Settings program** (ten pages) with a setuid helper; quick-settings
  tiles; launcher quick actions; WormOS-style icons for the tools.
- Amnesia 1.14: shares and the guest agent off, its own wallpaper.
- **1.14.1:** version shown on the login screen; safe actions (status,
  bridges, new circuits, panic) work without root where root is locked;
  Amnesia's own desktop menu.

Tests: VM test 34/34, desktop 116/116, upgrade 1.13 to 1.14 21/21;
Amnesia release 36/36.

## 1.15 (2026-11-26)

Tor controller socket (users never reach it), `worm anon new-circuits`, Tor
progress and a "New Tor circuits" button in the panel. Amnesia:
`60-amnesia.conf` sysctls, Super+Shift+Escape powers off at once, a guide
section on what Amnesia cannot protect against.

## 1.16 (2026-11-26): easier to use

- CI: actions pinned to commits, actionlint and ShellCheck, sanitizer job,
  CodeQL, run summaries, upgrade job in the release tests.
- **Welcome**, **Files** and **Software** programs; update notices.
- Setuid helpers passed the caller's umask to root programs (found by
  CodeQL): every helper sets `umask(022)`.

## 1.17 (2026-11-27): the big feature round

`bh --gui` (Wayland with wp-security-context), thumbnails and drag and drop
in Files, a Viewer and a Text Editor, Wi-Fi (iwd), Bluetooth (BlueZ),
**encrypted installs** (LUKS2), the initramfs rebuilt on the target, live
application of pure additions, wormholes in snapshots, `worm anon bridges
auto`, admins confirm with their own password, **signed SHA256SUMS**,
**Secure Boot** (Debian shim and GRUB with WormOS's own SBAT entry),
reproducible IDs and dates. coreutils linked libgmp without declaring it,
which broke Barebones and Amnesia; fixed.

Tests: ISO with encryption 42/42, Secure Boot 7/7 and 5/5, release desktop
133/133, upgrade 1.16 to 1.17 21/21.

## 1.18 (2026-11-27): first real hardware

Tested on an HP Victus 15 laptop from a USB stick. Added: MediaTek MT7921
Wi-Fi and Bluetooth, Realtek network firmware, Intel SOF audio, webcam
driver, I2C touchpad, HP WMI keys, backlight control, a sound menu by
outputs rather than nodes (speakers and headphones both selectable, live
updates, readable names), the **lock screen** with a 10 s lid grace period,
release hardening (no GRUB editing, no rescue shell), BusyBox `passwd` with
yescrypt, an idle discrete GPU put into D3cold.

## 1.19 (2026-11-28): security sweep

Code-scanning alerts cleared (0 open). Password checks lock per user across
all helpers with escalating waits; BusyBox `su`/`login` use the same lock
and accept yescrypt; homes are 0700; BlueZ D-Bus policy restricted to
wheel; sshd tightened; the live user cannot remove the edition's packages.

## 1.20 and 1.20.1 (2026-11-28 to 2026-11-29)

- **Deferred restarts:** package changes queue up and wait for `worm
  restart` (panel button and notification); changes that touch nothing
  running apply live. The snapshot is taken before a live change.
- **Sealed snapshots** (forward-secure Ed25519 chain), timed snapshots,
  snapshot export and import, a fresh filesystem UUID per install.
- Fuzzing of parsers of untrusted input (found two blackhole output filter
  bypasses, fixed).
- Root's X11 programs get an X server of their own; private wormhole homes;
  blackhole disk limits; zram; `worm firmware`.
- **1.20.1:** root writes into wormholes resolve paths inside the wormhole
  (`openat2` with `RESOLVE_IN_ROOT`), found by CodeQL.

## 1.21 (2026-12-10): full check of both systems

Request: make Windows programs run in VM blackholes, check the
repositories, go through every program on WormOS and Amnesia.

- Windows programs in `--vm` blackholes: kvmtool's 9p server used the inode
  number alone as the file ID; blackhole folders are btrfs subvolumes since
  1.20 and every subvolume root has inode 256, so the guest took the
  wormhole's `/usr` for `/` and Wine looked in `/share/wine`. Patched
  kvmtool to put the device in the ID.
- Installing fwupd ran Debian's udev and systemd scripts against the real
  `/dev`, which broke `/dev/kvm` until the next boot. Package scripts in
  wormholes now get a private `/dev` and a read-only `/sys`.
- wh cut recommends lists at 512 bytes; the standard list had reached 513,
  so `tool-menus` was never installed. The limit is now 4096 and longer
  lists are refused.
- Terminal programs whose options start with a dash (ncdu) failed to open
  from the menu.
- Live changes rewrote unchanged files; they now stay in place.
- The weekly release test had failed since 1.20.1 (the upgrade test did not
  expect deferred restarts); fixed.
- Updates: Linux 6.18.67, tor 0.4.9.18, Tor Browser 16.0.4, OpenSSL 3.5.10,
  expat 2.11.0, xz 5.8.5, libpcap 1.11.1.

Tests: boot 396, desktop 137/137, wormholes 60/60, apps 585/585, VM 34/34,
ISO 38/38, encrypted ISO 44/44, Secure Boot 7/7, deltas 14/14; release
desktop 137/137, ISOs 19/19 each, Barebones 12/12, Secure Boot 5/5,
upgrade 1.20.1 to 1.21 22/22. Amnesia: dev 53/53, clock skew 54/54,
release 51/51, update 4/4.

## 1.21.1 (2026-12-20): package publication and live recovery

- Reviewed all three repositories. Restored 13 license texts in eight
  directories and corrected build requirements and source locations.
  The publisher compares all package contents before reusing a published
  archive. It waits for the index and signature before removing obsolete
  assets. An empty set of deltas no longer empties the index.
- Extended checks for recommended dependencies, source and tool checksums,
  unresolved upstream versions, unavailable upgrades and installed release
  boots. Added read-only alternate live images for Amnesia.
- Documented project history and development rules. Added optional
  rootless Podman image assembly and used it for both editions. The
  default sudo path was not tested.

The published index and GitHub asset metadata agreed for 225 packages.
Three offline publication and reporting tests passed, including content,
permissions, links, metadata and timestamp cases. Verified the empty delta
case separately. QEMU release desktop 137/137, standard and Barebones
installs 38/38 each, encrypted 44/44, Barebones edition 12/12, Secure Boot
5/5 and upgrade from 1.21 with full packages and deltas 23/23 each.
