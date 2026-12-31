import json
import os
import tempfile
import time
import unittest
from pathlib import Path

from mebo import trangthai as tt

TOT = {"cong": "G2", "trang_thai": "cho_duyet", "tom_tat": "Đủ cảnh", "xem": [],
       "cau_hoi": [{"id": "q1", "hoi": "Chọn?", "lua_chon": ["A", "B"], "de_xuat": 0, "ly_do": "vì"}]}


class TrangThai(unittest.TestCase):
    def setUp(self):
        self.goc = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.da = self.goc / "001_ChuyenDiHue_271226"
        (self.da / "Project/Docs/app").mkdir(parents=True)
        self.f = self.da / "Project/Docs/app/cho-duyet.json"

    def viet(self, **d):
        self.f.write_text(json.dumps({**TOT, **d}, ensure_ascii=False), encoding="utf-8")

    def loi(self, tu_luc=0):
        with self.assertRaises(tt.KetQuaLoi) as c:
            tt.doc_cho_duyet(self.da, tu_luc)
        return str(c.exception)

    def test_ghi_doc_lai(self):
        d = {**tt.doc(self.da), "giai_doan": "G3", "thong_bao": "Đang dựng"}
        tt.ghi(self.da, d)
        self.assertEqual(tt.doc(self.da), d)

    def test_doc_ket_qua_tot(self):
        self.viet()
        self.assertEqual(tt.doc_cho_duyet(self.da, 0)["tom_tat"], "Đủ cảnh")

    def test_cau_hoi_luu_tu_ban_truoc_van_ve_duoc_the(self):
        cu = {"id": "q1", "hoi": "Chọn?", "lua_chon": ["A", "B"], "de_xuat": 0, "ly_do": "vì"}
        tt.ghi(self.da, {**tt.doc(self.da), "trang_thai": "cho_duyet", "ket_qua": {"cong": "G3", "tom_tat": "", "cau_hoi": [cu]}})
        self.assertEqual(tt.doc(self.da)["ket_qua"]["cau_hoi"], [{**cu, "phu": ["", ""], "hinh": [None, None], "link": [None, None], "them": "vì"}])

    def test_the_da_doc_thi_giu_nguyen(self):
        self.viet(cau_hoi=[{"id": "q1", "hoi": "Chọn?", "lua_chon": ["A"], "hinh": [2.5], "phu": ["Nhanh"]}])
        kq = tt.doc_cho_duyet(self.da, 0)
        tt.ghi(self.da, {**tt.doc(self.da), "ket_qua": kq})
        self.assertEqual(tt.doc(self.da)["ket_qua"]["cau_hoi"][0]["hinh"], [{"giay": 2.5}])

    def test_id_cau_hoi_la_so_hoac_trung(self):
        self.viet(cau_hoi=[{"id": 1, "hoi": "Một?"}, {"id": 1, "hoi": "Hai?"}, {"id": "q", "hoi": "Ba?"}])
        ids = [h["id"] for h in tt.doc_cho_duyet(self.da, 0)["cau_hoi"]]
        self.assertTrue(all(isinstance(x, str) for x in ids), ids)
        self.assertEqual((ids[0], len(set(ids))), ("1", 3))

    def test_lua_chon_viet_sai_kieu(self):
        self.viet(cau_hoi=[{"id": "a", "hoi": "Chọn?", "lua_chon": "Có"}, {"id": "b", "hoi": "Chọn?", "lua_chon": ["", "B"]}])
        a, b = (h["lua_chon"] for h in tt.doc_cho_duyet(self.da, 0)["cau_hoi"])
        self.assertEqual((a, b), ([], ["Lựa chọn 1", "B"]))

    def test_file_cu_bi_tu_choi(self):
        self.viet()
        os.utime(self.f, (time.time() - 60,) * 2)
        self.loi(time.time() - 30)

    def test_thieu_file(self):
        self.loi()

    def test_sai_json(self):
        self.f.write_text("{hong", encoding="utf-8")
        self.loi()

    def test_khong_phai_object(self):
        self.f.write_text("[]", encoding="utf-8")
        self.loi()

    def test_trang_thai_la(self):
        self.viet(trang_thai="ok")
        self.loi()

    def test_cong_la(self):
        self.viet(cong="G9")
        self.loi()

    def test_cau_hoi_thieu_noi_dung(self):
        self.viet(cau_hoi=[{"id": "q1"}])
        self.loi()

    def test_de_xuat_ngoai_danh_sach_thi_bo(self):
        self.viet(cau_hoi=[{**TOT["cau_hoi"][0], "de_xuat": 7}])
        self.assertIsNone(tt.doc_cho_duyet(self.da, 0)["cau_hoi"][0]["de_xuat"])

    def the(self, **k):
        self.viet(cau_hoi=[{**TOT["cau_hoi"][0], **k}])
        return tt.doc_cho_duyet(self.da, 0)["cau_hoi"][0]

    def test_the_cau_hoi(self):
        (self.da / "Project/Docs/a.jpg").write_bytes(b"x")
        c = self.the(phu=["Yên"], hinh=["Project/Docs/a.jpg", 12.5], link=["https://a.vn/x", "javascript:1"], them="Dài hơn")
        self.assertEqual((c["phu"], c["hinh"], c["link"], c["them"]),
                         (["Yên", ""], [{"anh": "Project/Docs/a.jpg"}, {"giay": 12.5}], ["https://a.vn/x", None], "Dài hơn"))

    def test_the_cau_hoi_hong(self):
        (self.goc / "mat.jpg").write_bytes(b"x")
        (self.da / "a.exe").write_bytes(b"x")
        for x in ("../mat.jpg", str(self.goc / "mat.jpg"), "khong-co.jpg", "a.exe", True, -1, float("nan"), float("inf"), {}, None, "a\0.jpg"):
            self.assertEqual(self.the(hinh=[x])["hinh"], [None, None], x)
        c = self.the(phu="x", hinh=5, link={"a": 1})
        self.assertEqual((c["phu"], c["hinh"], c["link"]), (["", ""], [None, None], [None, None]))

    def test_cau_hoi_kieu_cu(self):
        c = self.the()
        self.assertEqual((c["hoi"], c["lua_chon"], c["de_xuat"], c["them"], c["phu"]), ("Chọn?", ["A", "B"], 0, "vì", ["", ""]))
        self.assertEqual(self.the(lua_chon=[], phu=["x"])["phu"], [])

    def test_file_xem_khong_ton_tai(self):
        self.viet(xem=["Export/Preview/a.mp4"])
        d = tt.doc_cho_duyet(self.da, 0)
        self.assertEqual((d["xem"], d["thieu_file"]), ([], ["Export/Preview/a.mp4"]))

    def test_xem_ngoai_du_an(self):
        (self.goc / "x.txt").touch()
        self.viet(xem=["../x.txt"])
        d = tt.doc_cho_duyet(self.da, 0)
        self.assertEqual((d["xem"], d["thieu_file"]), ([], ["../x.txt"]))

    def test_bao_xong_khong_can_ban_cuoi(self):  # xuất file là việc của người dùng, AI không phải làm ra bản cuối
        self.viet(cong="G4", trang_thai="xong")
        self.assertEqual(tt.doc_cho_duyet(self.da, 0)["trang_thai"], "xong")

    def test_du_an_cu_do_o_buoc_xuat(self):  # bản trước để AI xuất
        for cu, moi in (("cho_duyet", "xong"), ("tam_dung", "xong"), ("loi", "xong"), ("dang_chay", "xong"), ("xong", "xong")):
            tt.ghi(self.da, {**tt.doc(self.da), "giai_doan": "G5", "trang_thai": cu, "truoc": None})
            tt.khoi_phuc(self.goc)
            self.assertEqual(tt.doc(self.da)["trang_thai"], moi)
        tt.ghi(self.da, {**tt.doc(self.da), "giai_doan": "G4", "trang_thai": "cho_duyet"})
        tt.khoi_phuc(self.goc)
        self.assertEqual(tt.doc(self.da)["trang_thai"], "cho_duyet")

    def test_danh_sach(self):
        for t in ("_ThuVien", "Backup", "002_Cu_010126"):
            (self.goc / t).mkdir()
        self.assertEqual([x["ten"] for x in tt.danh_sach(self.goc)], ["002_Cu_010126", "001_ChuyenDiHue_271226"])

    def test_khoi_phuc(self):
        b = self.goc / "002_B_271226"
        b.mkdir()
        tt.ghi(self.da, {**tt.doc(self.da), "trang_thai": "dang_chay"})
        tt.ghi(b, {**tt.doc(b), "trang_thai": "cho_duyet"})
        tt.khoi_phuc(self.goc)
        self.assertEqual((tt.doc(self.da)["trang_thai"], tt.doc(b)["trang_thai"]), ("tam_dung", "cho_duyet"))

    def test_du_an_ngoai_app_khong_bi_ghi_gi(self):
        c = self.goc / "003_Ngoai_271226"
        c.mkdir()
        tt.khoi_phuc(self.goc)
        self.assertEqual(list(c.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
