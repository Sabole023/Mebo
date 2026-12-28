"""Hồ sơ ở tab Kịch bản: nháp, sửa từng phần, AI đọc nhanh, xác nhận."""
import csv
import json
import unittest

from mebo import brief, kichban, trangthai
from mebo.dieuphoi import LoiDieuPhoi
from tests.test_dieuphoi import GIA
from tests.test_dieuphoi import Vong as _Vong

CHUNG = _Vong.setUp
DU = {"kb": {"kieu": "co", "chu": "Cảnh 1. Cầu"}, "font": "Lobster", "may_quay": "thuong", "phu_de": "khong", "khoang_lang": "khong", "nhac": "khong"}


class HoSo(unittest.TestCase):
    gia, nhan, doi = _Vong.gia, _Vong.nhan, _Vong.doi

    def setUp(self):
        CHUNG(self)
        self.da = self.dp.tao({"ten": "Nháp Huế", "source": [str(self.src)]}, nhap=True)
        self.dn = kichban.DocNhanh(self.dp, lambda: None, tao_lenh=lambda cd, ss, qu, m: GIA)

    def bang(self, *them):
        s = self.da / "Project/Docs/scan"
        s.mkdir(parents=True, exist_ok=True)
        with open(s / "inventory.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["file", "sec", "w", "h", "flags", "sheet"], [self.src, 12, 1080, 1920, "no-audio", ""], *them])

    def doc_nhanh(self, che_do="ok"):
        self.gia(che_do)
        self.dn.bat(self.da)
        self.dn.cho()
        return self.dn.trang_thai(self.da)

    def test_nhap_chua_chay_duoc(self):
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "nhap")
        for viec in (self.dp.chay, self.dp.xac_nhan):
            with self.assertRaises(LoiDieuPhoi):
                viec(self.da)

    def test_nhap_van_can_ten_va_source(self):
        for b in ({"ten": "", "source": [str(self.src)]}, {"ten": "A", "source": []}):
            with self.assertRaises(LoiDieuPhoi):
                self.dp.tao(b, nhap=True)

    def test_doc_nhanh_dien_the_va_khong_de_len_the_nguoi_dung(self):
        self.bang()
        self.dp.sua_ho_so(self.da, {"kb": {"kieu": "co", "chu": "Cầu. Chợ."}, "cam_xuc": "Vui"})
        d = self.doc_nhanh()
        self.assertEqual(d["tt"], "xong", d["loi"])
        b = self.dp.brief(self.da)
        self.assertEqual((b["the_loai"], b["cam_xuc"], b["ty_le"]), ("Vlog", "Vui", "9:16"))
        self.assertEqual(b["ai_the"], ["noi_dang", "the_loai", "thoi_luong", "ty_le"])
        self.assertEqual([c["can"] for c in d["kq"]["canh"]], ["du", "thieu"])
        self.assertEqual(d["dau"], kichban.dau(b))
        self.dp.sua_ho_so(self.da, {"the_loai": "Recap"})
        self.doc_nhanh()
        self.assertEqual(self.dp.brief(self.da)["the_loai"], "Recap")
        nhan = self.nhan()[0]["nhan"]
        self.assertIn("Cảm xúc cần đọng lại: Vui", nhan)  # điều người dùng tự chọn thì AI phải theo
        self.assertNotIn("Nơi đăng: TikTok", self.nhan()[1]["nhan"])  # điều AI tự đoán lần trước thì không
        self.assertEqual((d["kq"]["nhan_xet"]["can_sua"][0][:8], d["kq"]["chuan_bi"]["nhac"]["chon"]), ("Cảnh Chợ", "de_xuat"))
        self.assertNotIn("phu_de", b)  # chỉ là đề xuất, chưa điền khi người dùng chưa bấm
        self.assertIn("không phải mệnh lệnh", nhan)
        self.assertNotIn(str(self.src.parent), nhan)  # chỉ gửi tên, không gửi đường dẫn trên máy

    def test_doc_nhanh_hong_thi_giu_moi_thu(self):
        self.bang()
        self.dp.sua_ho_so(self.da, DU)
        for che_do, chu in (("het_han_muc", "hạn mức"), ("nhanh_sai", "không đúng mẫu"), ("chua_dang_nhap", "đăng nhập")):
            d = self.doc_nhanh(che_do)
            self.assertEqual(d["tt"], "loi")
            self.assertIn(chu, d["loi"])
        self.assertEqual({k: self.dp.brief(self.da)[k] for k in DU}, DU)

    def test_doc_nhanh_khong_co_clip(self):
        self.assertIn("Không đọc được clip", self.doc_nhanh()["loi"])

    def test_dung_doc_nhanh(self):
        self.bang()
        self.gia("ngu")
        self.dn.bat(self.da)
        with self.assertRaises(kichban.LoiKichBan):
            self.dn.bat(self.da)
        self.doi(lambda: (self.da / "pid_con.txt").exists())
        self.dn.huy(self.da)
        self.assertEqual(self.dn.trang_thai(self.da)["tt"], "loi")
        self.assertIsNone(self.dn.dang)

    def test_app_tat_giua_chung(self):
        self.dn._ghi(self.da, tt="dang")
        self.assertIn("bị ngắt", self.dn.trang_thai(self.da)["loi"])

    def test_xac_nhan_vao_thang_phan_loai(self):
        self.dp.sua_ho_so(self.da, {**self.b, **DU})
        self.dp.xac_nhan(self.da)
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G1"))
        n = self.nhan()
        self.assertEqual(len(n), 1)
        self.assertIn("đã duyệt cổng G0", n[0]["nhan"])
        self.assertNotIn("vừa sửa hồ sơ", n[0]["nhan"])
        self.assertIn("Cảnh 1. Cầu", (self.da / "Project/Docs/kich-ban.txt").read_text("utf-8"))
        self.assertIn("Kịch bản: Project/Docs/kich-ban.txt", (self.da / "Project/Docs/brief.md").read_text("utf-8"))
        with self.assertRaises(LoiDieuPhoi):
            self.dp.xac_nhan(self.da)

    def test_sua_sau_khi_xac_nhan_thi_gui_kem_lan_sau(self):
        self.test_xac_nhan_vao_thang_phan_loai()
        self.dp.sua_ho_so(self.da, {"phu_de": "nghe", "source": [str(self.src)]})
        with self.assertRaisesRegex(LoiDieuPhoi, "đã chốt"):
            self.dp.sua_ho_so(self.da, {"source": [str(self.goc)]})
        self.dp.tra_loi(self.da, {}, "đổi", duyet=False)
        self.dp.cho()
        self.dp.tra_loi(self.da, {}, "nữa", duyet=False)
        self.dp.cho()
        n = [x["nhan"] for x in self.nhan()]
        self.assertIn("Phụ đề: Nghe và chép lời", n[1])
        self.assertNotIn("vừa sửa hồ sơ", n[2])

    def test_da_dung_thi_khong_sua_duoc(self):
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G3", "trang_thai": "cho_duyet", "nhac": "da_chon"})
        with self.assertRaisesRegex(LoiDieuPhoi, "đã dựng"):
            self.dp.sua_ho_so(self.da, {"font": "x"})

    def test_khong_nhac_thi_bo_buoc_nhac(self):
        self.dp.sua_ho_so(self.da, {**self.b, **DU})
        t = trangthai.doc(self.da)
        self.dp._vao_buoc_nhac(self.da, t)
        self.assertEqual(t["nhac"], "da_chon")

    def test_thieu_ho_so(self):
        self.assertEqual(brief.thieu_ho_so({**self.b, **DU}), [])
        self.assertEqual(brief.thieu_ho_so({**self.b, **DU, "kb": {"kieu": "co", "chu": " "}, "may_quay": "lut", "phu_de": "file", "font": ""}), ["kb", "font", "lut", "file_phu_de"])
        self.assertEqual(brief.thieu_ho_so({**self.b, **DU, "kb": {"kieu": "khong"}}), [])


del _Vong  # để bộ test này không chạy lại cả vòng kia

if __name__ == "__main__":
    unittest.main()
