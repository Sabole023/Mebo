"""Hồ sơ ở tab Kịch bản: nháp, sửa từng phần, AI đọc nhanh, xác nhận."""
import csv
import json
import unittest
from unittest import mock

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

    def doc_nhanh(self, che_do="ok", so=True):
        self.gia(che_do)
        self.dn.bat(self.da, so)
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

    def test_doc_kich_ban_khong_can_source(self):
        self.da = self.dp.tao({"ten": "Chưa quay", "source": [], "kb": {"kieu": "co", "chu": "Cầu. Chợ."}}, nhap=True)
        with mock.patch.object(self.dp, "cho_quet") as quet:
            d = self.doc_nhanh(so=False)
        quet.assert_not_called()
        self.assertEqual((d["tt"], d["loi"], d["cu"], d["so"]), ("xong", "", False, "chua"))
        self.assertEqual([(c["ten"], c["can"], c["clip"]) for c in d["kq"]["canh"]], [("Cầu", "", []), ("Chợ", "", [])])
        self.assertTrue(d["kq"]["nhan_xet"]["can_sua"])
        self.assertEqual(d["kq"]["chuan_bi"]["may_quay"]["chon"], "khong_ro")
        self.assertIn("source", brief.thieu_ho_so(self.dp.brief(self.da)))

    def test_so_voi_source_giu_nhan_xet(self):
        self.dp.sua_ho_so(self.da, {"kb": {"kieu": "co", "chu": "Cầu. Chợ."}})
        nx = self.doc_nhanh(so=False)["kq"]["nhan_xet"]
        self.assertIn("Không đọc được clip", self.doc_nhanh()["loi"])
        self.assertEqual(self.dn.trang_thai(self.da)["kq"]["nhan_xet"], nx)  # so hỏng thì không mất gì
        self.bang()
        d = self.doc_nhanh()
        self.assertEqual((d["cu"], d["so"], d["kq"]["nhan_xet"], [c["can"] for c in d["kq"]["canh"]]), (False, "dung", nx, ["du", "thieu"]))
        cuoi = self.nhan()[-1]["nhan"]
        self.assertNotIn('"nhan_xet"', cuoi)
        self.assertIn("1. Cầu\n2. Chợ", cuoi)
        self.dp.sua_ho_so(self.da, {"source": [str(self.src), str(self.goc)]})
        d = self.dn.trang_thai(self.da)
        self.assertEqual((d["cu"], d["so"]), (False, "cu"))
        self.dp.sua_ho_so(self.da, {"kb": {"kieu": "co", "chu": "Khác."}})
        self.assertTrue(self.dn.trang_thai(self.da)["cu"])

    def test_ket_qua_cua_ban_cu(self):
        b = self.dp.sua_ho_so(self.da, {"kb": {"kieu": "co", "chu": "Cầu."}})
        self.dn._ghi(self.da, tt="xong", kq={"canh": []}, dau=kichban.dau(b))
        d = self.dn.trang_thai(self.da)
        self.assertEqual((d["cu"], d["so"]), (False, "dung"))

    def test_phim_khong_kich_ban_van_can_source(self):
        with self.assertRaisesRegex(LoiDieuPhoi, "source"):
            self.dp.tao({"ten": "A", "source": [], "kb": {"kieu": "khong", "chu": "x"}}, nhap=True)
        self.dp.sua_ho_so(self.da, {"kb": {"kieu": "khong", "chu": ""}})
        self.bang()
        self.assertEqual(self.doc_nhanh(so=False)["so"], "dung")
        self.dp.sua_ho_so(self.da, {"source": [str(self.goc)]})
        self.assertTrue(self.dn.trang_thai(self.da)["cu"])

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
        self.assertEqual(brief.thieu_ho_so({**self.b, **DU, "kb": {"kieu": "co", "chu": " "}, "may_quay": "lut", "phu_de": "file", "font": ""}), ["font", "lut", "file_phu_de"])  # kịch bản không bắt buộc
        self.assertEqual(brief.thieu_ho_so({**self.b, **DU, "kb": {"kieu": "khong"}}), [])
        self.assertEqual(brief.thieu_ho_so({**self.b, **DU, "kb": {}, "source": []}), ["source"])


del _Vong  # để bộ test này không chạy lại cả vòng kia

if __name__ == "__main__":
    unittest.main()
