import json
import shutil
import subprocess
import unittest
from pathlib import Path

F = Path(__file__).parent.parent / "ui/logic.js"


@unittest.skipUnless(shutil.which("node"), "không có node")
class Logic(unittest.TestCase):
    def js(self, ham, *ts):
        ma = f"process.stdout.write(JSON.stringify(require({json.dumps(str(F))}).{ham}(...{json.dumps(ts)})))"
        r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr[:600])
        return json.loads(r.stdout)

    HOI = [{"id": "a", "lua_chon": ["1", "2"], "de_xuat": 1}, {"id": "b", "lua_chon": ["1"], "de_xuat": None}, {"id": "c", "lua_chon": [], "de_xuat": None}]

    def test_de_xuat_chuan_bi(self):
        kq = {"the": {"cam_xuc": "Vui"}, "chuan_bi": {"nhac": {"chon": "de_xuat", "ly_do": "piano"}, "phu_de": {"chon": "nghe", "ly_do": "có lời"}, "may_quay": {"chon": "thuong", "ly_do": ""}, "ty_le": {"chon": "9:16", "ly_do": "TikTok"}, "khoang_lang": {"chon": "vua", "ly_do": ""}}}
        ra = self.js("deXuat", kq, "Baloo 2", {"phu_de": "khong", "may_quay": "khong_ro", "ty_le": "16:9", "ai_the": ["ty_le"], "khoang_lang": "vua"})
        self.assertEqual([(x["k"], x["gia"], x["tich"]) for x in ra], [("font", "Baloo 2", True), ("may_quay", "thuong", True), ("phu_de", "nghe", False), ("nhac", "de_xuat", True), ("ty_le", "9:16", True)])
        self.assertEqual((ra[0]["ly_do"], ra[2]["ly_do"]), ("Hợp phim Vui", "có lời"))
        self.assertEqual(self.js("deXuat", {"the": {}, "canh": []}, None, {}), [])  # kết quả đọc nhanh của bản cũ

    def test_dong_ket_qua_soat(self):
        ra = lambda *tt, chua="": self.js("tomSoat", {"chua": chua, "loi": [{"tt": x} for x in tt]})
        self.assertEqual(ra(), "Đã soát, không thấy lỗi")
        self.assertEqual(ra("da_sua", "da_sua", "nen_xem"), "Đã soát: sửa 2 chỗ, 1 chỗ nên xem")
        self.assertEqual(ra("nen_xem", "giu"), "Đã soát: 2 chỗ nên xem")  # AI không chịu sửa thì người dùng quyết
        self.assertEqual(ra("chua_sua", "nen_xem", chua="AI báo lỗi"), "Đã soát: 1 chỗ chưa sửa, 1 chỗ nên xem")
        self.assertEqual(ra(chua="bạn đã dừng"), "Chưa soát được: bạn đã dừng")
        self.assertEqual(self.js("tomSoat", None), "")

    def test_the_loai_hai(self):
        """Hài là phần cộng thêm: đổi kiểu video thì vẫn giữ, bấm lần nữa thì bỏ."""
        them, doi = (lambda v: self.js("doiHai", v)), (lambda v, g: self.js("doiKieu", v, g))
        self.assertEqual([them(v) for v in ("Vlog", "Vlog + Hài", "de_xuat", "", None, "Hài")], ["Vlog + Hài", "Vlog", "Hài", "Hài", "Hài", "de_xuat"])
        self.assertEqual([doi("Vlog + Hài", "MV"), doi("Vlog", "MV"), doi("Hài", "MV"), doi("Vlog + Hài", "de_xuat")], ["MV + Hài", "MV", "MV + Hài", "Hài"])
        self.assertEqual([self.js("coHai", v) for v in ("Vlog + Hài", "Hài", "phim hài hước", "Vlog", "de_xuat", None)], [True, True, True, False, False, False])
        self.assertEqual([self.js("gocKieu", v) for v in ("Vlog + Hài", "Hài", "Vlog", None)], ["Vlog", "de_xuat", "Vlog", ""])

    def test_file_kich_ban(self):
        self.assertEqual([self.js("laKichBan", t) for t in ("C:\\a\\Lời.DOCX", "b.pdf", "c.xls", "d.mp4", "pdf", "e.srt")], [True, True, True, False, False, False])
        self.assertEqual(self.js("xepFile", ["D:/b/Cảnh 10.pdf", "D:/a/Cảnh 2.pdf", "D:/c/an.txt", "D:/a/Cảnh 2.pdf"]), ["D:/c/an.txt", "D:/a/Cảnh 2.pdf", "D:/b/Cảnh 10.pdf"])
        self.assertEqual([self.js("laKichBan", "a.PNG"), self.js("laKichBan", "a.PNG", True)], [False, True])

    def test_con_cau_nao_chua_tra_loi(self):
        self.assertEqual(self.js("conHoi", self.HOI, {}), ["a", "b", "c"])
        self.assertEqual(self.js("conHoi", self.HOI, {"a": "2", "b": "  "}), ["b", "c"])
        self.assertEqual(self.js("conHoi", self.HOI, {"a": "2", "b": "1", "c": None}), [])  # null là người dùng bấm bỏ qua

    def test_de_ai_chon_het(self):
        ra = self.js("chonHet", self.HOI, {})
        self.assertEqual((ra, self.js("conHoi", self.HOI, ra)), ({"a": "2"}, ["b", "c"]))
        self.assertEqual(self.js("chonHet", self.HOI, {"a": "1"}), {"a": "1"})

    KHO = [{"id": str(i), "ten": t, "file": t, "ngay": n, "giay": g, "nhom": k, "chon": c, "kieu": q} for i, (t, n, g, k, c, q) in enumerate([
        ("C10", "2026-01-02", 5, "loai", False, "other"), ("C2", "", 9, "chon", True, "sfx"), ("Ánh nắng", "2026-01-01", 1, "du_phong", None, "music"), ("bến", "2026-01-03", 7, "chua", True, "amb")])]

    def test_xep_kho(self):
        def x(*a):
            return [c["ten"] for c in self.js("xepKho", self.KHO, *a)]
        self.assertEqual(x("ten", False), ["Ánh nắng", "bến", "C2", "C10"])
        self.assertEqual(x("ten", True), ["C10", "C2", "bến", "Ánh nắng"])
        self.assertEqual(x("ngay", False), ["Ánh nắng", "C10", "bến", "C2"])
        self.assertEqual(x("ngay", True)[-1], "C2")  # không rõ ngày thì luôn nằm cuối
        self.assertEqual(x("giay", True)[0], "C2")
        self.assertEqual(x("nhom", False), ["C2", "Ánh nắng", "bến", "C10"])
        self.assertEqual(x("kieu", False), ["Ánh nắng", "C2", "bến", "C10"])

    def test_xep_theo_kich_ban(self):
        ds = [{"id": str(i), "ten": "x", "file": m + ".mp4", "ma": g, "ma_day": m} for i, (m, g) in enumerate((("", ""), ("A5.10", "A5"), ("A5", "A5"), ("A5.2", "A5"), ("B1", "B1")))]

        def x(nguoc):
            return [c["ma_day"] for c in self.js("xepKho", ds, "canh", nguoc, ["B1", "A5"])]
        self.assertEqual(x(False), ["B1", "A5", "A5.2", "A5.10", ""])
        self.assertEqual(x(True), ["A5", "A5.2", "A5.10", "B1", ""])

    def test_timecode(self):
        self.assertEqual([self.js("tcMs", s) for s in (0, 83.5, 3725.0406, 59.9996)], ["00:00:00.000", "00:01:23.500", "01:02:05.041", "00:01:00.000"])
        self.assertEqual([self.js("docTc", c) for c in ("83.5", "1:23,5", "00:01:23.500", "90", "1:75", "1:75:00", "abc", "")], [83.5, 83.5, 83.5, 90, None, None, None, None])

    def test_thuoc_va_doan(self):
        self.assertEqual([self.js("buocThuoc", d, 1000) for d in (5, 60, 600, 7200)], [.5, 10, 60, 900])
        v1 = [{"dau": 0, "dai": 2}, {"dau": 2, "dai": 3}]
        self.assertEqual([self.js("doanTai", v1, t) for t in (0, 1.995, 4, 5)], [0, 1, 1, -1])

    def test_loc_kho(self):
        def loc(k, giu=()):
            return [c["ten"] for c in self.js("locKho", self.KHO, k, list(giu))]
        self.assertEqual((loc("chon"), loc("khong"), loc("chua")), (["C2", "bến"], ["C10"], ["Ánh nắng"]))
        self.assertEqual(len(loc("tat")), 4)
        self.assertEqual(loc("khong", ["1"]), ["C10", "C2"])  # vừa bấm đổi thì ở yên tại chỗ

    def test_nut_chinh(self):
        for ts, do, xam in (({"soHoi": 2, "soGhi": 3}, "hoi", "can_sua"), ({}, "duyet", "can_sua"), ({"soGhi": 2}, "gui_ghi", "duyet_khong_sua"),
                            ({"trang_thai": "xong"}, "mo_ban_cuoi", "can_sua"), ({"trang_thai": "xong", "soGhi": 1}, "gui_ghi", "mo_ban_cuoi")):
            self.assertEqual(self.js("nutChinh", {"trang_thai": "cho_duyet", "soHoi": 0, "soGhi": 0, **ts}), {"do": do, "xam": xam}, ts)

    def test_chu_phut(self):
        for doan, chu in (((600, 1500), "10 đến 25 phút"), ((660, 780), "khoảng 12 phút"), ((5, 30), "chưa tới 1 phút"), ((20, 100), "khoảng 1 phút"),
                          ((2000, 2300), "khoảng 35 phút"), ((7000, 14000), "2 đến 4 giờ"), ((5400, 6000), "khoảng 1,5 giờ")):
            self.assertEqual(self.js("chuPhut", doan), chu, doan)

    def test_con_han(self):
        self.assertEqual(self.js("conHan", {"seven_day": {"utilization": 0.53}}), {"con": 47, "khung": "tuần này"})
        self.assertEqual(self.js("conHan", {"five_hour": {"utilization": 0.2}, "seven_day": {"utilization": 0.9}})["con"], 80)
        self.assertIsNone(self.js("conHan", {}))
        self.assertIsNone(self.js("conHan", None))

    def test_nen_hoi_truoc_khi_het_han(self):
        it, D = {"seven_day": {"utilization": 0.9}, "five_hour": {"utilization": 0.1}}, {"giai_doan": "G2", "muc_duyet": 6}
        hoi = lambda ham, ts=None, d=None, han=it, may="antigravity": self.js("nenHoiHan", han, may, ham, ts or {}, {**D, **(d or {})})
        self.assertEqual(hoi("tra_loi", {"duyet": True}), 10)  # duyệt G2 là sang dựng
        self.assertIsNone(hoi("tra_loi", {"duyet": False}))
        self.assertIsNone(hoi("tra_loi", {"duyet": True}, {"giai_doan": "G1"}))
        self.assertEqual(hoi("tra_loi", {"duyet": True}, {"giai_doan": "G1", "muc_duyet": 3}), 10)  # 3 chốt: G2 rồi G3 liền
        self.assertIsNone(hoi("tra_loi", {"duyet": True}, {"giai_doan": "G4"}))
        self.assertEqual(hoi("chay", {}, {"giai_doan": "G4"}), 10)
        self.assertEqual(hoi("gui_ghi_chu", {}, {"giai_doan": "G5"}), 10)
        self.assertIsNone(hoi("hoi", {}, {"giai_doan": "G3"}))
        self.assertIsNone(hoi("chay", {}, {"giai_doan": "G3"}, may="claude"))
        self.assertIsNone(hoi("chay", {}, {"giai_doan": "G3"}, han={"seven_day": {"utilization": 0.5}}))
        self.assertIsNone(hoi("chay", {}, {"giai_doan": "G3"}, han={}))

    def test_hoi_theo_so_do_that(self):
        import time
        nap = time.time() + 3600
        han = lambda p, n=nap: {"five_hour": {"utilization": p, "resetsAt": n}, "seven_day": {"utilization": .5}}
        so = {"thap": 8, "cao": 15, "khung": "five_hour", "usd_thap": 1.2, "usd_cao": 2, "do_san": False}
        D = {"giai_doan": "G2", "muc_duyet": 3, "uoc": {"goi": "pro", "so": so}}
        hoi = lambda p, ham="tra_loi", ts=None, d=D, **k: self.js("nenHoiHan", han(p, **k), "claude", ham, {"duyet": True} if ts is None else ts, d)
        self.assertEqual((hoi(.9), hoi(.5)), (10, None))
        self.assertIsNone(hoi(.99, ts={"duyet": False}))  # sửa theo lời nhắn thì không biết tốn bao nhiêu
        self.assertIsNone(hoi(.99, ham="gui_ghi_chu"))
        self.assertIsNone(hoi(.99, n=time.time() - 5))  # hạn mức đã nạp lại, số cũ không được dùng để dọa
        self.assertIsNone(hoi(.99, d={**D, "uoc": {"goi": "pro", "so": None}}))
        chu = lambda goi="pro", s=so, p=.78: self.js("chuUoc", {"goi": goi, "so": s}, han(p))
        self.assertEqual(chu()["chu"], "Bước sau tốn khoảng 8 đến 15% hạn mức 5 giờ, bạn còn 22%")
        self.assertEqual(chu("api")["chu"], "Bước sau tốn khoảng 1,2 đến 2 USD")
        self.assertEqual([chu(s=x)["chu"] for x in (None, {**so, "cao": None})], ["Chưa có số đo cho bước sau"] * 2)
        self.assertIsNone(self.js("chuUoc", None, han(.1)))
        self.assertIsNone(self.js("conHan", {"five_hour": {"utilization": .9, "resetsAt": time.time() - 5}}))

    def test_ten_track(self):
        c = lambda dai, file="x.mov": {"dai": dai, "file": file}
        ten = lambda lop: {x["ma"]: x["ten"] for x in self.js("tenTrack", lop)}
        self.assertEqual(ten({"V1": [c(5)], "V2": [c(1, "T01_a.mov")], "V3": [c(1), c(1, "T02.mov")], "A1": [c(60)], "A2": [c(30)], "A3": [c(1), c(2)]}),
                         {"V3": "Hình chồng", "V2": "Chữ", "V1": "Hình", "A1": "Tiếng thật", "A2": "Nhạc", "A3": "Hiệu ứng"})
        self.assertEqual(ten({"V1": [c(5)], "A1": [c(5)]}), {"V1": "Hình", "A1": "Tiếng thật"})
        self.assertEqual([x["ma"] for x in self.js("tenTrack", {"V1": [c(5)], "V10": [c(1)], "V2": [c(1)], "A2": [c(9)], "A1": [c(5)]})], ["V10", "V2", "V1", "A1", "A2"])


if __name__ == "__main__":
    unittest.main()
