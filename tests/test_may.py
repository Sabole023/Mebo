"""Dò máy và đề xuất thiết lập."""
import unittest
from unittest import mock

from mebo import may

O = [{"o": "C:/", "trong": 40, "tong": 500}, {"o": "D:/", "trong": 700, "tong": 1000}]
MANH = {"nhan": 20, "ram": 32, "card": "nvidia", "o": O, "yeu": False}
YEU = {"nhan": 4, "ram": 8, "card": None, "o": O[:1], "yeu": True}


class May(unittest.TestCase):
    def test_do_that(self):
        d = may.do({"python": "python", "skill": "khong-co"})
        self.assertGreater(d["nhan"], 0)
        self.assertGreater(d["ram"], 0)
        self.assertTrue(d["o"] and all(x["tong"] >= x["trong"] >= 0 for x in d["o"]))
        self.assertIsNone(d["card"])  # hỏi không được thì coi như không có, không báo lỗi

    def test_o_dia_doc_khong_duoc_thi_bo_qua(self):
        that = may.shutil.disk_usage
        with mock.patch.object(may, "_o_co_dinh", return_value=["Q:/", "C:/"]), mock.patch.object(may.shutil, "disk_usage", side_effect=lambda p: that(p) if p == "C:/" else (_ for _ in ()).throw(OSError("rút rồi"))):
            self.assertEqual([x["o"] for x in may.o_dia()], ["C:/"])

    def test_may_yeu(self):
        for nhan, ram, yeu in ((4, 32, True), (8, 8, True), (6, 12, False), (20, 32, False)):
            with mock.patch.object(may.os, "cpu_count", return_value=nhan), mock.patch.object(may, "ram_gb", return_value=ram):
                self.assertEqual((may.la_yeu(), may.luong(4), may.luong(1)), (yeu, 2 if yeu else 4, 1))

    def test_muc_ai_theo_goi(self):
        m = lambda ai, goi: may.de_xuat(MANH, ai, goi, "D:/x")["che_do"]
        self.assertEqual([m("antigravity", g) for g in ("mien_phi", "", "pro", "ultra")], ["nhe", "nhe", "tiet_kiem", "chat_luong"])
        self.assertEqual([m("claude", g) for g in ("pro", "", "api", "max", "ultra", "team", "la_lam")], ["tiet_kiem", "tiet_kiem", "tiet_kiem", "chat_luong", "chat_luong", "tiet_kiem", "tiet_kiem"])

    def test_theo_may(self):
        d = may.de_xuat(MANH, "claude", "pro", "D:/Mebo")
        self.assertEqual((d["ban_cuoi"], d["muc_xem"], d["whisper"], d["goc"]), ("nhanh", "tu_dong", "nvidia", "D:/Mebo"))
        d = may.de_xuat(YEU, "claude", "pro", "C:/Users/a/Videos/Mebo")
        self.assertEqual((d["ban_cuoi"], d["muc_xem"], d["whisper"], d["goc"]), ("nhanh", "nhe", "nhe", "C:/Users/a/Videos/Mebo"))
        self.assertEqual(may.de_xuat({**MANH, "card": "intel"}, "claude", "pro", "D:/x")["whisper"], "cpu")

    def test_doi_o_khi_o_dang_dung_chat(self):
        self.assertEqual(may.de_xuat(MANH, "claude", "pro", "C:/Users/a/Videos/Mebo")["goc"], "D:/Mebo")
        self.assertEqual(may.de_xuat(MANH, "claude", "pro", "//may-khac/phim")["goc"], "//may-khac/phim")  # ổ mạng không đo được thì để yên
        gan = {**MANH, "o": [O[0], {"o": "D:/", "trong": 41, "tong": 100}]}
        self.assertEqual(may.de_xuat(gan, "claude", "pro", "C:/x")["goc"], "D:/Mebo")


if __name__ == "__main__":
    unittest.main()
