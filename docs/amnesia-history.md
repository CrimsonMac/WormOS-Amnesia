# Amnesia history

What each Amnesia release added on top of WormOS, and the tests it passed.
Every Amnesia release carries the WormOS release of the same number; for
the WormOS side read [history.md](history.md). The promises and design are
in [amnesia.md](amnesia.md).

"Dev" is the edition test on a development ISO, "skew" the same test with
the clock 48 hours ahead (with `--skew -48`), "release" the test on the release ISO, and
"update" the update from the previous Amnesia ISO with the real updater
(with the share of the ISO reused).

## 1.7 (2026-11-21): first preview

Amnesia appeared as a WormOS edition: Barebones plus Tor and Tor Browser,
live only, Tor from boot and impossible to turn off, root locked, grey
theme with a bottom panel, power off when the USB stick is pulled. Built
from the WormOS repository; edition test 19/19, release 17/17.

## 1.8 (2026-11-21): its own repository

Moved to this repository, which merges WormOS with `-s ours` so Amnesia's
files stay. A start screen chooses how Tor connects (direct, default
bridges, own bridge lines). Release 18/18.

## 1.9 (2026-11-21): installs without root, updates

- The administrator option was removed from the start screen; root stays
  locked. Installs still work: wh's live mode plus a setuid user helper.
- `amnesia-update`: updates the USB stick from inside Amnesia, downloading
  only what changed (zsync-like: 64 KiB blocks, rolling weak sum plus
  SHA-256, curl ranges), checked against a signed manifest.
- The image index is signed with date 0 so wh accepts the published index.

Release 20/20, update 3/3 (24% reused: 1.8 was not built rsyncable).

## 1.10 (2026-11-21): no longer a preview

Updates come from this repository's releases (`releases/latest/download`).
Keyboard layout on the start screen, no microphone (udev) and no camera
drivers, an update notice once Tor connects. Memory encryption was dropped:
the key would sit in the same RAM, for about 660 MB of extra memory. Tor's
skew reports correct the clock while Tor cannot connect.

Dev 26/26, skew 27/27 (clock corrected by -172740 s), release 24/24,
update 3/3 (92% reused).

## 1.11 (2026-11-22)

Grey start screen and prompt; the updater writes only the 64 KiB pieces
that differ and merges range gaps; 8 KiB blocks (63% reused from 1.10
instead of 30%); `amnesia.latest` for version checks. Dev 27/27, release
25/25, update 4/4.

## 1.11.1, 1.12, 1.13 (2026-11-22 to 2026-11-24)

WormOS merged as is. 1.13 brought the wormhole program runtime: the
bridge starts from Amnesia's own autostart, and the no-root flag makes
`sudo` and the root terminal say that root is locked (wormos-amnesia 1.6;
edition test 27/27).

## 1.14 and 1.14.1 (2026-11-25)

Shared folders and the QEMU guest agent off (`/etc/worm/vm.conf`), its own
wallpaper, the clipboard agent honours `clipboard=off`. 1.14.1: Amnesia's
own desktop menu, root-free actions (status, bridges, new circuits, panic),
the root terminal hidden. Dev 38/38, skew 39/39, release 36/36, update 4/4
(74%).

## 1.15 (2026-11-26)

New Tor circuits from the menu and panel, Super+Shift+Escape powers off at
once, stricter sysctls (`60-amnesia.conf`: no TCP timestamps, no core
dumps; `ptrace_scope=2` was rejected because Wine needs `/proc/PID/mem`),
and a guide section on what Amnesia cannot protect against. Dev 42/42,
release 40/40, update 4/4 (95%).

## 1.16 (2026-11-26)

Welcome at every start, Files and Software in the menu (grey symbolic
icons). Dev 45/45, release 43/43, update 4/4 (80%).

## 1.17 (2026-11-27)

"Find bridges that work here" on the start screen (`worm anon bridges
auto`), the wipe also clears Wi-Fi and Bluetooth state, signed
`SHA256SUMS`, a test that Amnesia looks the same on every computer
(hostname, UTC, random MAC, DHCP arguments). wormos-amnesia 1.11. Dev
46/46, skew 47/47, release 44/44, update 4/4.

## 1.18 (2026-11-27)

Camera driver blocked through modprobe.d, lid closing ignored (no lock
screen in Amnesia). wormos-amnesia 1.12. Dev 48/48, skew 49/49, release
46/46, update 4/4 (66%).

## 1.19 (2026-11-28)

WormOS's security sweep plus edition checks: the live user keeps tor,
nftables and wormos-amnesia, the home folder is private, Bluetooth works
live. Dev 51/51, skew 52/52, release 49/49, update 4/4 (85%).

## 1.20 and 1.20.1 (2026-11-28 to 2026-11-29)

The wipe at shutdown also turns off and resets the compressed memory
swap. The torsocks check was dropped (Amnesia has no torsocks). Dev 53/53,
skew 54/54, release 51/51, update 4/4 (76%; 1.20.1: 96%).

## 1.21 (2026-12-10)

WormOS 1.21 merged; nothing Amnesia-specific. The full set ran anyway: dev
53/53, skew 54/54, release 51/51, update 4/4 (47%). The published release
passed `check-amnesia-release.sh`.

## 1.21.1 (2026-12-20)

Merged WormOS 1.21.1 including the live image slot support, corrected
license package, publication checks, project documentation and optional
rootless Podman image assembly. The updater now locks and cleans its work
directory, unlinks the temporary ISO immediately and commits updates by
selecting a verified inactive USB slot. The original boot menu is kept.

The 1.21 updater applied the new release in the file test (4/4, 90%
reuse). New updater tests passed on synthetic and release data (12/12
each), including failure cleanup, interruption and retry. QEMU booted both
slots and updated a writable virtual USB device from the signed local
release. Dev 53/53, release 51/51. Two skew runs reached 51/54. Tor
did not correct the clock in time for package installation and removal.
A diagnostic rerun with the same clock offset and six additional status
samples passed 54/54. After initial handshake errors, a directory
reported the skew. The guest corrected the clock by -172740 seconds
and the subsequent HTTPS check adjusted it by another -57 seconds.
The time report parser and version comparisons each passed 9/9 checks.
No physical USB device or power cut was tested.
