#!/usr/bin/env python3
"""Compare installed contents, including package metadata, ignoring tar dates."""
import hashlib
import subprocess
import sys
import tarfile


def contents(path):
    entries = {}
    with subprocess.Popen(["zstd", "-dcq", path], stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
            for item in archive:
                if item.name in entries:
                    raise ValueError(f"{path}: duplicate {item.name}")
                digest = None
                if item.isfile():
                    with archive.extractfile(item) as data:
                        digest = hashlib.file_digest(data, "sha256").digest()
                entries[item.name] = (item.type, item.mode, item.uid, item.gid,
                                      item.linkname, item.devmajor, item.devminor, digest)
        proc.stdout.read()
        if proc.wait() or ".PKGINFO" not in entries:
            raise ValueError(f"{path}: unreadable package")
    return entries


if __name__ == "__main__":
    old, new = map(contents, sys.argv[1:])
    if old != new:
        changes = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
        sys.exit(f"{sys.argv[2]}: raise release= before publishing "
                 f"({len(changes)} changed entries including {changes[0]})")
