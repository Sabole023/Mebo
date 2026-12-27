"""Tài liệu cho AI phải khớp với công cụ và với những gì app kiểm."""
import re
import subprocess
import sys
import unittest
from pathlib import Path

from mebo import nhac

GOC = Path(__file__).parent.parent
SK = GOC / "quy-trinh/skills/dung-video"
TAI_LIEU = [GOC / "quy-uoc-app.md", *SK.glob("*.md"), *SK.glob("quy-trinh/*.md"), *SK.glob("kho-tang/*.md")]


class LuatNhac(unittest.TestCase):
    def doc(self, p):
        return p.read_text(encoding="utf-8")

    def test_khong_con_luat_cu(self):
        for p in TAI_LIEU:
            if p.name != "ho-so-nguoi-dung.md":  # file riêng của từng máy
                self.assertNotRegex(self.doc(p), r"3 đến 5 bài", p.name)
        self.assertNotIn("trộn sẵn thành một file wav", self.doc(SK / "quy-trinh/3-dung.md"))

    def test_quy_uoc_du_ten_file_va_buoc(self):
        s = self.doc(GOC / "quy-uoc-app.md")
        for x in ("cam-xuc.json", "goi-y.json", "do.json", "phuong-an.json", "BƯỚC NHẠC: goi_y", "BƯỚC NHẠC: nghe", nhac.THU_MUC, f"ít nhất {nhac.IT_NHAT} bài"):
            self.assertIn(x, s)

    def test_lenh_trong_tai_lieu_co_that(self):
        giup = subprocess.run([sys.executable, "-X", "utf8", str(SK / "scripts/nhac.py"), "--help"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
        co = set(re.search(r"\{([\w,]+)\}", giup)[1].split(","))
        dung = {x for p in TAI_LIEU for x in re.findall(r"nhac\.py (\w+)", self.doc(p))}
        self.assertTrue(dung)
        self.assertLessEqual(dung, co)


if __name__ == "__main__":
    unittest.main()
