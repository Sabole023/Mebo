"""Cột muc: nhạc hạ xuống nhường lời rồi lên lại trong cùng một clip."""
import subprocess, sys, tempfile, unittest
from pathlib import Path

VEDIT = Path(__file__).with_name("vedit.py")


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Muc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=6", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", cls.g / "v.mp4")
        ff("-f", "lavfi", "-i", "aevalsrc='0.4*sin(2*PI*1000*t)':s=48000:d=7", cls.g / "n.wav")

    def plan(self, muc=None):
        dau, duoi = ("track,file,in,out,start,fade,lut,gain,note", "") if muc is None else ("track,file,in,out,start,fade,lut,gain,note,muc", f",{muc}")
        (self.g / "p.csv").write_text(f"{dau}\nV1,v.mp4,0,6,,,,,{duoi and ','}\nA2,n.wav,0,6,0,,,-3,{duoi}\n", encoding="utf-8")

    def chay(self, *a):
        return subprocess.run([sys.executable, str(VEDIT), *map(str, a)], capture_output=True, text=True, encoding="utf-8")

    def xem(self):
        import numpy as np
        r = self.chay("preview", self.g / "p.csv", self.g / "x.mp4", "--fps", 30, "--size", "320x180")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.g / "x.mp4"), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        return lambda t: 20 * np.log10(np.sqrt((a[int(t * 8000) - 800:int(t * 8000) + 800] ** 2).mean()))

    def test_ha_roi_len(self):
        self.plan("2:0 2.5:-12 4:-12 4.5:0")
        db = self.xem()
        self.assertAlmostEqual(db(1.5) - db(3.2), 12, delta=1)
        self.assertAlmostEqual(db(1.5) - db(2.25), 6, delta=1.5)
        self.assertAlmostEqual(db(1.5), db(5.2), delta=1)

    def test_plan_cu_khong_co_cot(self):
        self.plan()
        db = self.xem()
        self.assertAlmostEqual(db(1), db(5), delta=.5)

    def test_viet_sai_thi_bao_dong(self):
        for sai in ("4:0 2:-3", "abc", "1:x"):
            self.plan(sai)
            r = self.chay("preview", self.g / "p.csv", self.g / "x.mp4", "--fps", 30)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("dong 3", r.stderr)

    def test_bang_ghi_lai(self):
        (self.g / "Video raw").mkdir(exist_ok=True)
        self.plan("2:0 3:-9")
        r = self.chay("build", self.g / "p.csv", self.g / "t", "--fps", 30, "--name", "t")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("2:0 3:-9", (self.g / "t.bang.csv").read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
