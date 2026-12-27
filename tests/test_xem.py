import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

from mebo import phanloai, xem


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Xem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t = tempfile.TemporaryDirectory()
        cls.addClassCleanup(t.cleanup)
        cls.s = Path(t.name)
        ff("-f", "lavfi", "-i", "testsrc2=s=720x1280:r=60:d=2", "-f", "lavfi", "-i", "sine=d=2", "-c:v", "libx265", "-pix_fmt", "yuv420p10le", "-preset", "ultrafast", "-x265-params", "log-level=none", cls.s / "Cảnh 1.mp4")
        ff("-f", "lavfi", "-i", "sine=d=1", "-af", "adelay=1000", cls.s / "a.wav")
        (cls.s / "hong.mp4").write_bytes(b"x")

    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory()))
        f = self.da / "Project/Docs/scan/inventory.csv"
        f.parent.mkdir(parents=True)
        f.write_text("file,sec,w,h,sheet\n" + "".join(f"{self.s / x},{n},720,1280,{s}\n" for x, n, s in (("Cảnh 1.mp4", 2, "1.jpg"), ("a.wav", 2, ""), ("hong.mp4", "", "3.jpg"))), encoding="utf-8")
        self.x, self.doi = xem.Xem(lambda: None), [c["id"] for c in phanloai.kho(self.da)]

    def test_ban_nhe_xem_duoc(self):
        goc = (self.s / "Cảnh 1.mp4").read_bytes()
        p = self.x.clip(self.da, self.doi[0])
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,pix_fmt,width,height", "-of", "csv=p=0", self.da / p], capture_output=True, text=True).stdout.split()
        self.assertEqual(r, ["h264,540,960,yuv420p", "aac"])
        luc = (self.da / p).stat().st_mtime_ns
        self.assertEqual((self.x.clip(self.da, self.doi[0]), (self.da / p).stat().st_mtime_ns), (p, luc))
        self.assertTrue(self.x.clip(self.da, self.doi[1]).endswith(".m4a"))
        self.assertEqual((self.s / "Cảnh 1.mp4").read_bytes(), goc)

    def test_clip_hong(self):
        for i in (self.doi[2], "la"):
            with self.assertRaises(xem.LoiXem):
                self.x.clip(self.da, i)
        self.assertEqual([p.name for p in (self.da / xem.CHO).glob("*")], [])

    def test_anh_lon(self):
        self.x.anh_lon(self.da)
        het = time.time() + 20
        while self.x.dang_lam() and time.time() < het:
            time.sleep(.05)
        k = phanloai.kho(self.da)
        self.assertTrue((self.da / k[0]["lon"]).is_file())
        self.assertEqual([c["lon"] for c in k[1:]], [None, None])

    def test_song(self):
        s = self.x.song(self.da)
        self.assertEqual(set(s), {self.doi[1]})
        a = s[self.doi[1]]
        self.assertEqual((len(a), max(a), a[10]), (xem.COT, 100, 0))
        self.assertGreater(a[-20], 80)

    def test_nghi_thi_buong_source(self):
        dai = self.s / "dai.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=60:d=60", "-c:v", "libx264", "-preset", "ultrafast", "-crf", 40, dai)
        f = self.da / "Project/Docs/scan/inventory.csv"
        f.write_text(f"file,sec\n{dai},60\n", encoding="utf-8")
        loi = []

        def mo():
            try:
                self.x.clip(self.da, phanloai.kho(self.da)[0]["id"])
            except xem.LoiXem as e:
                loi.append(e)
        t = threading.Thread(target=mo)
        t.start()
        time.sleep(.4)
        with self.x.nghi():
            t.join(5)
            self.assertFalse(t.is_alive())
            self.assertEqual(len(loi), 1)
            dai.rename(self.s / "dai2.mp4")
            (self.s / "dai2.mp4").rename(dai)
            with self.assertRaises(xem.LoiXem):
                self.x.clip(self.da, phanloai.kho(self.da)[0]["id"])


if __name__ == "__main__":
    unittest.main()
