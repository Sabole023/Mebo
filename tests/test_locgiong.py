import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mebo import ghichu, locgiong

VEDIT = Path(__file__).resolve().parent.parent / "quy-trinh/skills/dung-video/scripts/vedit.py"


class LocGiong(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.da = Path(t.name)
        self.docs = self.da / "Project/Docs"
        (self.docs / "scan").mkdir(parents=True)
        (self.docs / "app").mkdir()

    def ghi(self, f, hang):
        with open(self.docs / f, "w", encoding="utf-8", newline="") as h:
            csv.writer(h).writerows(hang)

    def test_chon_muc(self):
        self.assertEqual((locgiong.doc(self.da), locgiong.loi_nhan(self.da)), ("tu_dong", ""))
        locgiong.dat(self.da, "giong", "a.mp4")
        locgiong.dat(self.da, "giong-manh", "a.mp4")  # đổi ý thì chỉ còn lần sau
        self.assertEqual([g["loi"] for g in ghichu.chua_gui(self.da)], [locgiong.MUC["giong-manh"]])
        self.assertIn("clean=giong-manh", locgiong.loi_nhan(self.da))
        locgiong.dat(self.da, "tu_dong", "a.mp4")
        self.assertEqual((ghichu.chua_gui(self.da), locgiong.loi_nhan(self.da)), ([], ""))
        with self.assertRaises(locgiong.LoiLoc):
            locgiong.dat(self.da, "la")

    def test_tim_doan(self):
        self.ghi("scan/inventory.csv", [["file", "tag"], [str(self.da / "A1.mp4"), ""], [str(self.da / "bai.mp3"), "music_x"]])
        self.ghi("plan.csv", [["track", "file", "in", "out", "start"], ["V1+A1", str(self.da / "A1.mp4"), 3, 23, ""], ["A2", str(self.da / "bai.mp3"), 0, 60, 0], ["A1", "x/A1_012500_0a1b2c.wav", 1, 5, 20]])
        f = str(self.da / "A1.mp4")
        self.assertEqual(locgiong.tim(self.da, "plan.csv", 0), (f, 3, 11))
        self.assertEqual(locgiong.tim(self.da, "plan.csv", 10), (f, 12, 20))
        self.assertEqual(locgiong.tim(self.da, "plan.csv", 19), (f, 15, 23))
        self.assertEqual(locgiong.tim(self.da, "plan.csv", 21), (f, 12.5, 16.5))  # đoạn prep đã cắt: giây gốc nằm trong tên
        with self.assertRaises(locgiong.LoiLoc):
            locgiong.tim(self.da, "plan.csv", 40)

    @unittest.skipUnless(shutil.which("ffmpeg"), "không có FFmpeg")
    def test_nghe_that(self):
        f = self.da / "A1.wav"  # "giọng" là tiếng bíp ngắt quãng, nền là tiếng rì
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "aevalsrc='0.25*sin(2*PI*700*t)*lt(mod(t,1),0.5)':s=48000:d=9", "-f", "lavfi", "-i", "anoisesrc=a=0.05:c=pink:d=9:r=48000:s=1",
                        "-filter_complex", "amix=2:normalize=0", str(f)], check=True)
        self.ghi("scan/inventory.csv", [["file", "tag"], [str(f), ""]])
        self.ghi("plan.csv", [["track", "file", "in", "out", "start"], ["A1", str(f), 1, 7, 0]])
        ra = locgiong.nghe(self.da, "plan.csv", 0, sys.executable, VEDIT)

        def do(m):
            import array, math
            b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.da / ra[m]), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
            a = array.array("h", b)
            r = sorted(math.sqrt(sum(x * x for x in a[i:i + 800]) / 800) + .1 for i in range(0, len(a) - 800, 800))
            return len(a) / 8000, 20 * math.log10(r[len(r) // 10]), 20 * math.log10(r[-len(r) // 10])
        goc, loc, manh = do("khong"), do("giong"), do("giong-manh")
        self.assertAlmostEqual(goc[0], 6, delta=.05)
        self.assertAlmostEqual(loc[0], 6, delta=.05)
        self.assertGreater(goc[1] - loc[1], 10)  # nền hạ hẳn
        self.assertGreater(goc[1] - manh[1], goc[1] - loc[1])
        self.assertAlmostEqual(goc[2], loc[2], delta=2)  # độ to của giọng giữ nguyên
