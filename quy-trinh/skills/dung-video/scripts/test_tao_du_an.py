import csv
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import tao_du_an
import vedit
from tao_du_an import nhap, so_tiep, tao_cay, ten_du_an


class TenDuAn(unittest.TestCase):
    def test_bo_dau_va_ky_tu_cam(self):
        d = date(2026, 12, 27)
        self.assertEqual(ten_du_an(1, "Chuyến đi Huế", "RICE", d), "001_ChuyenDiHue_RICE_271226")
        self.assertEqual(ten_du_an(12, "Đà Lạt: 2/3", None, d), "012_DaLat23_271226")

    def test_ten_rong_bi_tu_choi(self):
        with self.assertRaises(ValueError):
            ten_du_an(1, "///", None, date(2026, 12, 27))


class DuAn(unittest.TestCase):
    def setUp(self):
        tam = tempfile.TemporaryDirectory()
        self.addCleanup(tam.cleanup)
        self.goc = Path(tam.name).resolve()
        self.the1, self.the2 = self.goc / "the1", self.goc / "the2"
        for the, noi_dung in ((self.the1, b"mot"), (self.the2, b"hai")):
            the.mkdir()
            (the / "C0001.MP4").write_bytes(noi_dung)
        self.da = tao_cay(self.goc, "001_X_271226")
        self.a_roll = self.da / "Video raw/A roll"

    def test_cay_du_thu_muc(self):
        for p in ("Video raw/A roll", "Video raw/B roll", "Video raw/C roll", "Video raw/SoundMic",
                  "Sound/Soundfx", "Sound/Music", "Graphics/Fonts", "Graphics/Images", "Graphics/Others",
                  "Project/PR", "Project/DR", "Project/Docs", "Converted", "Export/Preview", "Export/Final"):
            self.assertTrue((self.da / p).is_dir(), p)

    def test_cay_da_ton_tai(self):
        with self.assertRaises(FileExistsError):
            tao_cay(self.goc, "001_X_271226")

    def test_so_tiep_theo_so_lon_nhat(self):
        (self.goc / "007_Y_271226").mkdir()
        (self.goc / "Backup").mkdir()
        self.assertEqual(so_tiep(self.goc), 8)

    def test_di_chuyen_va_ghi_nhat_ky(self):
        out = nhap([self.the1 / "C0001.MP4"], self.da, "A roll")
        self.assertEqual(out, [self.a_roll / "C0001.MP4"])
        self.assertEqual(out[0].read_bytes(), b"mot")
        self.assertFalse((self.the1 / "C0001.MP4").exists())
        with open(self.da / "Project/Docs/nhat-ky-nhap.csv", encoding="utf-8-sig", newline="") as f:
            dong = list(csv.DictReader(f))
        self.assertEqual((dong[0]["tu"], dong[0]["den"]), (str(self.the1 / "C0001.MP4"), str(out[0])))

    def test_trung_ten_khong_ghi_de(self):
        nhap([self.the1 / "C0001.MP4"], self.da, "A roll")
        with self.assertRaises(FileExistsError):
            nhap([self.the2 / "C0001.MP4"], self.da, "A roll")
        self.assertTrue((self.the2 / "C0001.MP4").exists())
        out = nhap([self.the2 / "C0001.MP4"], self.da, "A roll", the="The02")
        self.assertEqual(out, [self.a_roll / "The02/C0001.MP4"])
        self.assertEqual((self.a_roll / "C0001.MP4").read_bytes(), b"mot")

    def test_trung_ten_trong_cung_mot_lo(self):
        with self.assertRaises(FileExistsError):
            nhap([self.the1 / "C0001.MP4", self.the2 / "C0001.MP4"], self.da, "A roll")
        self.assertTrue((self.the1 / "C0001.MP4").exists())

    def test_loai_sai(self):
        with self.assertRaises(ValueError):
            nhap([self.the1 / "C0001.MP4"], self.da, "D roll")

    def test_khac_o_dia_het_cho_thi_dung_truoc(self):
        with patch("tao_du_an.cung_o", return_value=False), \
             patch("tao_du_an.shutil.disk_usage", return_value=(10, 10, 0)):
            with self.assertRaises(OSError):
                nhap([self.the1 / "C0001.MP4"], self.da, "A roll")
        self.assertEqual(list(self.a_roll.iterdir()), [])
        self.assertTrue((self.the1 / "C0001.MP4").exists())

    def test_khac_o_dia_chep_hong_thi_giu_goc(self):
        def chep_hong(tu, den):
            Path(den).write_bytes(b"hong")
        with patch("tao_du_an.cung_o", return_value=False), \
             patch("tao_du_an.shutil.copy2", side_effect=chep_hong):
            with self.assertRaises(OSError):
                nhap([self.the1 / "C0001.MP4"], self.da, "A roll")
        self.assertEqual((self.the1 / "C0001.MP4").read_bytes(), b"mot")
        self.assertEqual(list(self.a_roll.iterdir()), [])

    def test_khac_o_dia_chep_dung_thi_xoa_goc(self):
        with patch("tao_du_an.cung_o", return_value=False):
            out = nhap([self.the1 / "C0001.MP4"], self.da, "A roll")
        self.assertEqual(out[0].read_bytes(), b"mot")
        self.assertFalse((self.the1 / "C0001.MP4").exists())

    def test_nhap_bang_kiem_ca_bang_truoc_khi_di_chuyen(self):
        bang = self.goc / "bang.csv"
        bang.write_text(f"file,loai,the\n{self.the1 / 'C0001.MP4'},A roll,\n{self.the2 / 'C0001.MP4'},Sai,\n",
                        encoding="utf-8")
        with self.assertRaises(ValueError):
            tao_du_an.nhap_bang(bang, self.da)
        self.assertTrue((self.the1 / "C0001.MP4").exists())


    def test_cap_nhat_duong_dan_trong_inventory(self):
        scan = self.da / "Project/Docs/scan"
        scan.mkdir()
        goc1, goc2 = self.the1 / "C0001.MP4", self.the2 / "C0001.MP4"
        (scan / "inventory.csv").write_text(f"file,tag\n{goc1},SC01\n{goc2},SC02\n", encoding="utf-8-sig")
        out = nhap([goc1], self.da, "A roll")
        with open(scan / "inventory.csv", encoding="utf-8-sig", newline="") as f:
            self.assertEqual([(d["file"], d["tag"]) for d in csv.DictReader(f)],
                             [(str(out[0]), "SC01"), (str(goc2), "SC02")])

    def test_chay_tu_trong_du_an_van_ghi_duong_dan_day_du(self):
        cu = os.getcwd()
        os.chdir(self.da)
        self.addCleanup(os.chdir, cu)
        out = nhap([self.the1 / "C0001.MP4"], Path("."), "A roll")
        self.assertEqual(out, [self.a_roll.resolve() / "C0001.MP4"])
        os.chdir(cu)

    def test_vedit_tim_dung_goc_du_an(self):
        self.assertEqual(vedit.goc_du_an(self.da / "Project/Docs"), self.da)


if __name__ == "__main__":
    unittest.main()
