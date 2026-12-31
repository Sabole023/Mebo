import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from mebo import kichban as K
from mebo import tai_lieu as T

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
MA = ["a", "b", "c"]


def doc(p):
    return T.mo(p)["chu"]


class DocFile(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def docx(self, than):
        p = self.d / "Kịch bản Huế.docx"
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("word/document.xml", f"<w:document {W}><w:body>{than}</w:body></w:document>")
        return p

    def test_word_co_doan_bang_va_xuong_dong(self):
        p = self.docx("<w:p><w:r><w:t>Cảnh 1. </w:t></w:r><w:r><w:t>Cầu Trường Tiền</w:t><w:br/><w:t>sương sớm</w:t></w:r></w:p>"
                      "<w:tbl><w:tr><w:tc><w:p><w:r><w:t>2</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Bà đi chợ</w:t></w:r></w:p></w:tc></w:tr></w:tbl>")
        self.assertEqual(doc(p), "Cảnh 1. Cầu Trường Tiền\nsương sớm\n2 | Bà đi chợ")

    def test_txt_cac_kieu_ma_hoa(self):
        for ma in ("utf-8", "utf-8-sig", "utf-16"):
            p = self.d / f"{ma}.txt"
            p.write_bytes("Đêm ở Huế\r\nMưa".encode(ma))
            self.assertEqual(doc(p), "Đêm ở Huế\nMưa")

    def test_bao_loi_de_hieu(self):
        rong, hong = self.d / "a.txt", self.d / "b.docx"
        rong.write_text("  \n ", encoding="utf-8")
        hong.write_bytes(b"khong phai zip")
        for p, chu in ((rong, "không có chữ"), (hong, "Word"), (self.d / "x.zip", "Word, PDF"), (self.d / "mat.txt", "Không mở được")):
            with self.assertRaisesRegex(T.LoiTaiLieu, chu):
                doc(p)


class Kiem(unittest.TestCase):
    def test_lay_json_giua_loi_noi(self):
        kq = K.kiem('Đây:\n```json\n' + json.dumps({"the_loai": "Vlog", "cam_xuc": "Hoài  niệm", "noi_dang": "TikTok | YouTube", "font": ["baloo 2", "Lạ"],
                    "canh": [{"ten": "Cầu", "can": "du", "clip": [1, 1, 9, "2"], "ly_do": "rõ"}, {"ten": "Chợ", "can": "du", "clip": [7]}, {"ten": "Vẫy tay", "can": "thieu", "clip": [2]}, "rác"]}) + "\n```", MA, ["Baloo 2"], True)
        self.assertEqual(kq["the"], {"the_loai": "Vlog", "cam_xuc": "Hoài niệm"})
        self.assertEqual(kq["font"], ["Baloo 2"])
        self.assertEqual([(c["can"], c["clip"]) for c in kq["canh"]], [("du", ["a"]), ("nghi", []), ("thieu", [])])

    def test_nhan_xet_va_de_xuat(self):
        d = {"canh": [{"ten": "Cầu", "can": "nghi"}], "nhan_xet": {"tom": " Rõ  ý ", "tot": ["a", 3, "b", "c"], "can_sua": ["1", "", "2", "3", "4"]},
             "chuan_bi": {"ty_le": {"chon": "9:16", "ly_do": "TikTok"}, "phu_de": {"chon": "kich_ban", "ly_do": 5}, "khoang_lang": "vua", "may_quay": {"chon": "slog3"}, "nhac": {"chon": "co"}, "thuong_mai": {"chon": True}}}
        kq = K.kiem(json.dumps(d), MA, [], True)
        self.assertEqual(kq["nhan_xet"], {"tom": "Rõ ý", "hinh": "", "tot": ["a", "b"], "can_sua": ["1", "2", "3"]})
        self.assertEqual(kq["chuan_bi"], {"ty_le": {"chon": "9:16", "ly_do": "TikTok"}, "phu_de": {"chon": "kich_ban", "ly_do": ""}})
        kq = K.kiem(json.dumps({**d, "nhom": []}), MA, [], False)
        self.assertEqual((kq["nhan_xet"], list(kq["chuan_bi"])), (None, ["ty_le"]))  # không có kịch bản thì không nhận xét, không lấy lời từ kịch bản

    def test_ai_khong_tu_them_hai(self):
        for ai, con in (("Vlog + Hài", "Vlog"), ("Vlog hài", "Vlog"), ("Hài hước, Recap", "Recap"), ("Hài", None), ("Comedy", None), ("Vlog", "Vlog")):
            kq = K.kiem(json.dumps({"canh": [{"ten": "Cầu"}], "the_loai": ai}), MA, [], True)
            self.assertEqual(kq["the"].get("the_loai"), con, ai)

    def test_thieu_nhan_xet_van_dung_duoc(self):
        for them in ({}, {"nhan_xet": "hay", "chuan_bi": [1]}, {"nhan_xet": {"tot": "x"}, "chuan_bi": {"nhac": {"chon": ["khong"]}}}):
            kq = K.kiem(json.dumps({"canh": [{"ten": "Cầu"}], **them}), MA, [], True)
            self.assertEqual((kq["nhan_xet"], kq["chuan_bi"]), (None, {}))

    def test_chua_co_clip_thi_khong_noi_du_thieu(self):
        d = {"canh": [{"ten": "Cầu", "can": "du", "clip": [1], "ly_do": "toàn cảnh cầu"}], "chuan_bi": {"may_quay": {"chon": "thuong"}}}
        kq = K.kiem(json.dumps(d), [], [], True)
        self.assertEqual(kq["canh"], [{"ten": "Cầu", "can": "", "clip": [], "ly_do": "toàn cảnh cầu", "y_do": "", "hinh": []}])
        self.assertEqual(kq["chuan_bi"]["may_quay"]["chon"], "khong_ro")
        nhan = K._loi_nhan({"kieu": "co", "chu": "Cầu"}, [], [], {}, [], set(), 0)
        for x in ("Danh sách clip", "may_quay", "đoán theo tên file"):
            self.assertNotIn(x, nhan)

    def test_xin_nhan_xet_khi_co_kich_ban(self):
        nhan = lambda kieu, da="": K._loi_nhan({"kieu": kieu, "chu": "Cầu"}, [], [], {}, [], set(), 0, da)
        self.assertIn('"nhan_xet"', nhan("co"))
        self.assertNotIn('"nhan_xet"', nhan("khong"))
        self.assertNotIn("kich_ban", nhan("khong"))
        self.assertIn('"chuan_bi"', nhan("khong"))
        self.assertIn("Đăng ở: YouTube", nhan("co", "Đăng ở: YouTube"))

    def test_khong_kich_ban_thi_lay_nhom(self):
        kq = K.kiem('{"nhom": [{"ten": "Phố", "clip": [1, 3]}, {"ten": "Rỗng", "clip": []}], "canh": 5, "font": 3}', MA, [], False)
        self.assertEqual(kq["nhom"], [{"ten": "Phố", "clip": ["a", "c"]}])

    def test_sai_mau_thi_bao(self):
        for chu in ("Xin lỗi", "", "[1]", '{"canh": []}', '{"canh": ['):
            with self.assertRaises(K.LoiKichBan):
                K.kiem(chu, MA, [], True)


class Khac(unittest.TestCase):
    def test_nhan_ra_loi_thoai(self):
        for chu in ('Bà nói "Cá tươi"', "- Mẹ ơi", "LAN: Đi thôi"):
            self.assertTrue(K.co_thoai(chu), chu)
        self.assertFalse(K.co_thoai("Cảnh 1. Sáng sớm trên cầu.\nĐạp xe qua phố"))

    def test_font_trong_thu_vien(self):
        with tempfile.TemporaryDirectory() as t:
            for f in ("Fonts/Baloo 2/Baloo2-Regular.ttf", "Fonts/Baloo 2/Baloo2-Bold.ttf", "Fonts/_ChiCaNhan/Reich/Reich.otf", "Fonts/Lobster/OFL.txt"):
                (Path(t) / f).parent.mkdir(parents=True, exist_ok=True)
                (Path(t) / f).touch()
            ds = K.cac_font(t)
            self.assertEqual([(f["ten"], Path(f["tep"]).name) for f in ds], [("Baloo 2", "Baloo2-Bold.ttf"), ("Reich", "Reich.otf")])
            self.assertEqual([f["ten"] for f in K.cac_font(t, True)], ["Baloo 2"])

    def test_may_chua_co_thu_vien_font(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertIn("Arial", [f["ten"] for f in K.cac_font(t)])

    def test_dau_doi_khi_kich_ban_hoac_source_doi(self):
        b = {"kb": {"kieu": "co", "chu": "A"}, "source": ["x"]}
        self.assertEqual(K.dau(b), K.dau({**b, "ten": "khác", "kb": {"kieu": "co", "chu": "A\n"}}))
        self.assertNotEqual(K.dau(b), K.dau({**b, "source": ["y"]}))
        self.assertNotEqual(K.dau(b), K.dau({**b, "kb": {"kieu": "khong", "chu": "A"}}))


if __name__ == "__main__":
    unittest.main()
