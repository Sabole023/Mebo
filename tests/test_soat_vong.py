"""Vòng dựng, soát, sửa của chế độ Chất lượng cao nhất, chạy với AI giả."""
import json
import threading
import time
from pathlib import Path
from unittest import mock

from mebo import bandung, dieuphoi, soat, token_dem, trangthai
from mebo.dieuphoi import DieuPhoi
from tests import test_dieuphoi

LOI = json.dumps({"loi": [{"giay": 12, "thay": "Mặt bị cắt", "muc": "phai_sua"}, {"giay": 30, "thay": "Cú hơi dài", "muc": "nen_xem"}]})


class Soat(test_dieuphoi.Vong):
    # chỉ dùng lại phần chuẩn bị, không chạy lại các bài của Vong
    for _x in [x for x in dir(test_dieuphoi.Vong) if x.startswith("test_")]:
        locals()[_x] = None
    del _x

    def setUp(self):
        super().setUp()
        self.chat_luong()
        self.gia("ok", GIA_PHIM="1", GIA_SOAT=LOI)
        self.thu = self.da / soat.THU / "xem"

        def chuan_bi(da, b, cong, huy):
            self.thu.mkdir(parents=True, exist_ok=True)
            return {"thu": self.thu, "nhan": "SOÁT PHIM thử", "video": soat.ban_moi(da), "dai": 60, "giu": []}
        self.cb = self.enterContext(mock.patch.object(soat, "chuan_bi", side_effect=chuan_bi))

    def o(self, g, muc=6, **k):
        """Đặt dự án vào đầu giai đoạn g rồi chạy."""
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": g, "nhac": "da_chon", "muc_duyet": muc, "trang_thai": "moi", **k})
        return self.chay()

    def video(self):
        return sorted(p.name for p in (self.da / "Export/Preview").glob("*.mp4"))

    def test_dung_soat_roi_sua_dung_mot_vong(self):
        t = self.o("G3")
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["thong_bao"]), ("cho_duyet", "G3", ""))
        self.assertEqual([(x["thay"], x["tt"]) for x in t["soat"]["loi"]], [("Mặt bị cắt", "da_sua"), ("Cú hơi dài", "nen_xem")])
        self.assertEqual((t["soat"]["buoc"], t["soat"]["chua"], self.video()), ("xong", "", ["Edit_001.mp4", "Edit_002.mp4"]))
        n = self.nhan()
        self.assertEqual(len(n), 2)
        self.assertTrue(n[1]["resume"] and "Mặt bị cắt" in n[1]["nhan"] and "Cú hơi dài" not in n[1]["nhan"])
        s = [json.loads(x) for x in (self.thu / "nhan.jsonl").read_text("utf-8").splitlines()]
        self.assertEqual([(x["resume"], x["model"]) for x in s], [(False, "soat")])  # phiên mới, không nối phiên của AI dựng
        self.assertIn("soat", token_dem.bang(self.da)["theo_giai_doan"])

    def test_khong_co_loi_nang_thi_khong_lam_ban_hai(self):
        self.gia("ok", GIA_SOAT='{"loi": [{"giay": 3, "thay": "Hơi tối", "muc": "nen_xem"}]}')
        t = self.o("G3")
        self.assertEqual((t["trang_thai"], [x["tt"] for x in t["soat"]["loi"]], self.video(), len(self.nhan())), ("cho_duyet", ["nen_xem"], ["Edit_001.mp4"], 1))

    def test_soat_hong_thi_van_co_ban_dau(self):
        self.gia("ok", GIA_SOAT="Phim hay!")
        t = self.o("G3")
        self.assertEqual((t["trang_thai"], t["soat"]["loi"], self.video()), ("cho_duyet", [], ["Edit_001.mp4"]))
        self.assertIn("không đúng mẫu", t["soat"]["chua"])
        self.cb.side_effect = RuntimeError("đĩa đầy")
        t = self.o("G3")
        self.assertEqual(t["trang_thai"], "cho_duyet")
        self.assertTrue(t["soat"]["chua"])

    def test_sua_hong_thi_tra_ban_dau(self):
        self.gia("ok", GIA_SUA="hong")
        t = self.o("G3")
        self.assertEqual((t["trang_thai"], t["ket_qua"]["tom_tat"], self.video()), ("cho_duyet", "Xong G3", ["Edit_001.mp4"]))
        self.assertEqual([x["tt"] for x in t["soat"]["loi"]], ["chua_sua", "nen_xem"])
        self.assertTrue(t["soat"]["chua"] and not (self.da / "Project/Docs/plan_Edit_002.csv").exists())
        self.gia("ok", GIA_SUA="")
        self.dp.tra_loi(self.da, {}, "sửa màu chữ", duyet=False)  # AI của phiên cũ tưởng đã sửa, nên phải mở phiên mới
        self.dp.cho()
        self.assertFalse(self.nhan()[-1]["resume"])

    def test_ai_dung_duoc_tu_choi(self):
        self.gia("ok", GIA_SUA="tu_choi")
        t = self.o("G3")
        self.assertEqual((t["trang_thai"], t["soat"]["loi"][0]["tt"], t["soat"]["loi"][0]["ly_do"], self.video()), ("cho_duyet", "giu", "cố ý", ["Edit_001.mp4"]))

    def test_khong_dung_vao_cho_nguoi_dung_da_chinh(self):
        with mock.patch.object(bandung, "mat", side_effect=lambda da, p: ["Cảnh 3"] if "002" in p else []):
            t = self.o("G3")
        self.assertEqual((t["trang_thai"], self.video(), t["soat"]["loi"][0]["tt"]), ("cho_duyet", ["Edit_001.mp4"], "chua_sua"))
        self.assertIn("tự chỉnh", t["soat"]["chua"])

    def test_nho_sua_ghi_chu_thi_khong_soat(self):
        self.o("G3")
        self.cb.reset_mock()
        self.dp.tra_loi(self.da, {}, "chữ to hơn", duyet=False)
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((self.cb.called, t["trang_thai"], t["soat"]), (False, "cho_duyet", None))

    def test_tiet_kiem_thi_khong_soat(self):
        self.dp.cd["che_do"] = "tiet_kiem"
        t = self.o("G3")
        self.assertEqual((self.cb.called, t["soat"], self.video()), (False, None, ["Edit_001.mp4"]))
        self.assertIn("dừng ở cổng G5", self.dp._giao({"giai_doan": "G4", "muc_duyet": 3, "nhac": "da_chon"}))

    def test_ba_chot_tu_chay_tiep_sau_khi_lam_mau(self):
        self.gia("khong_hoi")
        t = self.o("G4", 3)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G5"))
        n = [x["nhan"] for x in self.nhan()]
        self.assertTrue(len(n) == 3 and "cổng G4" in n[0] and "không thấy cổng này" in n[0] and "Một AI khác" in n[1] and "cổng G5" in n[2])
        self.assertEqual([x["tt"] for x in t["soat"]["loi"]], ["da_sua", "nen_xem"])  # vẫn xem được ở cổng xuất

    def test_ba_chot_ma_ai_buoc_phai_hoi_thi_dung(self):
        t = self.o("G4", 3)  # AI giả luôn có câu hỏi
        self.assertEqual((t["trang_thai"], t["giai_doan"], len(t["ket_qua"]["cau_hoi"])), ("cho_duyet", "G4", 1))

    def test_sau_chot_dung_lai_sau_mau(self):
        t = self.o("G4")
        self.assertEqual((t["trang_thai"], t["giai_doan"], len(self.nhan())), ("cho_duyet", "G4", 2))

    def _cho_den(self, dk):
        het = time.time() + 15
        while not dk() and time.time() < het:
            time.sleep(.05)
        self.assertTrue(dk())

    def _soat_lau(self):
        """Người soát ngồi mãi cho tới khi bị dừng."""
        def lau(da, b, cong, huy):
            self.dang.set()
            while not huy():
                time.sleep(.02)
            raise soat.LoiSoat("bạn đã dừng")
        self.dang, self.cu = threading.Event(), self.cb.side_effect
        self.cb.side_effect = lau

    def test_bam_dung_luc_soat_thi_nhan_ban_dau(self):
        self._soat_lau()
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G3", "nhac": "da_chon", "trang_thai": "moi"})
        self.dp.chay(self.da)
        self.assertTrue(self.dang.wait(15))
        self.dp.tam_dung(self.da)
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["soat"]["chua"], self.dp.dang_chay), ("cho_duyet", "bạn đã dừng", None))

    def test_ba_chot_bam_dung_thi_khong_tu_xuat(self):
        self.gia("khong_hoi")
        self._soat_lau()
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G4", "nhac": "da_chon", "muc_duyet": 3, "trang_thai": "moi"})
        self.dp.chay(self.da)
        self.assertTrue(self.dang.wait(15))
        self.dp.tam_dung(self.da)
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("tam_dung", "G5"))
        self.cb.side_effect = self.cu
        self.assertEqual(self.chay()["trang_thai"], "cho_duyet")

    def test_tat_app_luc_soat_roi_mo_lai(self):
        self._soat_lau()
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G3", "nhac": "da_chon", "trang_thai": "moi"})
        self.dp.chay(self.da)
        self.assertTrue(self.dang.wait(15))
        self.dp.tat()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["soat"]["buoc"]), ("tam_dung", "soat"))
        self.chat_luong()
        self.cb.side_effect = self.cu
        t = self.chay()
        self.assertEqual((t["trang_thai"], t["soat"]["buoc"], len(self.nhan())), ("cho_duyet", "xong", 2))  # không dựng lại từ đầu

    def test_tat_dot_ngot_luc_soat(self):
        t = self.o("G3")
        trangthai.ghi(self.da, {**t, "trang_thai": "dang_chay", "viec": None, "soat": {"buoc": "soat", "tu": time.time(), "cac": ["G3", "soat", "sua"], "loi": [], "chua": ""}})
        trangthai.khoi_phuc(self.goc)
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "tam_dung")
        self.assertEqual(self.chay()["soat"]["buoc"], "xong")

    def test_tat_app_luc_dang_sua(self):
        self.gia("ok", GIA_SUA="ngu")
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G3", "nhac": "da_chon", "trang_thai": "moi"})
        self.dp.chay(self.da)
        self._cho_den(lambda: "Edit_002.mp4" in self.video())
        self.dp.tat()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["soat"]["buoc"], t["viec"]["da_gui"]), ("tam_dung", "sua", True))
        self.gia("ok", GIA_SUA="")
        self.chat_luong()
        t = self.chay()
        self.assertEqual((t["trang_thai"], t["soat"]["loi"][0]["tt"]), ("cho_duyet", "da_sua"))
        self.assertIn("bị ngắt", self.nhan()[-1]["nhan"])

    def test_source_bi_doi_luc_sua_thi_bao_ngay(self):
        that = self.dp._ket_thuc
        with mock.patch.object(self.dp, "_ket_thuc", side_effect=lambda da, t, *a: {**t, "trang_thai": "loi", "thong_bao": dieuphoi.DUNG_SOURCE + "a.mp4"} if t["viec"].get("sua_soat") else that(da, t, *a)):
            t = self.o("G3")
        self.assertEqual((t["trang_thai"], t["thong_bao"][:5]), ("loi", "DỪNG:"))

    def test_bao_doi_model_khong_bi_mat_qua_cac_luot(self):
        with mock.patch.object(DieuPhoi, "_bao_doi_model", side_effect=["Claude đã tự đổi", "", ""]):
            self.assertEqual(self.o("G3")["thong_bao"], "Claude đã tự đổi")

    def test_vong_tien_do_di_lien(self):
        thay = []
        goc = self.dp._dem_tien_do

        def ghi(*a, **k):
            td = goc(*a, **k)
            thay.append((td.buoc, td.o.tu, sorted(td._qua)))
            return td
        with mock.patch.object(self.dp, "_dem_tien_do", side_effect=ghi):
            self.o("G3")
        self.assertEqual([x[2] for x in thay], [[], ["G3"], ["G3", "soat"]])
        self.assertEqual(len({(tuple(x[0]), x[1]) for x in thay}), 1)


