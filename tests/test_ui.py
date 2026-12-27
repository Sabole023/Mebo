import shutil
import subprocess
import unittest
from pathlib import Path

UI = Path(__file__).parent.parent / "ui"


class CuPhap(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "không có node")
    def test_js_dung_cu_phap(self):
        for f in UI.glob("*.js"):
            r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr[:600])