"""Sổ hạn mức: mỗi bước từng tốn bao nhiêu trên máy này."""
import tempfile
import time
import unittest
from pathlib import Path

from mebo import hanmuc

SAU = time.time() + 3600


def han(p, nap=SAU, khung="five_hour"):
    return {khung: {"utilization": p, "resetsAt": nap}}


class HanMuc(unittest.TestCase):
    def setUp(self):
        self.f = Path(self.enterContext(tempfile.TemporaryDirectory())) / "han-muc.json"
        self.s = hanmuc.SoHan(self.f)

    def test_ghi_roi_doan(self):
        self.assertIsNone(self.s.doan("k", 10))
        for a, b in ((.1, .2), (.2, .28), (.3, .42)):
            self.s.ghi("k", 10, han(a), han(b), 1.5)
        d = hanmuc.SoHan(self.f).doan("k", 12)
        self.assertEqual((d["thap"], d["cao"], d["khung"], d["do_san"]), (8, 12, "five_hour", False))
        self.assertEqual((d["usd_thap"], d["usd_cao"]), (1.5, 1.5))

    def test_it_lan_do_thi_khoang_rong_hon(self):
        self.s.ghi("k", 10, han(.1), han(.2), None)
        d = self.s.doan("k", 10)
        self.assertTrue(d["thap"] < 10 < d["cao"])
        self.assertIsNone(d["usd_cao"])

    def test_so_clip_lech_xa_thi_chua_co_so(self):
        self.s.ghi("k", 10, han(.1), han(.2), 1)
        self.assertIsNone(self.s.doan("k", 60))
        self.assertIsNone(self.s.doan("k", 3))
        self.assertIsNotNone(self.s.doan("k", 19))

    def test_nap_lai_giua_chung_thi_bo_phan_tram(self):
        self.s.ghi("k", 10, han(.9), han(.05, SAU + 18000), 1)
        d = self.s.doan("k", 10)
        self.assertIsNone(d["cao"])
        self.assertIsNotNone(d["usd_cao"])
        self.s.ghi("m", 10, han(.5), han(.4), None)  # tụt mà giờ nạp không đổi: số lạ, bỏ
        self.assertIsNone(self.s.doan("m", 10))

    def test_file_hong_thi_do_lai(self):
        self.f.write_text('{"k": [1, "x"]}', encoding="utf-8")
        s = hanmuc.SoHan(self.f)
        self.assertIsNone(s.doan("k", 10))
        s.ghi("k", 10, han(.1), han(.2), 1)
        self.assertIsNotNone(s.doan("k", 10))

    def test_so_do_san_chi_dung_cho_dung_goi_va_co_phim(self):
        k = hanmuc.khoa("claude", "pro", "chat_luong", ["G2", "G3", "soat", "sua"])
        d = self.s.doan(k, 11)
        self.assertTrue(d["do_san"] and 3 <= d["thap"] < d["cao"] <= 10, d)
        self.assertIsNone(self.s.doan(k, 80))
        self.assertIsNone(self.s.doan(hanmuc.khoa("claude", "max", "chat_luong", ["G2", "G3"]), 11))
        self.s.ghi(k, 11, han(.1), han(.3), 1)
        self.assertFalse(self.s.doan(k, 11)["do_san"])  # máy đã tự đo thì theo máy

    def test_con_lai_bo_khung_da_nap(self):
        cu, nay = time.time() - 60, time.time()
        self.assertEqual(hanmuc.con_hieu_luc({**han(.97, cu), **han(.3, khung="seven_day")}), han(.3, khung="seven_day"))
        self.assertAlmostEqual(hanmuc.luc_nap({"resets_at": "2027-01-03T07:26:59Z"}), 1798961219, delta=1)
        self.assertIsNone(hanmuc.luc_nap({"resets_at": "x"}))
        self.assertEqual(hanmuc.con_hieu_luc({"five_hour": {"utilization": .2}}), {"five_hour": {"utilization": .2}})
        self.assertGreater(nay, cu)


if __name__ == "__main__":
    unittest.main()
