"""Phân tích dạng chat: nhắn, tin chờ, sửa tin, thứ tự cảnh, soát phụ đề."""
import json
import tempfile
import unittest
from pathlib import Path

from mebo import canhphim, phude, trangthai
from mebo.dieuphoi import LoiDieuPhoi
from tests.test_dieuphoi import Vong as _Vong

CHUNG = _Vong.setUp
CANH = {"canh": [{"id": "SC01", "ten": "Cầu", "giay": 5, "clip": ["Cảnh 1.mp4"], "y": "sương"}, {"id": "SC02", "ten": "Chợ", "giay": 4}, {"id": "SC03", "ten": "Bà cười", "giay": 3}]}


def ids(d):
    return [c["id"] for c in d["canh"]]


class CanhPhim(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.viet(CANH)

    def viet(self, d):
        (self.d / canhphim.F).parent.mkdir(parents=True, exist_ok=True)
        (self.d / canhphim.F).write_text(d if isinstance(d, str) else json.dumps(d), encoding="utf-8")

    def plan(self, *ghi):
        (self.d / "Project/Docs/plan.csv").write_text("track,file,in,out,note\n" + "".join(f"V1+A1,a.mp4,0,1,{g}\n" for g in ghi), encoding="utf-8")
        return canhphim.lech(self.d, "plan.csv")

    def test_file_ai_viet_au(self):
        self.viet({"canh": [{"ten": " A ", "giay": "x"}, {"id": "SC1", "ten": "B", "clip": "sai"}, {"id": "sc01", "ten": "C"}, {"ten": ""}, 5]})
        d = canhphim.tho(self.d)
        self.assertEqual([(c["id"], c["ten"], c["giay"], c["clip"]) for c in d["canh"]], [("SC02", "A", 0, []), ("SC01", "B", 0, []), ("SC03", "C", 0, [])])
        for x in ("{", "[]", '{"canh": 3}', '{"canh": [{}]}'):
            self.viet(x)
            self.assertIsNone(canhphim.doc(self.d, []))

    def test_xep_bo_va_hoan_tac(self):
        canhphim.xep(self.d, ["SC03", "SC01"])
        d = canhphim.tho(self.d)
        self.assertEqual((ids(d), [c["id"] for c in d["bo"]], d["nguoi_dung"]), (["SC03", "SC01"], ["SC02"], True))
        self.assertIn("người dùng đã xếp", canhphim.loi_nhan(self.d))
        self.assertIn("không dựng: SC02 Chợ", canhphim.loi_nhan(self.d))
        canhphim.xep(self.d, ["SC03", "SC01", "SC02"])
        canhphim.hoan_tac(self.d)
        canhphim.hoan_tac(self.d)
        self.assertEqual(ids(canhphim.tho(self.d)), ["SC01", "SC02", "SC03"])
        with self.assertRaises(canhphim.LoiCanh):
            canhphim.hoan_tac(self.d)
        for sai in ([], ["SC01", "SC01"], ["SC09"], "SC01"):
            with self.assertRaises(canhphim.LoiCanh):
                canhphim.xep(self.d, sai)

    def test_anh_cua_canh(self):
        d = canhphim.doc(self.d, [{"file": "Cảnh 1.mp4", "noi": "x", "anh": "a.jpg"}])
        self.assertEqual([c["anh"] for c in d["canh"]], ["a.jpg", None, None])

    def test_doi_chieu_voi_ban_dung(self):
        self.assertEqual(self.plan("SC01_Cau", "SC02_Cho", "SC01_Cau", "SC03_Ba"), [])
        self.assertEqual(self.plan("SC02_Cho", "SC01_Cau"), ["Thiếu cảnh Bà cười", "Thứ tự khác danh sách: Chợ, Cầu"])
        self.assertIn("chưa đối chiếu", self.plan("Cau")[0])
        canhphim.xep(self.d, ["SC01", "SC03"])
        self.assertEqual(self.plan("SC1", "SC2", "SC3"), ["Vẫn còn cảnh đã bỏ: Chợ"])


class Chat(unittest.TestCase):
    gia, nhan, doi = _Vong.gia, _Vong.nhan, _Vong.doi

    def setUp(self):
        CHUNG(self)
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G2"})
        self.dp.chay(self.da)
        self.dp.cho()
        self.t = trangthai.doc(self.da)

    def hoi(self, chu, che_do="ok"):
        self.gia(che_do)
        self.dp.hoi(self.da, chu)
        self.dp.cho()

    def phim(self):
        return canhphim.tho(self.da)

    def test_nhan_doi_dan_y(self):
        self.assertEqual((self.t["giai_doan"], self.t["trang_thai"], ids(self.phim())), ("G2", "cho_duyet", ["SC01", "SC02", "SC03"]))
        self.hoi("đưa bà cười lên đầu", "doi_canh")
        self.assertEqual(ids(self.phim()), ["SC03", "SC02", "SC01"])
        t = trangthai.doc(self.da)
        self.assertEqual((t["giai_doan"], t["trang_thai"], t["ket_qua"]), ("G2", "cho_duyet", self.t["ket_qua"]))  # câu hỏi còn nguyên, không tự qua bước
        self.assertIn("ĐƯỢC SỬA DÀN Ý", self.nhan()[-1]["nhan"])
        self.dp.xep_canh(self.da, None)
        self.assertEqual(ids(self.phim()), ["SC01", "SC02", "SC03"])

    def test_buoc_khac_thi_chi_hoi_dap(self):
        trangthai.ghi(self.da, {**self.t, "giai_doan": "G3", "nhac": "da_chon"})
        self.hoi("đổi đi", "doi_canh")
        self.assertEqual(ids(self.phim()), ["SC01", "SC02", "SC03"])
        with self.assertRaises(LoiDieuPhoi):
            self.dp.xep_canh(self.da, ["SC01"])

    def test_ai_viet_hong_thi_giu_ban_truoc(self):
        self.hoi("đổi", "hong_canh")
        self.assertEqual(ids(self.phim()), ["SC01", "SC02", "SC03"])
        self.assertIn("giữ bản trước", trangthai.doc(self.da)["thong_bao"])

    def test_sua_tin_vua_gui(self):
        self.hoi("đảo hết", "doi_canh")
        self.gia("ok")
        self.dp.sua_tin(self.da, "chỉ hỏi thôi")
        self.dp.cho()
        self.assertEqual(ids(self.phim()), ["SC01", "SC02", "SC03"])
        self.assertEqual([x["chu"] for x in self.dp.hoi_dap(self.da)], ["chỉ hỏi thôi", "Xong"])
        self.assertIn("bỏ hẳn tin cũ «đảo hết»", self.nhan()[-1]["nhan"])

    def test_sua_tin_khi_nguoi_dung_da_xep_lai(self):
        self.hoi("đảo hết", "doi_canh")
        self.dp.xep_canh(self.da, ["SC02", "SC03", "SC01"])
        self.gia("ok")
        self.dp.sua_tin(self.da, "khác")
        self.dp.cho()
        self.assertEqual(ids(self.phim()), ["SC02", "SC03", "SC01"])
        self.assertIn("giữ phần họ đổi", self.nhan()[-1]["nhan"])

    def test_sua_tin_dang_tra_loi_kem_tin_cho(self):
        self.gia("ngu")
        self.dp.hoi(self.da, "tin cũ")
        self.doi(lambda: (self.da / "pid_con.txt").exists())
        self.dp.hoi(self.da, "tin chờ")
        self.gia("ok")
        self.dp.sua_tin(self.da, "tin mới")
        self.dp.cho()
        self.assertEqual([x["chu"] for x in self.dp.hoi_dap(self.da)], ["tin mới\ntin chờ", "Xong"])
        self.assertEqual(self.dp.tin_cho(self.da), [])

    def test_tra_loi_nhanh_khong_bi_cat(self):
        """AI trả lời xong trước cả khi sua_tin kịp làm việc tiếp theo."""
        self.hoi("tin cũ", "ok")
        mo = self.dp._mo

        def mo_va_cho(*a, **k):
            mo(*a, **k)
            self.doi(lambda: "Xong" in [x["chu"] for x in self.dp.hoi_dap(self.da)][-1:] and trangthai.doc(self.da)["trang_thai"] != "dang_chay")
        self.dp._mo = mo_va_cho
        self.dp.sua_tin(self.da, "tin mới")
        self.dp.cho()
        self.assertEqual([x["chu"] for x in self.dp.hoi_dap(self.da)], ["tin mới", "Xong"])

    def test_sua_tin_hong_thi_giu_lich_su(self):
        self.hoi("tin cũ", "ok")
        truoc = self.dp.hoi_dap(self.da)

        def hong(*a, **k):
            raise LoiDieuPhoi("bận")
        self.dp._mo = hong
        with self.assertRaises(LoiDieuPhoi):
            self.dp.sua_tin(self.da, "tin mới")
        self.assertEqual(self.dp.hoi_dap(self.da), truoc)

    def test_tin_cho_gui_khi_xong_luot(self):
        self.gia("ngu_ngan")
        self.dp.tra_loi(self.da, {}, "đổi", duyet=False)
        self.dp.hoi(self.da, "một")
        self.dp.hoi(self.da, "hai")
        self.dp.hoi(self.da, "ba")
        self.dp.huy_tin(self.da, self.dp.tin_cho(self.da)[1]["id"])
        with self.assertRaises(LoiDieuPhoi):
            self.dp.sua_tin(self.da, "x")
        self.doi(lambda: len(self.dp.hoi_dap(self.da)) == 2)
        self.dp.cho()
        self.assertEqual(self.dp.hoi_dap(self.da)[0]["chu"], "một\nba")
        self.assertEqual(self.dp.tin_cho(self.da), [])

    def test_tam_dung_thi_tin_van_cho(self):
        self.gia("ngu")
        self.dp.tra_loi(self.da, {}, "đổi", duyet=False)
        self.doi(lambda: (self.da / "pid_con.txt").exists())
        self.dp.hoi(self.da, "chờ nhé")
        self.dp.tam_dung(self.da)
        self.dp.cho()
        self.assertEqual([x["chu"] for x in self.dp.tin_cho(self.da)], ["chờ nhé"])

    def test_tin_hong_van_con(self):
        self.hoi("có ai không", "het_han_muc")
        x, = self.dp.hoi_dap(self.da)
        self.assertIn("hạn mức", x["hong"])
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "cho_duyet")

    def test_duyet_kem_thu_tu_va_ai_khong_doi_duoc_nua(self):
        self.dp.xep_canh(self.da, ["SC03", "SC01"])
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "nhac": "da_chon"})
        self.gia("doi_canh")
        self.dp.tra_loi(self.da, {})
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["giai_doan"], "G3")
        self.assertIn("SC03 Bà cười, SC01 Cầu. Người dùng bỏ, không dựng: SC02", self.nhan()[-1]["nhan"])
        self.assertEqual(ids(self.phim()), ["SC03", "SC01"])

    def test_cau_tra_loi_doi_canh_thi_ai_duoc_sua(self):
        trangthai.ghi(self.da, {**self.t, "nhac": "da_chon", "ket_qua": {**self.t["ket_qua"], "cau_hoi": [{"id": "q1", "hoi": "Thiếu cảnh?", "lua_chon": ["Bỏ"], "de_xuat": 0}]}})
        self.gia("doi_canh")
        self.dp.tra_loi(self.da, {"q1": "Bỏ"})
        self.dp.cho()
        self.assertIn("câu trả lời thắng", self.nhan()[-1]["nhan"])
        self.assertEqual(ids(self.phim()), ["SC03", "SC02", "SC01"])

    def test_phu_de_phai_soat(self):
        trangthai.ghi(self.da, {**self.t, "giai_doan": "G3", "nhac": "da_chon"})
        self.dp._ghi_ho_so(self.da, {**self.dp.brief(self.da), "phu_de": "nghe"})
        self.assertIsNone(phude.doc(self.da))
        (self.da / phude.F).write_text("1\n00:00:01,000 --> 00:00:02,000\nChao ba\n", encoding="utf-8")
        with self.assertRaisesRegex(LoiDieuPhoi, "Soát phụ đề"):
            self.dp.tra_loi(self.da, {})
        phude.luu(self.da, [[1, 2, "Chào bà"], [3, 4, "  "]])
        self.assertEqual(phude.doc(self.da), {"dong": [(1, 2, "Chào bà")], "soat": True})
        with self.assertRaises(phude.LoiPhuDe):
            phude.luu(self.da, [[2, 1, "x"]])
        self.dp.tra_loi(self.da, {})
        self.dp.cho()
        self.assertIn("đã soát phụ đề", self.nhan()[-1]["nhan"])


del _Vong

if __name__ == "__main__":
    unittest.main()
