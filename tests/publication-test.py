#!/usr/bin/env python3
"""Exercise publication with a disposable repository and a local stand-in for gh."""
import contextlib
import hashlib
import importlib.util
from unittest.mock import patch
import io
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def pack(path, date=0, payload=b"license", mode=0o644, target="COPYING", metadata=b"v1"):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        for name, body in ((".PKGINFO", metadata), ("COPYING", payload), ("link", None)):
            item = tarfile.TarInfo(name)
            item.mtime = date
            item.mode = mode
            if body is None:
                item.type, item.linkname = tarfile.SYMTYPE, target
            else:
                item.size = len(body)
            archive.addfile(item, io.BytesIO(body or b""))
    path.write_bytes(subprocess.check_output(["zstd", "-qc"], input=data.getvalue()))


class Publish(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        for directory in ("build/tools/bin", "scripts", "tools", "recipes/wh", "out/repo", "out/sources"):
            (root / directory).mkdir(parents=True)
        for f in ("scripts/publish-repo.sh", "scripts/env.sh", "scripts/compare-package.py",
                  "recipes/wh/recipe"):
            shutil.copy(ROOT / f, root / f)
        for f in ("scripts/make-deltas.sh", "tools/wrepo"):
            (root / f).write_text("#!/bin/sh\nexit 0\n")
            (root / f).chmod(0o755)
        (root / "out/sources/wormos-build-tools.tar").write_bytes(b"")
        (root / "out/sources/SHA256SUMS").write_text(hashlib.sha256(b"").hexdigest()
                                                    + "  wormos-build-tools.tar\n")
        for f in ("index", "index.sig"):
            (root / "out/repo" / f).touch()
        self.candidate = root / "out/repo/licenses-1.0-1.wpkg"
        pack(root / "old")
        curl = root / "build/tools/bin/curl"
        curl.write_text('#!/bin/bash\ncp "out/repo/${4##*/}" "$6"\n')
        curl.chmod(0o755)
        (root / "build/tools/bin/gh").write_text("""#!/bin/bash
case "$1 $2" in
"release view") exit 0 ;;
"api "*) echo "licenses-1.0-1.wpkg sha256:$(sha256sum old | cut -d' ' -f1)" ;;
"release download") while [ "$1" != -O ]; do shift; done; cp old "$2" ;;
*) echo "$@" >> mutations ;;
esac
""")
        (root / "build/tools/bin/gh").chmod(0o755)

    def publish(self):
        return subprocess.run(["scripts/publish-repo.sh"], cwd=self.root, capture_output=True,
                              env=dict(HOME=str(self.root), PATH=os.defpath))

    def test_refuse(self):
        for change in (dict(payload=b"new"), dict(mode=0o755), dict(target="OTHER"), dict(metadata=b"v2")):
            with self.subTest(change=change):
                pack(self.candidate, **change)
                before = self.candidate.read_bytes()
                result = self.publish()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"raise release=", result.stderr)
                self.assertEqual(self.candidate.read_bytes(), before)
                self.assertFalse((self.root / "mutations").exists())

    def test_dates(self):
        pack(self.candidate, date=100)
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.candidate.read_bytes(), (self.root / "old").read_bytes())
        self.assertNotIn(".wpkg", (self.root / "mutations").read_text())


class Reports(unittest.TestCase):
    def test_upstream(self):
        spec = importlib.util.spec_from_file_location("updates", ROOT / "scripts/check-updates.py")
        updates = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(updates)
        for version, behind, unknown in ((None, 0, 1), ("0", 0, 0), ("999", 1, 0)):
            out = io.StringIO()
            with patch("sys.argv", ["check-updates.py", "--markdown", "curl"]), \
                    patch.object(updates, "newest", return_value=version), \
                    patch("time.sleep"), contextlib.redirect_stdout(out):
                self.assertEqual(updates.main(), 0)
            self.assertIn(f"{behind} packages have newer", out.getvalue())
            self.assertIn(f"{unknown} unresolved upstream versions.", out.getvalue())


if __name__ == "__main__":
    unittest.main()
