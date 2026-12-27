import csv
import tempfile
import unittest
from pathlib import Path

from mebo import phanloai as P

COT = "file sec w h made mb sheet tag verdict reason".split()


class Nen(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.f = self.da / "Project/Docs/scan/inventory.csv"
        self.f.parent.mkdir(parents=True)
        self.bang([r"E:\\the1\\C01.MP4", "chon", ""], [r"E:\\the2\\C01.MP4", "du phong", "mờ, giây 3 có biển số"], [r"E:\\the1\\C02.MP4", "loai", "rung"], [r"E:\\the1\\C03.MP4", "", ""],
                  [r"E:\\Nhạc\\bai.mp3", "chon", ""])

    def bang(self, *ds):
        with open(self.f, "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, COT)
            w.writeheader()
            w.writerows({"file": f, "sec": 4, "w": 1920, "h": 1080, "verdict": v, "reason": r} for f, v, r in ds)

    def dong(self):
        with open(self.f, encoding="utf-8-sig", newline="") as h:
            return [(d["verdict"], d["reason"]) for d in csv.DictReader(h)]

    def ma(self, i):
        return P.kho(self.da)[i]["id"]

    def tt(self):
        return [c["chon"] for c in P.kho(self.da)]


class Chon(Nen):
    def test_mac_dinh_theo_ai(self):
        k = P.kho(self.da)
        self.assertEqual([c["chon"] for c in k], [True, False, False, None, True])
        self.assertEqual([c["loai"] for c in k], ["video"] * 4 + ["tieng"])
        self.assertEqual(len({c["id"] for c in k}), 5)  # hai C01 ở hai thẻ là hai file khác nhau
        self.assertEqual(k[1]["noi"], "the2")
        self.assertFalse(any("E:" in str(c) for c in k))  # không đưa đường dẫn trên máy ra giao diện
        self.assertEqual(P.ap(self.da), "")

    def test_ghi_vao_bang_va_noi_voi_ai(self):
        P.chon(self.da, {self.ma(0): {"chon": False}, self.ma(1): {"chon": True}})
        self.assertEqual(self.tt()[:2], [False, True])
        self.assertEqual(self.dong()[0], ("chon", ""))  # chưa giao việc thì chưa động vào bảng
        nhan = P.ap(self.da)
        self.assertIn("the1/C01.MP4", nhan)
        self.assertIn("the2/C01.MP4", nhan)
        d = self.dong()
        self.assertEqual((d[0][0], d[1][0]), ("loai", "chon"))
        self.assertTrue(d[0][1].startswith("Người dùng bỏ"))
        self.assertIn("giây 3 có biển số", d[1][1])  # lời dặn của AI không được mất
        self.assertEqual([c["ai"] for c in P.kho(self.da)][:2], [True, False])
        sau = P.ap(self.da)
        self.assertNotIn("C01", sau)  # đã báo rồi thì không kể lại từng file
        self.assertIn("Người dùng", sau)
        self.assertEqual(self.dong(), d)

    def test_ai_phan_loai_lai_van_giu(self):
        P.chon(self.da, {self.ma(0): {"chon": False}, self.ma(3): {"chon": True}})
        P.ap(self.da)
        self.bang([r"E:\\the1\\C01.MP4", "chon", "đẹp"], [r"E:\\the2\\C01.MP4", "chon", ""], [r"E:\\the1\\C02.MP4", "loai", ""], [r"E:\\the1\\C03.MP4", "loai", "mờ"])
        self.assertEqual(self.tt(), [False, True, False, True])
        P.ap(self.da)
        self.assertEqual([v for v, _ in self.dong()], ["loai", "chon", "loai", "chon"])

    def test_tra_ve_nhu_ai_xep(self):
        goc = self.dong()
        P.chon(self.da, {self.ma(1): {"chon": True}})
        P.ap(self.da)
        P.chon(self.da, {self.ma(1): {"chon": False}})
        self.assertFalse(P.kho(self.da)[1]["tay"])  # lại là dự phòng, không phải clip bị cấm
        self.assertIn("C01", P.ap(self.da))  # đã báo là dùng thì phải báo là thôi
        self.assertEqual(self.dong(), goc)
        self.assertEqual(P.ap(self.da), "")

    def test_chon_khi_ai_chua_xep_van_la_quyet_dinh(self):
        P.chon(self.da, {self.ma(3): {"chon": False}})
        self.assertTrue(P.kho(self.da)[3]["tay"])

    def test_source_di_chuyen_van_dung(self):
        P.chon(self.da, {self.ma(0): {"chon": False}})
        truoc = [c["id"] for c in P.kho(self.da)]
        moi = str(self.da / "Video raw/A roll/C01.MP4")
        (self.da / "Project/Docs/nhat-ky-nhap.csv").write_text(f"tu,den\nE:\\the1\\C01.MP4,{moi}\n", encoding="utf-8")
        self.bang([moi, "chon", ""], [r"E:\\the2\\C01.MP4", "chon", ""])
        self.assertEqual([c["id"] for c in P.kho(self.da)], truoc[:2])
        self.assertEqual(self.tt(), [False, True])

    def test_dau_phay_ai_quen_boc(self):
        self.f.write_text("file,verdict,reason\nE:\\a.mp4,chon,đẹp, nhưng hơi tối\nE:\\b.mp4,chon,\n", encoding="utf-8")
        P.chon(self.da, {self.ma(1): {"chon": False}})
        P.ap(self.da)
        self.assertEqual(self.dong()[0], ("chon", "đẹp, nhưng hơi tối"))

    def test_id_la_va_gia_tri_la(self):
        for doi in ({"khong_co": {"chon": True}}, {self.ma(0): {"chon": "x"}}, {self.ma(0): {"kieu": "music"}}, {self.ma(4): {"kieu": "la"}}, {self.ma(0): 1}):
            with self.assertRaises(P.LoiPhanLoai):
                P.chon(self.da, doi)
        self.assertFalse((self.da / P.LUU).exists())


class AmThanh(Nen):
    def test_doan_loai(self):
        for f, k in (("Nhạc/bai.mp3", "music"), ("a/Epic Music 01.wav", "music"), ("a/Whoosh_02.wav", "sfx"), ("SFX/001.wav", "sfx"), ("a/tiếng mưa.wav", "amb"), ("a/RoomTone.wav", "amb"),
                     ("a/ZOOM0001.WAV", "other"), ("a/tieng_nen_cho.wav", "amb"), ("a/mùa hè.wav", "other"), ("a/nhắc lịch.wav", "other"), ("a/effective.wav", "other")):
            self.assertEqual(P.doan_kieu("E:/" + f), k, f)

    def test_nhan_ai_roi_toi_nguoi_dung(self):
        with open(self.f, "w", encoding="utf-8-sig", newline="") as h:
            csv.writer(h).writerows([["file", "tag", "verdict", "reason"], [r"E:\Nhạc\a.wav", "AMB_ChoSang", "chon", ""]])
        c = P.kho(self.da)[0]
        self.assertEqual((c["kieu"], c["ten"]), ("amb", "Cho Sang"))
        P.chon(self.da, {c["id"]: {"kieu": "sfx"}})
        self.assertEqual(P.kho(self.da)[0]["kieu"], "sfx")
        self.assertIn("Soundfx", P.ap(self.da))
        with open(self.f, encoding="utf-8-sig", newline="") as h:
            self.assertEqual(next(csv.DictReader(h))["tag"], "SFX_ChoSang")


class DungNham(Nen):
    def test_bao_clip_da_bo_van_nam_trong_ban_dung(self):
        with open(self.da / "Project/Docs/plan.csv", "w", encoding="utf-8", newline="") as h:
            csv.writer(h).writerows(["track file in out".split(), ["V1", "../../Converted/C02_001000_ab.mov", 0, 2], ["V1", "../../Converted/C01_001000_ab.mov", 0, 2], ["V1", "E:/the1/C03.MP4", 0, 2]])
        self.assertEqual(P.dung_nham(self.da, "plan.csv"), [])
        P.chon(self.da, {self.ma(0): {"chon": False}, self.ma(3): {"chon": False}})
        self.assertEqual(P.dung_nham(self.da, "plan.csv"), ["the1/C03.MP4"])  # C01 còn một bản được dùng nên không chắc
        P.chon(self.da, {self.ma(2): {"chon": True}})
        P.ap(self.da)
        P.chon(self.da, {self.ma(2): {"chon": False}})
        self.assertEqual(P.dung_nham(self.da, "plan.csv"), ["the1/C03.MP4"])


class DoiDuoc(unittest.TestCase):
    def test_toi_truoc_khi_dung(self):
        def d(gd, tt="cho_duyet", nhac=None, dich=None, co=False, truoc=None):
            return P.doi_duoc({"giai_doan": gd, "trang_thai": tt, "nhac": nhac, "truoc": truoc}, dich or gd, co)
        self.assertTrue(all((d("G0", "dang_chay"), d("G1"), d("G2"), d("G2", "dang_chay"), d("G3", nhac="nghe"), d("G2", "dang_chay", "goi_y", "G3"))))
        self.assertFalse(any((d("G3"), d("G4"), d("G2", "dang_chay", "da_chon", "G3"), d("G3", nhac="goi_y", co=True))))
        self.assertTrue(d("G2", "dang_chay", "da_chon", "G3", truoc="cho_duyet"))  # chỉ đang trả lời câu hỏi


if __name__ == "__main__":
    unittest.main()
