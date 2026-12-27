import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from mebo import capnhat


def goi_zip(**f):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for ten, chu in f.items():
            z.writestr("Mebo-main/" + ten.replace("__", "/"), chu)
    return b.getvalue()


class CapNhat(unittest.TestCase):
    def setUp(self):
        self.g = Path(self.enterContext(tempfile.TemporaryDirectory())) / "Mebo (thử)"
        (self.g / "mebo").mkdir(parents=True)
        (self.g / "PHIEN-BAN").write_text("0.1.0", encoding="utf-8")
        (self.g / "mebo/a.py").write_text("cu", encoding="utf-8")
        (self.g / "caidat.json").write_text("rieng", encoding="utf-8")

    def tai(self, phien, zip_=b""):
        def tai(url):
            if url.endswith("/releases/latest"):
                return f"https://github.com/Sabole023/Mebo/releases/tag/v{phien}", b""
            self.assertTrue(url.endswith(f"/archive/refs/tags/v{phien}.zip"), url)  # chỉ lấy bản đã phát hành
            return url, zip_
        return tai

    def test_so_phien_ban(self):
        for moi, co in (("0.1.0", None), ("0.0.9", None), ("0.10.0", "0.10.0"), ("rác", None)):
            self.assertEqual(capnhat.ban_moi(self.g, self.tai(moi)), co)

    def test_mat_mang(self):
        def loi(url):
            raise OSError
        self.assertIsNone(capnhat.ban_moi(self.g, loi))

    def test_cap_nhat_giu_file_rieng(self):
        z = goi_zip(**{"PHIEN-BAN": "0.2.0", "mebo__a.py": "moi", "caidat.json": "x",
                       "quy-trinh__skills__dung-video__ho-so-nguoi-dung.md": "x", "ui__m.js": "1"})
        self.assertEqual(capnhat.cap_nhat(self.g, self.tai("0.2.0", z)), "0.2.0")
        self.assertEqual((self.g / "mebo/a.py").read_text(encoding="utf-8"), "moi")
        self.assertEqual((self.g / "caidat.json").read_text(encoding="utf-8"), "rieng")
        self.assertTrue((self.g / "ui/m.js").exists())
        self.assertFalse((self.g / "quy-trinh/skills/dung-video/ho-so-nguoi-dung.md").exists())

    def test_goi_hong_thi_khong_dong_vao_app(self):
        for z in (b"hong", goi_zip(**{"mebo__a.py": "moi"}), goi_zip(**{"PHIEN-BAN": "0.2.0", "..__ngoai.txt": "x"})):
            with self.assertRaises(capnhat.LoiCapNhat):
                capnhat.cap_nhat(self.g, self.tai("0.2.0", z))
            self.assertEqual((self.g / "mebo/a.py").read_text(encoding="utf-8"), "cu")

    def test_can_thu_vien_moi_thi_bao_tai_bo_cai(self):
        (self.g / "requirements.txt").write_text("pywebview==1\n", encoding="utf-8")
        z = goi_zip(**{"PHIEN-BAN": "0.2.0", "requirements.txt": "pywebview==2\n", "mebo__a.py": "moi"})
        with self.assertRaisesRegex(capnhat.LoiCapNhat, "bộ cài"):
            capnhat.cap_nhat(self.g, self.tai("0.2.0", z))
        self.assertEqual((self.g / "mebo/a.py").read_text(encoding="utf-8"), "cu")

    def test_tin_ban_moi_chi_hien_mot_lan(self):
        f = self.g / "ban-da-xem.txt"
        (self.g / "CO-GI-MOI.md").write_text("# Có gì mới\n\n## 0.3.0\n- Ba\n- Ba nữa\n\n## 0.2.0\n- Hai\n\n## 0.1.0\n- Một\n", encoding="utf-8")
        (self.g / "PHIEN-BAN").write_text("0.3.0\n", encoding="utf-8")
        self.assertEqual(capnhat.tin_ban(self.g, f, "0.3.0"), {"phien": "0.3.0", "tu": None, "moi": ["Ba", "Ba nữa"]})
        f.write_text("0.1.0", encoding="utf-8")
        self.assertEqual(capnhat.tin_ban(self.g, f, "0.3.0"), {"phien": "0.3.0", "tu": "0.1.0", "moi": ["Ba", "Ba nữa", "Hai"]})
        f.write_text("0.3.0", encoding="utf-8")
        self.assertIsNone(capnhat.tin_ban(self.g, f, "0.3.0"))

    def test_khong_lui_ve_ban_cu(self):
        z = goi_zip(**{"PHIEN-BAN": "0.0.9", "mebo__a.py": "moi"})
        with self.assertRaises(capnhat.LoiCapNhat):
            capnhat.cap_nhat(self.g, self.tai("0.0.9", z))
        self.assertEqual((self.g / "mebo/a.py").read_text(encoding="utf-8"), "cu")

    def test_ban_dang_phat_trien(self):
        (self.g / ".git").mkdir()
        self.assertIsNone(capnhat.ban_moi(self.g, self.tai("9.0.0")))
        with self.assertRaises(capnhat.LoiCapNhat):
            capnhat.cap_nhat(self.g, self.tai("9.0.0"))


if __name__ == "__main__":
    unittest.main()
