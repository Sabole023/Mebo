import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

from mebo import source as s

SKILL = Path(__file__).resolve().parent.parent / "quy-trinh/skills/dung-video"


class Source(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.src = self.t / "thẻ nhớ (1)"
        (self.src / "con").mkdir(parents=True)
        self.f = [self.src / "Cảnh 1.mp4", self.src / "C0002.MP4", self.src / "con/C0003.MP4"]
        for i, f in enumerate(self.f):
            f.write_bytes(bytes([i]) * 1000)
        T = s.nap(SKILL)
        self.da = T.tao_cay(self.t, "001_Thu_271226")
        self.bang(self.f)

    def bang(self, files):
        with open(self.da / "Project/Docs/bang.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.writer(h)
            w.writerow(["file", "loai", "the"])
            w.writerows([[f, "A roll", ""] for f in files])

    def bam(self):
        return {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in self.f if f.exists()}

    def test_dem_folder_long_nhau_khong_dem_trung(self):
        d = s.dem([str(self.src), str(self.f[0])], self.t)
        self.assertEqual((d["so_file"], d["dung_luong"]), (3, 3000))

    def test_dem_rieng_anh_chup(self):
        d = self.t / "chi-anh"
        d.mkdir()
        for ten in ("a.JPG", "b.heic"):
            (d / ten).write_bytes(b"x")
        self.assertEqual([s.dem([str(x)], self.t)["anh"] for x in (self.src, d)], [0, 2])

    def test_cung_o_khong_can_them_cho(self):
        d = s.dem([str(self.src)], self.t)
        self.assertTrue(d["cung_o"] and d["du_cho"])

    def test_dem_duong_dan_khong_ton_tai(self):
        self.assertEqual(s.dem([str(self.t / "mat")], self.t)["khong_thay"], [str(self.t / "mat")])

    def test_khac_bao_file_mat_va_file_doi(self):
        a = s.dau_van_tay(self.f)
        self.f[0].write_bytes(b"doi")
        self.f[1].unlink()
        self.assertEqual(s.khac(a, s.dau_van_tay(self.f)), sorted(map(str, self.f[:2])))

    def test_xem_bang_bao_ngoai_va_bo_sot(self):
        la = self.t / "la.mp4"
        la.touch()
        self.bang([self.f[0], la])
        b = s.xem_bang(self.da, [str(self.src)])
        self.assertEqual(b["ngoai"], [str(la)])
        self.assertEqual(sorted(b["bo_sot"]), sorted(map(str, self.f[1:])))

    def test_khong_di_chuyen_file_ngoai_source_da_khai(self):
        la = self.t / "la.mp4"
        la.touch()
        self.bang([self.f[0], la])
        with self.assertRaises(s.LoiSource):
            s.di_chuyen(self.da, SKILL, [str(self.src)])
        self.assertTrue(la.exists() and self.f[0].exists())

    def test_di_chuyen_roi_dua_ve(self):
        truoc = self.bam()
        inv = self.da / "Project/Docs/scan/inventory.csv"
        inv.parent.mkdir()
        inv.write_text("file,tag\n" + "".join(f"{f},x\n" for f in self.f), encoding="utf-8-sig")
        self.assertEqual(s.di_chuyen(self.da, SKILL, [str(self.src)]), 3)
        self.assertEqual(self.bam(), {})
        self.assertTrue(s.da_di_chuyen(self.da))
        self.assertEqual(s.dua_ve(self.da, SKILL), 3)
        self.assertEqual(self.bam(), truoc)
        self.assertIn(str(self.f[0]), inv.read_text(encoding="utf-8-sig"))
        self.assertFalse(s.da_di_chuyen(self.da))

    def test_dua_ve_khong_ghi_de(self):
        s.di_chuyen(self.da, SKILL, [str(self.src)])
        self.f[2].write_bytes(b"file khac")
        with self.assertRaises(s.LoiSource):
            s.dua_ve(self.da, SKILL)
        self.assertFalse(self.f[0].exists())
        self.assertEqual(self.f[2].read_bytes(), b"file khac")

    def test_mat_o_giua_chung(self):
        T = s.nap(SKILL)
        that = T._chuyen

        def hong(tu, den):
            if tu == self.f[1]:
                raise OSError("rút thẻ")
            that(tu, den)
        T._chuyen = hong
        self.addCleanup(setattr, T, "_chuyen", that)
        truoc = self.bam()
        with self.assertRaises(OSError):
            s.di_chuyen(self.da, SKILL, [str(self.src)])
        self.assertFalse(self.f[0].exists())
        self.assertTrue(self.f[1].exists() and self.f[2].exists())
        self.assertFalse(s.da_di_chuyen(self.da))
        T._chuyen = that
        self.assertEqual(s.dua_ve(self.da, SKILL), 1)
        self.assertEqual(self.bam(), truoc)

    def test_di_chuyen_tiep_sau_khi_dut(self):
        T = s.nap(SKILL)
        that = T._chuyen
        T._chuyen = lambda tu, den: (_ for _ in ()).throw(OSError("rút")) if tu == self.f[1] else that(tu, den)
        self.addCleanup(setattr, T, "_chuyen", that)
        with self.assertRaises(OSError):
            s.di_chuyen(self.da, SKILL, [str(self.src)])
        T._chuyen = that
        self.assertEqual(s.di_chuyen(self.da, SKILL, [str(self.src)]), 2)
        self.assertTrue(s.da_di_chuyen(self.da))


if __name__ == "__main__":
    unittest.main()
