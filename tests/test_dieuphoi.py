import csv
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from mebo import ghichu, token_dem, trangthai
from mebo.dieuphoi import DangBan, DieuPhoi, LoiDieuPhoi

GIA = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("claude_gia.py"))]


class Vong(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.goc = self.t / "goc"
        self.goc.mkdir()
        self.src = self.t / "Cảnh 1.mp4"
        self.src.write_bytes(b"goc")
        cd = {"goc": str(self.goc), "skill": str(Path(__file__).parent.parent / "quy-trinh/skills/dung-video"),
              "thu_vien": "F:/_ThuVien", "claude": "x", "python": "python", "ffmpeg": "ffmpeg"}
        self.dp = DieuPhoi(cd, lambda: None, tao_lenh=lambda cd, ss, qu, m: GIA + ["--model", m] + (["--resume", ss] if ss else []))
        self.b = {"ten": "Chuyến đi Huế", "phan_mem": "Premiere", "muc_duyet": 6, "the_loai": "vlog",
                  "noi_dang": "TikTok", "ty_le": "9:16", "thoi_luong": "60s", "source": [str(self.src)],
                  "da_sao_luu": True, "thuong_mai": False}
        self.gia("ok")
        self.da = self.dp.tao(self.b)

    def gia(self, che_do, **them):
        p = mock.patch.dict(os.environ, GIA=che_do, **them)
        p.start()
        self.addCleanup(p.stop)

    def chay(self):
        self.dp.chay(self.da)
        self.dp.cho()
        return trangthai.doc(self.da)

    def nhan(self):
        return [json.loads(x) for x in (self.da / "nhan.jsonl").read_text(encoding="utf-8").splitlines()]

    def den_g1(self):
        self.chay()
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        with open(self.da / "Project/Docs/bang.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["file", "loai", "the"], [self.src, "A roll", ""]])

    def test_tao_du_cac_file_can(self):
        d = self.da / "Project/Docs"
        self.assertTrue(all((d / x).exists() for x in ("brief.md", "vedit.py", "kiem_kho_tang.py")))
        self.assertRegex(self.da.name, r"^001_ChuyenDiHue_\d{6}$")

    def test_tao_thieu_brief(self):
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tao({**self.b, "ten": ""})
        self.assertEqual(len(list(self.goc.iterdir())), 1)

    def test_tron_vong(self):
        t = self.chay()
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["ket_qua"]["tom_tat"]), ("cho_duyet", "G0", "Xong G0"))
        self.dp.tra_loi(self.da, {"q1": "B"}, "nhanh hơn")
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G1"))
        n = self.nhan()
        self.assertTrue(n[0]["nhan"].startswith("/mebo:dung-video ") and not n[0]["resume"])
        self.assertTrue(not n[1]["resume"] and "Chọn? → B" in n[1]["nhan"] and "nhanh hơn" in n[1]["nhan"])

    def doi(self, dieu_kien):
        het = time.time() + 10
        while not dieu_kien() and time.time() < het:
            time.sleep(0.05)
        self.assertTrue(dieu_kien())

    def test_luu_phien_ngay_khi_co(self):
        self.gia("ngu_sau_tin")
        self.dp.chay(self.da)
        self.doi(lambda: trangthai.doc(self.da)["session_id"] == "phien-1")
        self.assertTrue(trangthai.doc(self.da)["viec"]["da_gui"])
        self.dp.tam_dung(self.da)
        self.dp.cho()
        b = token_dem.bang(self.da)["tong"]
        self.assertEqual((b["ghi_cache"], b["usd"], b["chua_tron"]), (60952, 0, True))
        # app tắt đột ngột rồi mở lại: nối đúng phiên cũ
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "trang_thai": "dang_chay"})
        trangthai.khoi_phuc(self.goc)
        self.gia("ok")
        self.chay()
        self.assertTrue(self.nhan()[-1]["resume"])
        self.assertIn("đừng làm lại phần đã xong", self.nhan()[-1]["nhan"])

    def test_mat_phien_thi_mo_phien_moi(self):
        self.chay()
        self.gia("mat_phien")
        self.dp.tra_loi(self.da, {}, "đổi cách mở", duyet=False)
        self.dp.cho()
        n = self.nhan()
        self.assertEqual([x["resume"] for x in n[-2:]], [True, False])
        self.assertTrue(n[-1]["nhan"].startswith("/") and "đổi cách mở" in n[-1]["nhan"])
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "cho_duyet")

    def test_qua_cong_thi_phien_moi(self):
        self.chay()
        (self.da / "Project/Docs/app/tiep-noi.md").write_text("x", encoding="utf-8")
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertFalse(n["resume"])
        self.assertTrue(n["nhan"].startswith("/") and "tiep-noi.md" in n["nhan"] and "đã duyệt cổng G0" in n["nhan"])

    def test_cau_bo_trong_thi_nhac_lai_de_xuat(self):
        self.chay()
        self.dp.tra_loi(self.da, {})
        self.dp.cho()
        self.assertIn("Chọn? → chưa trả lời, dùng đề xuất của bạn: A", self.nhan()[-1]["nhan"])

    def test_bao_truoc_dung_luong_trong(self):
        self.chay()
        self.assertRegex(self.nhan()[0]["nhan"], r"Ổ dự án còn trống \d+ GB")

    def test_thieu_tiep_noi_van_chay(self):
        self.chay()
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertIn("đọc brief.md, chon-loc.md, dan-y.md nếu có", self.nhan()[-1]["nhan"])

    def test_yeu_cau_sua_thi_giu_phien(self):
        self.chay()
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertTrue(n["resume"] and not n["nhan"].startswith("/"))

    def test_ba_chot_sua_o_g1_giu_phien(self):
        self.da = self.dp.tao({**self.b, "ten": "E", "muc_duyet": 3})
        self.chay()
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        self.assertTrue(self.nhan()[-1]["resume"])

    def test_du_an_tao_truoc_ban_nay(self):
        self.chay()
        t = trangthai.doc(self.da)
        del t["phien_giai_doan"], t["phien_model"]
        trangthai.ghi(self.da, t)
        self.dp.tra_loi(self.da, {"q1": "B"})
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertTrue(not n["resume"] and "Chọn? → B" in n["nhan"])

    def test_hoi_khi_khong_con_phien(self):
        self.chay()
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "phien_giai_doan": None})
        self.dp.hoi(self.da, "Sao vậy?")
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertTrue(not n["resume"] and not n["nhan"].startswith("/") and "brief.md" in n["nhan"])
        self.assertIsNone(trangthai.doc(self.da)["phien_giai_doan"])

    def test_token_theo_giai_doan(self):
        self.chay()
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        self.dp.hoi(self.da, "Sao?")
        self.dp.cho()
        b = token_dem.bang(self.da)
        self.assertEqual((b["theo_giai_doan"]["G0"]["ghi_cache"], b["theo_giai_doan"]["hoi"]["goi"]), (200, 1))
        self.assertAlmostEqual(b["theo_giai_doan"]["G0"]["usd"], 1.48)

    def test_yeu_cau_sua_thi_lam_lai_giai_doan(self):
        self.chay()
        self.dp.tra_loi(self.da, {}, "đổi cách mở", duyet=False)
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["giai_doan"], "G0")

    def test_mot_du_an_mot_luc(self):
        b = self.dp.tao({**self.b, "ten": "B"})
        self.gia("ngu")
        self.dp.chay(self.da)
        with self.assertRaises(DangBan):
            self.dp.chay(b)
        self.dp.tam_dung(self.da)
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "tam_dung")

    def test_dung_ma_khong_co_ket_qua(self):
        self.gia("khong_ket_qua")
        t = self.chay()
        self.assertEqual(t["trang_thai"], "loi")
        self.assertIn("Claude dừng mà chưa gửi kết quả", t["thong_bao"])

    def test_ket_qua_cu_khong_duoc_dung_lai(self):
        self.chay()
        self.gia("khong_ket_qua")
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "loi")

    def test_het_han_muc_giu_phien_va_cau_tra_loi(self):
        self.chay()
        self.gia("het_han_muc")
        self.dp.tra_loi(self.da, {"q1": "B"}, "nhớ câu này")
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["session_id"]), ("tam_dung", "phien-1"))
        self.gia("ok")
        t = self.chay()
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G1"))
        self.assertTrue(self.nhan()[-1]["resume"] and "nhớ câu này" in self.nhan()[-1]["nhan"])

    def test_source_doi_thi_dung(self):
        self.gia("sua_source", GIA_SOURCE=str(self.src))
        t = self.chay()
        self.assertEqual(t["trang_thai"], "loi")
        self.assertIn("Cảnh 1.mp4", t["thong_bao"])

    def test_g1_chua_di_chuyen_thi_khong_qua(self):
        self.den_g1()
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tra_loi(self.da, {"q1": "A"})
        self.assertTrue(self.src.exists())

    def test_chi_di_chuyen_o_g1(self):
        self.chay()
        with self.assertRaises(LoiDieuPhoi):
            self.dp.duyet_source(self.da)

    def test_di_chuyen_roi_qua_g2(self):
        self.den_g1()
        self.dp.duyet_source(self.da)
        self.assertFalse(self.src.exists())
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["giai_doan"], "G2")

    def test_chua_sao_luu_can_xac_nhan(self):
        self.b["da_sao_luu"] = False
        self.da = self.dp.tao({**self.b, "ten": "C"})
        self.den_g1()
        with self.assertRaises(LoiDieuPhoi):
            self.dp.duyet_source(self.da)
        self.assertTrue(self.src.exists())
        self.dp.duyet_source(self.da, xac_nhan_chua_sao_luu=True)
        self.assertFalse(self.src.exists())

    def test_ba_chot_xin_dung_o_g1(self):
        self.da = self.dp.tao({**self.b, "ten": "D", "muc_duyet": 3})
        self.assertEqual(self.chay()["giai_doan"], "G1")
        self.assertIn("nhanh 3 chốt", self.nhan()[0]["nhan"])

    def test_duyet_g5_can_ban_cuoi(self):
        self.gia("khong_hoi")
        t = trangthai.doc(self.da)
        trangthai.ghi(self.da, {**t, "giai_doan": "G5", "trang_thai": "cho_duyet", "ket_qua": {"cau_hoi": []}})
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tra_loi(self.da, {})
        (self.da / "Export/Final/a.mp4").write_bytes(b"x")
        self.dp.tra_loi(self.da, {})
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "xong")

    def test_claude_khong_tu_danh_dau_xong(self):
        (self.da / "Export/Final/a.mp4").write_bytes(b"x")
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G5"})
        self.gia("xong")
        self.assertEqual(self.chay()["trang_thai"], "cho_duyet")
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "xong")

    def test_tra_loi_khi_claude_bao_loi(self):
        self.gia("bao_loi")
        self.assertEqual(self.chay()["trang_thai"], "loi")
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tra_loi(self.da, {})
        self.gia("ok")
        self.dp.tra_loi(self.da, {}, "source ở chỗ khác", duyet=False)
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G0"))

    def test_hoi_khong_doi_giai_doan(self):
        self.chay()
        self.dp.hoi(self.da, "Sao chọn mẫu này?")
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["ket_qua"]["tom_tat"]), ("cho_duyet", "G0", "Xong G0"))
        self.assertEqual([x["ai"] for x in self.dp.hoi_dap(self.da)], ["ban", "claude"])

    def test_ghi_chu_kem_tra_loi(self):
        self.chay()
        ghichu.them(self.da, "Export/Preview/a.mp4", 1, "đổi cảnh")
        self.dp.gui_ghi_chu(self.da, {"q1": "B"}, " nhanh hơn ")
        self.dp.cho()
        nhan = self.nhan()[-1]["nhan"]
        for chu in ("đổi cảnh", "Chọn? → B", "Lời nhắn thêm: nhanh hơn"):
            self.assertIn(chu, nhan)

    def test_ghi_chu(self):
        self.chay()
        ghichu.them(self.da, "Export/Preview/a.mp4", 42.5, "đổi cảnh")
        self.gia("het_han_muc")
        self.dp.gui_ghi_chu(self.da)
        self.dp.cho()
        self.assertEqual(len(ghichu.chua_gui(self.da)), 1)
        self.gia("ok")
        self.chay()
        self.assertEqual(ghichu.chua_gui(self.da), [])
        self.assertIn("0:42.5", self.nhan()[-1]["nhan"])


class GhiChu(unittest.TestCase):
    def test_moc_giay(self):
        self.assertEqual([ghichu.moc(x) for x in (0, 42.5, 59.96, 125.04, 3725)], ["0:00.0", "0:42.5", "1:00.0", "2:05.0", "1:02:05.0"])

    def test_xoa_va_loi_rong(self):
        with tempfile.TemporaryDirectory() as t:
            a = ghichu.them(Path(t), "a.mp4", 1, "x")
            ghichu.xoa(Path(t), a["id"])
            self.assertEqual(ghichu.chua_gui(Path(t)), [])
            with self.assertRaises(ValueError):
                ghichu.them(Path(t), "a.mp4", 1, "  ")


if __name__ == "__main__":
    unittest.main()
