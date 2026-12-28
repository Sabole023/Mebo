import sys
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from mebo import brief, caidat, claude_code

DU = {"ten": "Chuyến đi (Huế)", "phan_mem": "Premiere", "muc_duyet": 6, "the_loai": "vlog",
      "noi_dang": "TikTok", "ty_le": "9:16", "thoi_luong": "60s",
      "source": ["F:/a b/Cảnh 1.mp4"], "da_sao_luu": False, "thuong_mai": False}


class Brief(unittest.TestCase):
    def test_du_thi_khong_thieu(self):
        self.assertEqual(brief.thieu(DU), [])

    def test_thieu_ten(self):
        self.assertEqual(brief.thieu({**DU, "ten": "  "}), ["ten"])

    def test_ten_khong_co_chu_nao(self):
        self.assertEqual(brief.thieu({**DU, "ten": "!!!"}), ["ten"])

    def test_chua_tra_loi_thuong_mai(self):
        self.assertEqual(brief.thieu({**DU, "thuong_mai": None}), ["thuong_mai"])

    def test_de_xuat_duoc_tinh_la_du(self):
        self.assertEqual(brief.thieu({**DU, "ty_le": "de_xuat"}), [])

    def test_de_xuat_khong_dung_cho_phan_mem(self):
        self.assertEqual(brief.thieu({**DU, "phan_mem": "de_xuat"}), ["phan_mem"])

    def test_rong_thi_thieu_theo_thu_tu_form(self):
        self.assertEqual(brief.thieu({}), ["ten", "phan_mem", "muc_duyet", "the_loai", "noi_dang", "ty_le",
                                           "thoi_luong", "source", "da_sao_luu", "thuong_mai"])

    def test_md_giu_dau_va_duong_dan(self):
        self.assertIn("F:/a b/Cảnh 1.mp4", brief.ghi_md(DU))

    def test_md_ghi_ro_ca_nhan(self):
        self.assertIn("Chỉ dùng cá nhân: được dùng tài sản _ChiCaNhan", brief.ghi_md(DU))

    def test_md_thuong_mai(self):
        self.assertIn("Có thu tiền hoặc quảng cáo: không dùng tài sản _ChiCaNhan", brief.ghi_md({**DU, "thuong_mai": True}))

    def test_md_de_xuat_viet_thanh_loi(self):
        md = brief.ghi_md({**DU, "ty_le": "de_xuat"})
        self.assertIn("Tỷ lệ khung: Để Claude đề xuất", md)
        self.assertNotIn("de_xuat", md)


class CaiDat(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.f = self.d / "caidat.json"

    def test_thieu_file_thi_mac_dinh(self):
        self.assertEqual(caidat.doc(self.f)["goc"], caidat.mac_dinh()["goc"])

    def test_file_hong_thi_giu_ban_hong(self):
        self.f.write_text("{hong", encoding="utf-8")
        self.assertEqual(caidat.doc(self.f)["goc"], caidat.mac_dinh()["goc"])
        self.assertEqual((self.d / "caidat.json.hong").read_text(encoding="utf-8"), "{hong")

    def test_may_khong_co_o_f(self):
        d = caidat.mac_dinh(self.d / "khong-co", self.d / "nha")
        self.assertEqual(Path(d["goc"]), self.d / "nha/Videos/Mebo")
        self.assertTrue((Path(d["thu_vien"]) / "licenses.csv").exists())
        (Path(d["thu_vien"]) / "licenses.csv").write_text("cua toi", encoding="utf-8")
        caidat.mac_dinh(self.d / "khong-co", self.d / "nha")
        self.assertEqual((Path(d["thu_vien"]) / "licenses.csv").read_text(encoding="utf-8"), "cua toi")

    def test_may_co_thu_vien_san(self):
        (self.d / "_ThuVien").mkdir()
        self.assertEqual(Path(caidat.mac_dinh(self.d, self.d / "nha")["goc"]), self.d)
        self.assertFalse((self.d / "nha").exists())

    def test_ho_so_tao_tu_mau(self):
        (self.d / "ho-so-mau.md").write_text("mau", encoding="utf-8")
        caidat.tao_ho_so(self.d)
        f = self.d / "ho-so-nguoi-dung.md"
        self.assertEqual(f.read_text(encoding="utf-8"), "mau")
        f.write_text("cua toi", encoding="utf-8")
        caidat.tao_ho_so(self.d)
        self.assertEqual(f.read_text(encoding="utf-8"), "cua toi")

    def test_bo_cuc_la_thi_ve_mac_dinh(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "c.json"
            f.write_text('{"goc": "a", "thu_vien": "b", "bo_cuc": "la"}', encoding="utf-8")
            self.assertEqual(caidat.doc(f)["bo_cuc"], "rap_phim")

    def test_ghi_doc_lai(self):
        caidat.ghi(self.f, {"goc": "D:/Phim Huế"})
        self.assertEqual(caidat.doc(self.f)["goc"], "D:/Phim Huế")
        self.assertEqual(json.loads(self.f.read_text(encoding="utf-8")), {"goc": "D:/Phim Huế"})

    def test_kiem_tra_bao_thieu(self):
        cd = {**caidat.doc(self.f), "claude": str(self.d / "khong-co.exe")}
        with mock.patch("mebo.caidat.tim_claude", return_value=None):
            self.assertFalse(claude_code.kiem(cd)[0]["dat"])
        with mock.patch("mebo.caidat.tim_claude", return_value=sys.executable):  # đường dẫn cũ đã hỏng thì dùng bản tìm thấy
            self.assertEqual(caidat.duong_claude(cd), sys.executable)

    def test_tim_claude_chon_ban_moi_nhat(self):
        for b in ("2.1.99", "2.1.358"):
            p = self.d / "Claude-Data/claude_x/claude-code" / b / "abc"
            p.mkdir(parents=True)
            (p / "claude.exe").touch()
        self.assertIn("2.1.358", caidat.tim_claude(self.d))

    def test_tim_claude_vua_cai_chua_co_trong_path(self):
        p = self.d / ".local/bin/claude.exe"
        p.parent.mkdir(parents=True)
        p.touch()
        with mock.patch("mebo.caidat.shutil.which", return_value=None), mock.patch("mebo.caidat.Path.home", return_value=self.d):
            self.assertEqual(caidat.tim_claude(), str(p))

    def test_tim_claude_khong_co(self):
        self.assertIsNone(caidat.tim_claude(self.d))


if __name__ == "__main__":
    unittest.main()
