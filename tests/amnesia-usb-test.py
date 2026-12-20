#!/usr/bin/env python3
"""Boot a disposable USB drive, update it from a signed release and reboot.

Run after make iso-amnesia and make release-amnesia. Only the download
transport and current version are simulated. The guest selects its USB
device from sysfs, verifies the release, writes and flushes the device.
"""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
spec = importlib.util.spec_from_file_location("boot", ROOT / "tests/boot-test.py")
boot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boot)


def session(stick, fixture, log, update, slot=1):
    env = dict(os.environ, IMAGE=str(fixture), USB_ISO=str(stick), USB_READONLY="off",
               QEMU_MEM="4096", QEMU_EXTRA="-vga none -device virtio-gpu-pci")
    proc = subprocess.Popen([ROOT / "scripts/run-qemu.sh"], env=env, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        con = boot.Console(proc, log)
        con.expect("login:", 300)
        con.send("root\n" if update else "live\n")
        con.expect("# " if update else "$ ", 60)
        con.send("exec /bin/sh\n")
        if update:
            out = con.run("mkdir /tmp/fixture && cd /tmp/fixture && tar xf /dev/vda && "
                          "TEST_WORK=/var/cache/amnesia-update TEST_URL=file:///tmp/fixture/ TEST_VERSION=0 ./test-updater --yes", 900)
            print(out[-600:])
            if "Done: the stick now holds" not in out:
                raise RuntimeError("USB update failed")
            print("PASS  signed update on the booted virtual USB device")
            con.send("poweroff\n")
            con.expect("Power down", 120)
            proc.wait(timeout=60)
        else:
            out = con.run("cat /proc/cmdline; readlink /dev/wormos-medium; grep ^VERSION_ID /etc/os-release")
            print(out)
            if f"wormos.slot={slot}" not in out or "/dev/sd" not in out:
                raise RuntimeError("did not boot the updated USB slot")
            print("PASS  updated USB slot boots to the live account")
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()


def main():
    if sys.argv[1:2] == ["--boot-second"]:
        with tempfile.TemporaryDirectory(dir=BUILD) as folder, (BUILD / "usb-test.log").open("wb") as log:
            disk = Path(folder) / "empty.img"
            disk.touch()
            os.truncate(disk, 4 << 30)
            session(Path(sys.argv[2]), disk, log, False, 2)
        return
    release = ROOT / "out/release"
    iso, = release.glob("*-amnesia-x86_64.iso")
    mono = BUILD / "host/monocypher/src"
    with tempfile.TemporaryDirectory(dir=BUILD) as folder, (BUILD / "usb-test.log").open("wb") as log:
        tmp = Path(folder)
        exe = tmp / "test-updater"
        subprocess.run(["gcc", "-static", "-O2", "-DAMNESIA_UPDATE_TEST", "-DAMNESIA_USB_TEST",
                        "-Isrc/wh", "-Isrc/snap", "-I", mono, "-I", mono / "optional",
                        "src/amnesia/update.c", "src/wh/sig.c", "src/snap/sha256.c",
                        mono / "monocypher.c", mono / "optional/monocypher-ed25519.c",
                        "-o", exe], cwd=ROOT, check=True)
        fixture = tmp / "fixture.tar"
        with tarfile.open(fixture, "w") as archive:
            for path in [exe, iso, *release.glob("amnesia.*")]:
                archive.add(path, arcname=path.name)
        stick = tmp / "stick.img"
        shutil.copyfile(ROOT / "out/wormos-amnesia.iso", stick)
        os.truncate(stick, 1536 << 20)
        session(stick, fixture, log, True)
        session(stick, fixture, log, False)


if __name__ == "__main__":
    main()
