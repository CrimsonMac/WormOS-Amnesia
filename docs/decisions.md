# Design decisions

The choices that shape WormOS, with the date they were made and the
reason. Treat them as settled: change one only on purpose, and record the
change here with its date and reason. The history of how each was carried
out is in [history.md](history.md).

## Vision

An OS its user can call their own, not a copy of a distribution: a Linux
kernel, and above it our own init, package manager, snapshots, first boot
and desktop shell. The system is immutable and read-only with snapshots as
the headline feature, so its user never fears breaking it. It targets
people who need a safe box to test programs, write code or analyse
malware and then go back one snapshot. Hardened, firewall on by default,
Tor built in. Risky work runs in sandboxes that cannot reach the host or
its snapshots. A polished but light Wayland desktop (idle memory goal
300 to 400 MB). Usable out of the box beats tiny: an image of 1 to 2 GB is
acceptable (2026-11-11). Four pillars: **testing, secure, reversible,
isolated**. Theme: wormholes.

## Core decisions

1. **Btrfs subvolumes** for snapshots; the root is mounted read-only;
   package generations are snapshots.
2. **System and home snapshots are separate** (`--system` by default,
   `--home`, `--all`).
3. **Rewind is a soft reboot** through worminit (switch-root; the kernel
   keeps running).
4. **Snapshot protection in layers, with honest limits:** `@snapshots` is
   never mounted, every snapshot has a manifest verified at boot, rewinds
   can happen from the boot menu before userland, snapshots can be
   exported. Since 1.20 snapshots are also sealed (forward-secure chain).
   The real answer to malware is isolation.
5. **Blackholes** (`bh`): disposable sandboxes on namespaces, seccomp and
   Landlock, with a microVM mode (`--vm`) against kernel escapes.
6. **Tool kits** install into wormholes and share a workspace with the
   user.
7. **Firewall:** nftables with our own frontend (`worm fw allow 22`),
   default deny inbound. No ufw.
8. **Tor:** `tor` in core; Tor Browser ships in the image (since 1.4);
   `worm anon` sends everything through Tor.
9. **glibc**, not musl.
10. **Hardening:** LUKS in the installer (since 1.17), MAC randomisation,
    encrypted DNS, hardened kernel configuration, no telemetry, Landlock.
11. **Names:** `snap` for snapshots, system features under `worm`, `wh` for
    packages, `bh` for blackholes.
12. **Two package layers:** our signed core repository (built from source,
    Ed25519, static hosting) and **wormholes**, one container per foreign
    distribution running its own package manager with commands exported to
    the host. Foreign `.deb` files never go into the base system.
13. **Core repository contents:** the base system and desktop, everyday
    command-line tools, and tools that need host access or special
    permissions (wireshark's dumpcap, nmap, tcpdump, aircrack-ng, iw,
    WireGuard, OpenVPN, tor), with capabilities and groups declared in
    recipes. Every recipe must be kept patched, so additions are
    deliberate.
14. **Minimal ISO:** what is needed to boot and run plus the desktop;
    everything else via `wh install`. (Since Barebones exists, 2026-11-21,
    the standard edition may carry more tools.)
15. **Source order:** core, then Debian stable, then Kali as a fallback.
    `wh install --from SOURCE PKG` forces one. Wormholes are convenience,
    not security (they share the home folder); untrusted code belongs in a
    blackhole.
16. **Transactional installs:** wh installs into a copy of `@` and
    activates it, snapshotting first. This gives `wh undo`, `--try` and
    automatic snapshots. Since 1.20 the activation waits for a restart the
    user chooses; changes that touch nothing running apply live.
17. **`worm unlock` / `worm lock`:** a bind remount, no reboot. A guard
    against accidents, not a security boundary.
18. **Seamless wormhole programs:** exported commands, desktop entries,
    icons, MIME data; host network (so the firewall, DNS and anonymous mode
    cover them); host fonts and themes; trimmed installs; `wh upgrade`
    upgrades wormholes too. Kernel modules, drivers, daemons and deep host
    tools belong in core.
19. **Phase 3 approach (2026-10-20):** namespaces first, microVM later;
    `nft` built from source; Landlock before AppArmor; encrypted DNS with
    unbound.
20. **Unprivileged user namespaces stay on** (wormholes and blackholes rely
    on them; seccomp and Landlock confine what runs inside); **io_uring is
    off** system-wide (2026-10-20).
