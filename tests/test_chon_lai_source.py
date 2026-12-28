import csv
import os
import unittest

from mebo import trangthai
from tests.test_api import Nen


class ChonLaiSource(Nen):
    def setUp(self):
        super().setUp()
        self.ten = self.tao()
        self.da, self.docs = self.goc / self.ten, self.goc / self.ten / "Project/Docs"

    def dat(self, **k):
        trangthai.ghi(self.da, {**trangthai.doc(self.da), **k})

    def test_ve_dang_soan_va_doi_duoc_source(self):
        self.dat(giai_doan="G1", trang_thai="cho_duyet", session_id="x", muc_duyet=3)
        for f in ("bang.csv", "app/cho-duyet.json", "app/tiep-noi.md"):
            (self.docs / f).write_text("cu", encoding="utf-8")
        self.assertTrue(self.api.goi("du_an", {"ten": self.ten})["du_lieu"]["chon_lai_duoc"])
        self.assertTrue(self.api.goi("chon_lai_source", {"ten": self.ten})["ok"])
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["session_id"], t["muc_duyet"]), ("nhap", "G0", None, 3))
        self.assertFalse((self.docs / "bang.csv").exists() or (self.docs / "app/cho-duyet.json").exists() or (self.docs / "app/tiep-noi.md").exists())
        self.assertEqual(len(list((self.docs / "app").glob("truoc-doi-source-*/bang.csv"))), 1)  # không vứt gì
        moi = self.t / "moi.mp4"
        moi.write_bytes(b"moi")
        self.assertTrue(self.api.goi("sua_ho_so", {"ten": self.ten, "doi": {"source": [str(moi)]}})["ok"])
        self.assertEqual(self.api.dp.brief(self.da)["source"], [str(moi)])

    def test_source_da_vao_du_an_thi_ve_cho_cu_truoc(self):
        den = self.da / "Video raw/A roll/Cảnh 1.mp4"
        den.parent.mkdir(parents=True, exist_ok=True)
        os.replace(self.src, den)
        with open(self.docs / "nhat-ky-nhap.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["tu", "den"], [self.src, den]])
        self.dat(giai_doan="G2", trang_thai="cho_duyet")
        self.src.write_bytes(b"khac")  # chỗ cũ bị chiếm: dừng, không đổi gì
        self.assertFalse(self.api.goi("chon_lai_source", {"ten": self.ten})["ok"])
        self.assertEqual((trangthai.doc(self.da)["giai_doan"], den.exists()), ("G2", True))
        self.src.unlink()
        self.assertTrue(self.api.goi("chon_lai_source", {"ten": self.ten})["ok"])
        self.assertEqual((self.src.read_bytes(), den.exists()), (b"goc", False))

    def test_khi_nao_khong_duoc(self):
        for k in ({"giai_doan": "G1", "trang_thai": "dang_chay"}, {"giai_doan": "G3", "trang_thai": "cho_duyet"}):
            self.dat(**k)
            self.assertFalse(self.api.goi("chon_lai_source", {"ten": self.ten})["ok"], k)
            self.assertFalse(self.api.goi("du_an", {"ten": self.ten})["du_lieu"]["chon_lai_duoc"])


if __name__ == "__main__":
    unittest.main()
