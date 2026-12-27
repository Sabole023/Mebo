import shutil
import subprocess
import unittest
from pathlib import Path

UI = Path(__file__).parent.parent / "ui"


class Logo(unittest.TestCase):
    def test_trang_dung_ky_hieu_va_ten_doc_duoc(self):
        t = (UI / "index.html").read_text(encoding="utf-8")
        self.assertIn('rel="icon" href="mebo.svg"', t)
        self.assertRegex(t, r'(?s)id="hieu"[^>]*aria-label="Mebo[^>]*>\s*<svg[^>]*aria-hidden="true".*?</svg>ebo<')

    def test_bieu_tuong_du_co(self):
        b = (UI / "mebo.ico").read_bytes()
        self.assertEqual({b[6 + 16 * i] or 256 for i in range(b[4])}, {16, 20, 24, 32, 40, 48, 64, 128, 256})


class CuPhap(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "không có node")
    def test_js_dung_cu_phap(self):
        for f in UI.glob("*.js"):
            r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr[:600])