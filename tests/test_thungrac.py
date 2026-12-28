import csv
import json
import os
import shutil
import subprocess
import time
import unittest
from pathlib import Path
from unittest import mock

from mebo import bia, thungrac, trangthai
from mebo.api import Api
from tests.test_api import Nen

NGAY = 86400


class ThungRac(Nen):
    def setUp(self):
        super().setUp()
        self.ten = self.tao()
        self.da = self.goc / self.ten

    def goi(self, ham, **k):
        return self.api.goi(ham, k)

    def chuyen(self, ten="Cảnh 1.mp4"):
        """Source đã vào trong dự án, đúng như sau bước Phân loại."""
        den = self.da / "Video raw/A roll" / ten
        den.parent.mkdir(parents=True, exist_ok=True)
        os.replace(self.src, den)
        with open(self.da / "Project/Docs/nhat-ky-nhap.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["tu", "den"], [self.src, den]])
        return den

    def gia(self, ngay=8):
        f = self.da / trangthai.APP / thungrac.RAC
        f.write_text(json.dumps({**json.loads(f.read_text(encoding="utf-8")), "luc": time.time() - ngay * NGAY}), encoding="utf-8")

    def ds(self):
        return {d["ten"]: d for d in self.goi("danh_sach")["du_lieu"]}

    def test_xoa_roi_lay_lai(self):
        den = self.chuyen()
        self.assertEqual({k: self.goi("do_xoa", ten=self.ten)["du_lieu"][k] for k in ("so", "dung_luong")}, {"so": 1, "dung_luong": 3})
        self.assertTrue(self.goi("xoa_du_an", ten=self.ten)["ok"])
        self.assertEqual(self.ds()[self.ten]["rac"]["con"], 7)
        self.assertTrue(den.exists())  # bỏ vào thùng rác không đụng file nào
        self.assertFalse(self.goi("du_an", ten=self.ten)["ok"])
        self.assertFalse(self.goi("chay", ten=self.ten)["ok"])
        self.assertTrue(self.goi("lay_lai_du_an", ten=self.ten)["ok"])
        self.assertIsNone(self.ds()[self.ten]["rac"])
        self.assertTrue(self.goi("du_an", ten=self.ten)["ok"])

    def test_het_han_thi_tra_source_roi_xoa(self):
        self.chuyen()
        self.goi("xoa_du_an", ten=self.ten)
        self.gia(6.9)
        self.api._don_rac()
        self.assertTrue(self.da.exists())
        self.gia(7.1)
        self.api._don_rac()
        self.assertFalse(self.da.exists())
        self.assertEqual(self.src.read_bytes(), b"goc")
        self.assertEqual(list(self.goc.iterdir()), [])

    def test_nguoi_dung_chon_xoa_ca_source(self):
        self.chuyen()
        self.goi("xoa_du_an", ten=self.ten, ca_source=True)
        self.gia()
        self.api._don_rac()
        self.assertFalse(self.da.exists() or self.src.exists())

    def test_khong_tra_duoc_source_thi_giu_lai(self):
        """Chỗ cũ đã có file khác, hoặc có video lạ trong Video raw: thà giữ dự án còn hơn mất video gốc."""
        den = self.chuyen()
        self.goi("xoa_du_an", ten=self.ten)
        self.gia()
        self.src.write_bytes(b"file khac")
        self.api._don_rac()
        self.assertTrue(den.exists())
        self.assertIn("Chỗ cũ đã có file khác", self.ds()[self.ten]["rac"]["loi"])
        self.src.unlink()
        la = den.with_name("chep-tay.mp4")
        la.write_bytes(b"la")
        self.api._don_rac()
        self.assertTrue(la.exists() and den.exists())
        self.assertIn("chep-tay.mp4", self.ds()[self.ten]["rac"]["loi"])
        self.assertTrue(self.goi("xoa_han_du_an", ten=self.ten, ca_source=True)["ok"])
        self.assertFalse(self.da.exists())

    def test_du_an_chep_tay_khong_lay_source_cua_ban_goc(self):
        den = self.chuyen()
        ban = self.goc / "007_ChepTay_010126"
        shutil.copytree(self.da, ban)
        self.goi("xoa_du_an", ten=ban.name)
        self.assertFalse(self.goi("xoa_han_du_an", ten=ban.name)["ok"])
        self.assertTrue(den.exists() and not self.src.exists() and ban.exists())

    def test_cho_cu_nam_trong_du_an(self):
        self.src = self.da / "goc-cu/x.mp4"
        self.src.parent.mkdir()
        self.src.write_bytes(b"goc")
        den = self.chuyen()
        self.goi("xoa_du_an", ten=self.ten)
        self.assertFalse(self.goi("xoa_han_du_an", ten=self.ten)["ok"])
        self.assertTrue(den.exists())

    def test_source_o_ngoai_khong_bi_dung(self):
        self.goi("xoa_du_an", ten=self.ten, ca_source=True)
        self.assertTrue(self.goi("xoa_han_du_an", ten=self.ten, ca_source=True)["ok"])
        self.assertTrue(self.src.exists() and not self.da.exists())

    def test_file_dang_mo_thi_chua_xoa_gi(self):
        den = self.chuyen()
        self.goi("xoa_du_an", ten=self.ten)
        with open(self.da / "Project/Docs/brief.md", "rb"):
            r = self.goi("xoa_han_du_an", ten=self.ten)
        self.assertIn("đang mở", r["loi"])
        self.assertTrue(den.exists() and self.da.exists())

    def test_chi_xoa_thu_trong_thung_rac(self):
        self.assertFalse(self.goi("xoa_han_du_an", ten=self.ten)["ok"])
        ngoai = self.goc / "009_NguoiDungTuTao_010126"
        ngoai.mkdir()
        self.assertFalse(self.goi("xoa_du_an", ten=ngoai.name)["ok"])  # Mebo không tạo thì Mebo không xóa
        self.assertFalse(self.goi("xoa_du_an", ten="..")["ok"])
        self.assertTrue(ngoai.exists() and self.da.exists())

    def test_ai_dang_lam_thi_khong_xoa(self):
        self.api.dp.dang_chay = self.da
        r = self.goi("xoa_du_an", ten=self.ten)
        self.api.dp.dang_chay = None
        self.assertFalse(r["ok"])
        with self.api.dp._mot_minh():
            self.assertFalse(self.goi("xoa_du_an", ten=self.ten)["ok"])

    def test_mo_app_thi_don(self):
        self.goi("xoa_du_an", ten=self.ten)
        self.gia()
        do = self.goc / "005_XoaDo_010126.dang-xoa"
        do.mkdir()
        (do / "x").write_text("x")
        Api(self.t / "caidat.json")._luong_don.join(20)
        self.assertFalse(self.da.exists() or do.exists())

    def test_so_du_an_khong_dung_lai(self):
        self.goi("xoa_du_an", ten=self.ten)
        self.assertEqual(trangthai.so_tiep(self.goc), 2)

    def test_bia_net(self):
        v = self.da / "Export/Preview/Edit_001.mp4"
        v.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=960x540:d=1", str(v)], check=True)
        self.assertIsNone(bia.co(self.da))
        self.assertTrue(bia.lam(self.da, "ffmpeg"))
        x = bia.co(self.da)
        rong = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0", str(self.da / x)], capture_output=True, text=True).stdout
        self.assertGreaterEqual(int(rong), 800)
        self.assertFalse(bia.lam(self.da, "ffmpeg"))  # chưa có gì mới thì không làm lại
        self.assertEqual(self.ds()[self.ten]["bia"], x)

    def test_bia_hong_thi_thoi(self):
        v = self.da / "Export/Preview/a.mp4"
        v.parent.mkdir(parents=True, exist_ok=True)
        v.write_bytes(b"hong")
        self.assertFalse(bia.lam(self.da, "ffmpeg"))
        with mock.patch("mebo.bia.subprocess.run") as chay:
            self.assertFalse(bia.lam(self.da, "ffmpeg"))
        chay.assert_not_called()


if __name__ == "__main__":
    unittest.main()
