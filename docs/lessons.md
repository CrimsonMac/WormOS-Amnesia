# Lessons learned

Pitfalls met while building and testing WormOS, grouped by area. Each one
cost time once. Add new ones as they come up, with enough detail to
recognise them.

## Build system and packages

- Make exports command-line variables to every recipe, and MAKEFLAGS
  carries them into sub-makes: `make release VERSION=1.2` built zstd as
  version 1.2 and broke kmod and the kernel. `scripts/env.sh` unsets
  MAKEFLAGS and VERSION.
- A package must come after everything it links or probes in the build
  order, or a build from scratch differs from an incremental one. Detected
  dependencies later in the order are ignored by the build cache.
- Never run two `tools/wbuild` at once in the same checkout without care
  (they share wrapper and meson files), and never edit a build script while
  a build runs: bash reads scripts as it goes.
- Long builds run in the background; output can contain lines like
  "exit 0" (zsh's Makefile), so wait on a unique marker or the PID.
- Meson cross builds return sysroot-prefixed pkg-config variables
  (pkgdatadir, xkb_base); check strings in the binaries. ld resolves
  DT_NEEDED of shared libraries only in the sysroot, so gcc-libs are copied
  there.
- Build-machine paths leak through `__FILE__`, run paths, `*-config`
  scripts, `.pc` files and programs that print their build flags (lsof -v,
  vim --version, Python's sysconfig). wpack refuses packages containing
  the build root or the home folder. Never put paths in CFLAGS (OpenSSL
  embeds them); prefix maps live in compiler wrappers. Check new recipes
  with `readelf -d`.
- Configure scripts with `--with-X=$SYSROOT/usr` tend to add run paths.
- `wbuild` exports `srcdir`; configure scripts that read it from the
  environment (vim) need it overridden.
- glibc 2.44's C23 const-preserving `strchr` breaks old code built with
  `-Werror` (libxcrypt, links). glibc ships no libcrypt and no Sun RPC.
  glibc needs a generated C.UTF-8 (foot refuses the C locale).
- Specific recipes: git 2.5x builds Rust parts unless `NO_RUST=1`; rsync
  3.5 needs `--disable-idn`; sqlite's autosetup needs explicit readline
  flags when cross-compiling; file needs a native file of the same version;
  iproute2 picks up libtirpc from the sysroot (strip HAVE_RPC); links needs
  a strchr cast; screen installs `screen -> screen-VERSION`; zsh needs
  `zsh_cv_func_tgetent_zero_success=no` with ncurses or it never reads
  terminfo.
- Upstream archives can be 0700 throughout (Tor Browser): fix modes and
  test as a normal user.
- Reproducible packages: wpack fixes the times of folders and `.PKGINFO`
  and strips with `-p`. Before that, every repack made every package new,
  and republishing replaced same-version packages that released images'
  indexes still described.
- wh plans upgrades in name order and runs the *old* wh binary. Changes
  that rely on new wh behaviour do not help the upgrade from the previous
  release; hooks that ship in the new packages do.
- Raise a package's release when its files change. 1.11 forgot wh's, so
  upgraded systems kept the old wh.
- base-files owns `/etc/passwd`, `group` and `shadow`; without the
  keep-accounts hook every base-files upgrade wiped all accounts.
- A new base package must be in `PACKAGES` in `scripts/build-rootfs.sh`
  unless something depends on it; the Makefile list is only the build
  order.
- Never put a package that takes over BusyBox applets in busybox's
  REPLACED list if editions without that package need the command.
- Fixed-size buffers cut data silently: wh's 512-byte dependency lines cut
  the standard edition's recommends for months. Refuse what does not fit.
- New C libraries need adding to `ci.yml` and `codeql.yml`; run actionlint
  inside the container (it silently skips script checks without
  shellcheck).
- A fuzz harness longjmps out of `die()`: close files before calling it.

## Kernel, boot and init

- No generic VFS flags (such as `noatime`) in `rootflags=`: btrfs rejects
  them and the kernel panics.
- Out-of-tree kernel builds need a clean source tree (`make headers` on a
  copy).
- Kernel patches can be silently not applied when a parent option is off
  (vboxguest needs `CONFIG_VIRT_DRIVERS=y`): check build logs for "not
  applied".
- worminit runs services strictly in name order; a failed oneshot is not
  retried. Anything listening on 127.0.0.1 needs `02-loopback` first.
- A respawned getty that starts at once after a failed login can open the
  serial port before the kernel finishes hanging it up; respawns wait 1 s.
  Do not strace PID 1 (it started a shutdown).
- Never read only part of a child's output and close the pipe: the child
  dies of SIGPIPE. This broke first-boot and made wh think Debian packages
  were missing.
- kvmtool guests on x86 need `pci=conf1` and `8250.nr_uarts=0` and must
  reset rather than power off. kvmtool's 9p used inode numbers alone as
  file IDs, which collide across btrfs subvolumes (every subvolume root is
  inode 256).

## Filesystems and snapshots

- `mount -o remount,ro /` on btrfs remounts the whole superblock; use
  `remount,bind,ro`. Remounting rw reconfigures the whole filesystem, so
  pass the same filesystem-wide options.
- Btrfs deletes a subvolume mounted elsewhere as a root; check mountinfo
  first.
- mkfs.btrfs bypasses fakeroot; ownership is applied for real. File
  capabilities set under fakeroot do not reach the image.
- A Distrobox shell can inherit `NoNewPrivs` even when the container's
  init has it off. Passwordless sudo still fails. Use the
  [rootless Podman build option](building.md#image-assembly-in-distrobox)
  for image assembly in that case.
- Overlayfs cannot use `/` as a lower layer from a user namespace; bind
  `/usr` and `/etc` instead.
- Live-applied changes must leave unchanged files alone (same inode in the
  staged snapshot), or running programs and inode-based checks see
  rewrites.

## Security mechanisms

- Credential changes clear `PR_SET_PDEATHSIG`; set it again afterwards.
- pasta given a user namespace drops to nobody before joining it; root's
  blackholes use the netns form.
- Root's hard RLIMIT_NPROC scales with memory; a user namespace can only
  lower it.
- Tor makes itself non-dumpable, so `/proc/PID` files show root as owner;
  read `Uid` from `/proc/PID/status`. With hidepid, `kill(pid, 0)` giving
  EPERM means alive.
- nftables: after a NAT redirect in the output hook, `oif` in later chains
  still names the original device; match `ip daddr 127.0.0.0/8`.
- Setuid helpers must set their own umask; they passed the caller's to
  root programs.
- Package scripts in a wormhole run as root: give them a private `/dev`
  and a read-only `/sys`, or Debian's udev scripts change the host's device
  permissions.
- Root writes into a wormhole must resolve paths inside it (`openat2` with
  `RESOLVE_IN_ROOT`), never follow links planted there.
- `kernel.yama.ptrace_scope=2` blocks `/proc/PID/mem` for Wine in
  blackholes.

## Desktop and graphics

- wlroots does not fall back to pixman when a render node exists and GLES
  fails.
- labwc reads only the first `environment` file without `-m`; with `-m` it
  runs every autostart, so editions must not stack autostarts. labwc keeps
  the first menu of an id. labwc sets LABWC_PID only for children.
- GtkListBox calls the header function during append: attach row data
  first. GTK's theme styles `.suggested-action` on buttons, not on
  `menubutton`.
- Layer-shell surfaces must not take keyboard focus on map.
- foot sends `^H` for Ctrl+Backspace (our binding sends `^W`). foot with
  `login-shell=yes` starts programs as `-NAME`, which some programs parse
  as options; pass `--` before the command.
- QEMU 2D SPICE and VNC paint frames in strips; banding in virt-manager is
  not the guest. Use OpenGL (virgl) for smooth output. The virgl cursor is
  drawn upside down with hardware cursors (WormOS uses software cursors
  there). vmport must be off in QEMU's own window.
- GTK 4.24 still picks cairo under virgl.

## Testing

- Test upgrades from the previous release image before releasing.
- Release images stop at first-boot setup; they carry no wormhole baseline.
- Since 1.20 an upgrade may wait for a restart or apply live; tests must
  handle both.
- Edition package lists only reach systems through recommends: test that
  every recommended program is installed.
- QEMU's `screendump` pads rows at odd widths and does not show the
  hardware cursor; HMP `mouse_move` is relative only (use QMP
  `input-send-event` with absolute axes).
- With KVM the guest takes wall time from kvmclock: `-rtc base` needs
  `-cpu host,kvmclock=off`.
- Adding PCI devices shifts slots and stale OVMF boot entries fall through
  to the EFI shell; the disk has `bootindex=0`.
- Long `con.run` commands wrap on the serial console; the tty line limit is
  4 KB, so send long payloads in chunks of at most 500 characters. A
  probe's end marker must not appear in the echoed command. BusyBox `exit`
  ends the line, so the end marker never prints.
- Programs killed by `timeout` lose their stdout unless they run under a
  pty (`script -qfc`). GNU timeout backgrounds its child (`--foreground`).
- Shells remember command paths (`hash -r` after installs).
- unbound's first answer after boot can take over 10 s under TCG; Tor can
  take 180 s to connect.
- BusyBox quirks: `ps` truncates user names to 8 characters, `pgrep` has no
  `-c`, `nslookup` prints AAAA last, `sh -c` exits when a fork fails.
  GNU wget retries 20 times silently with `-q`; tests expecting failure use
  `busybox wget`.
- Never `pkill -f` or `pgrep -f` a bare pattern: it matches the shell
  running it. Use `pgrep -f "[p]attern"` and kill by PID.
- Never put a test's large disk copy in `/tmp` (tmpfs). qcow2 overlays do
  not grow the GPT partition.
- python's `http.server` ignores Range; curl `-K` needs `next` between
  transfers.
- The GitHub download URL serves the old asset for a few minutes after a
  replacement; wait for `check-package-repo.sh` to say consistent.
- iwd recreates the interface, so `ethtool -P` shows the random MAC; an
  `O_EXCL` hold on a disk blocks claiming its partitions; `luksDump` puts a
  tab after "Version:".
- Heredocs: a script fed through `<<'EOF'` ends at the first line that is
  just `EOF`. Write patch scripts to a file, and make edit scripts assert
  each replacement.
- Never keep release notes only in a temporary folder; use `build/`.

## Publishing a repository

A freshly uploaded GitHub index may take minutes to appear through
the ordinary release URL. Keep old assets until the index and its
signature both match. When joining delta records to an index in awk,
`NR == FNR` fails if the first input has no records. Compare the input
filename to `ARGV[1]` instead.