21. **Graphics (2026-10-21):** Intel GPUs and VMs only (no AMD or NVIDIA
    drivers). Mesa without LLVM in the image: iris, crocus, virgl, svga,
    softpipe. No Vulkan on the host for now. Standard udev (eudev).
    XWayland since 1.12.
22. **UI toolkit (2026-10-21):** GTK 4 with our own CSS theme (no
    libadwaita) for every WormOS program; the panel through
    gtk4-layer-shell. All programs are ours, in C.
23. **Tor Browser runtime (2026-10-22):** its libraries are core packages
    (GTK 3 Wayland-only, ATK, X11 client libraries) shipped in the image;
    the browser itself is bundled since 1.4.
24. **VMware unsupported for now (2026-11-15):** it cannot be tested here.
    Releases ship an ISO and a qcow2. The kernel's VMware drivers stay.
25. **Licence (2026-11-15):** WormOS's own code is GPL-3.0-or-later;
    third-party licence texts ship in `/usr/share/licenses`.
26. **Blackholes 1.6 (2026-11-17):** root's terminal uses the same zsh as
    users; blackholes take several sessions, `--net` for disposable test
    environments (not for malware), `--vm` against kernel escapes, limits
    for everyone (4096 tasks, half the memory, CPU weight 50, after
    measuring 1022 threads at most), Windows malware analysis through Wine
    in `--vm --from debian` and a `windows` kit.
27. **Editions (2026-11-21):** standard, **Barebones** (system only; `worm
    kit install basic` adds the tools) and **Amnesia** (Barebones plus Tor
    and Tor Browser, live only, forgets everything, Tor from boot and
    cannot be turned off, root locked, grey theme). Amnesia lives in its
    own repository and follows every WormOS release. Its plan and promises
    are in Amnesia's `docs/amnesia.md`.
28. **Repositories public (2026-11-21):** both source repositories are
    public; `wormos-packages` holds packages only. Amnesia's ISOs and
    update manifests live on WormOS-Amnesia's release page.
29. **Updates never restart by themselves (2026-11-28):** after a change
    that needs a restart the system says so (panel button, notification,
    welcome line) and waits.
30. **Lock screen (2026-11-27):** on every edition except Amnesia; closing
    the lid locks and suspends only after 10 s. Release images have no way
    around the password (no GRUB editing, no rescue shell); a lost password
    means a lost system. Test images may have back doors for testing.

## Command design

- `snap`: `now [-c]`, `list`, `rewind [ID]`, `diff`, `restore ID PATH`,
  `browse`, `delete`, `prune --keep N`, `pin`, `comment`, `verify`,
  `export`/`import`, `seal`, `auto on|off`, `auto timer hourly|daily|off`.
  The last snapshots also appear in GRUB.
- `wh` / `wormhole`: `install`, `remove`, `search`, `update`, `upgrade`,
  `history`, `undo`, `install --try` and `keep`, `reinstall`, `--from`,
  `--now`.
- `worm`: `fw`, `anon`, `kit`, `unlock`, `lock`, `status`, `panic`, `time`,
  `passwd`, `vm`, `hostname`, `firmware`, `restart`, `help`.
- `bh` / `blackhole`: `open [--net] [--gui] [--vm] [--from]`, `list`,
  `close`. Things go in, nothing escapes.
- A safe-mode boot entry: last known-good snapshot, network off.
- Everything in C, small, without dependencies where possible.

## Terminal and shell

foot with a WormOS theme; zsh with a hand-written configuration (no
frameworks, start under 50 ms); autosuggestions and syntax highlighting;
large shared history with prefix search on the arrow keys; Ctrl+Backspace
and Ctrl+Delete delete words; the prompt shows snapshot and blackhole state;
completions for snap, wh, bh and worm; key repeat 250 ms at 40/s; Caps Lock
unlocks on press.

## Process decisions

- **Testing depth (2026-11-24):** the full suites (boot, desktop,
  wormholes, apps, upgrade and every release image test) only for a major
  release; for minor releases or work without a release, targeted tests of
  what changed. Amnesia follows the same rule. See
  [releasing.md](releasing.md).
- **Amnesia follows every WormOS release (2026-11-25)** with the same
  version number; see [releasing.md](releasing.md).
- **Releases need no extra approval:** release when something significant
  lands, when enough has changed, or when asked.
- **Documentation is part of every change (2026-12-20):** see
  [development.md](development.md).
