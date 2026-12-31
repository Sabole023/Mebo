import csv, subprocess, tempfile, unittest
from pathlib import Path

import numpy as np

import vedit

NHOM = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def khung(p):  # moi khung cua file mau co do sang 20 + 2 x so thu tu
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "crop=20:20:22:12,scale=1:1:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return [round((x * 219 / 255 + 16 - 20) / 2) for x in b]  # gray cua FFmpeg la 0..255


class Toc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._t = tempfile.TemporaryDirectory(); cls.t = Path(cls._t.name)
        ff("-f", "lavfi", "-i", "color=black:s=64x36:r=30:d=3.334,format=yuv420p,geq=lum='20+2*N':cb=128:cr=128", "-f", "lavfi", "-i", "aevalsrc='0.5*sin(2*PI*440*t)*between(t,1,2)':s=48000:d=3.334", "-frames:v", 100,
           "-c:v", "libx264", "-crf", 4, "-pix_fmt", "yuv420p", *NHOM, "-c:a", "aac", "-shortest", cls.t / "m.mp4")
        ff("-f", "lavfi", "-i", "color=0x00FF00@0.5:s=40x80,format=rgba", "-frames:v", 1, cls.t / "a.png")

        cls.goc = khung(cls.t / "m.mp4")

    @classmethod
    def tearDownClass(cls): cls._t.cleanup()

    def lam(self, *dong, ten="r"):
        cot = ["track", "file", "in", "out", "start", "fade", "lut", "gain", "note", "muc", "toc", "hinh", "lopdb"]
        with open(self.t / "p.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, cot, restval=""); w.writeheader(); w.writerows(dong)
        r = subprocess.run(["python", "-X", "utf8", str(Path(vedit.__file__)), "preview", "p.csv", f"{ten}.mp4", "--fps", "30", "--size", "64x36", "--crf", "4"], cwd=self.t, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); return self.t / f"{ten}.mp4"

    def dung(self, ra, mong):
        mong = [self.goc[x] for x in mong]  # so voi chinh file mau, vi do sang doc ra co the lech mot chut
        self.assertEqual(len(ra), len(mong)); self.assertLessEqual(max(abs(a - b) for a, b in zip(ra, mong)), 1, (ra, mong)); self.assertLess(sum(abs(a - b) for a, b in zip(ra, mong)) / len(ra), .35, (ra, mong))

    def test_nhanh_cham_nguoc(self):
        g = lambda x: f"{x / 30:.6f}"
        for toc, a, b in ((2, 10, 70), (.5, 10, 30), (-1, 10, 60), (1.5, 9, 69), (-2, 20, 80)):
            n = round((b - a) / abs(toc)); K = int(100 / abs(toc) + 1e-6)
            mong = [int(a + k * toc + 1e-6) for k in range(n)] if toc > 0 else [int(np.ceil((K - (K - round(b / -toc)) - k) * -toc - 1e-6)) - 1 for k in range(n)]
            with self.subTest(toc=toc): self.dung(khung(self.lam(dict(track="V1+A1", file="m.mp4", **{"in": g(a), "out": g(b)}, toc=toc))), mong)

    def test_chuyen_canh_co_hinh_du(self):
        f = khung(self.lam(dict(track="V1", file="m.mp4", **{"in": "0", "out": "1"}), dict(track="V1", file="m.mp4", **{"in": "1", "out": "3"}, toc="2", fade="6"), dict(track="V1", file="m.mp4", **{"in": "0.5", "out": "1.5"}, fade="6")))
        self.assertEqual(len(f), 30 + 30 + 30); self.assertAlmostEqual(f[40], self.goc[50], delta=1); self.assertAlmostEqual(f[80], self.goc[35], delta=1)

    def test_tieng_giu_cao_do_va_dung_cho(self):
        p = self.lam(dict(track="V1+A1", file="m.mp4", **{"in": "0", "out": "3"}, toc="2"))
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        co = np.where(np.abs(x) > .08)[0] / 48000; self.assertAlmostEqual(co[0], .5, delta=.04); self.assertAlmostEqual(co[-1], 1, delta=.04)
        s = np.abs(np.fft.rfft(x[int(.6 * 48000):int(.9 * 48000)])); self.assertAlmostEqual(np.argmax(s) / .3, 440, delta=8)

    def test_file_khong_ghi_nhan_mau_thi_giu_dung_mau(self):
        ff("-f", "lavfi", "-i", "color=0xB87840:s=64x36:r=30:d=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=unknown:color_primaries=unknown:color_trc=unknown:range=unknown", "-c:v", "libx264", "-crf", 4, self.t / "nau.mp4")
        def giua(toc): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.lam(dict(track="V1", file="nau.mp4", **{"in": "0", "out": "1"}, toc=toc))), "-frames:v", "1", "-vf", "crop=2:2:30:16,format=yuv444p", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).astype(int)
        goc = giua("")
        for toc in ("2", "-1"):
            with self.subTest(toc=toc): self.assertLessEqual(np.abs(giua(toc) - goc).max(), 1)

    def test_hinh(self):
        ff("-f", "lavfi", "-i", "color=0xB87840:s=64x36:r=30:d=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", 4, *NHOM, self.t / "n.mp4"); ff("-f", "lavfi", "-i", "color=0x2040A0:s=64x36:r=30:d=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", 4, *NHOM, self.t / "x.mp4")
        p = self.lam(dict(track="V1", file="x.mp4", **{"in": "0", "out": "1"}), dict(track="V1", file="n.mp4", **{"in": "0.5", "out": "1.5"}, fade="6", hinh="co:0.5 x:0.25"), dict(track="V2", file="n.mp4", **{"in": "0", "out": "1"}, start="0", hinh="co:0.25@0~deu>0.75@1~deu mo:1"))
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout; F = np.frombuffer(b, np.uint8).reshape(-1, 36, 64, 3).astype(int); self.assertEqual(len(F), 60)
        gan = lambda f, y, x, m: self.assertLess(np.abs(F[f, y, x] - m).max(), 9, (f, y, x, F[f, y, x]))
        nau, xanh = [184, 120, 64], [32, 64, 160]; rong = [int((np.abs(F[f, 18] - nau).max(axis=1) < 60).sum()) for f in (1, 14, 26)]
        for a, b in zip(rong, (17, 31, 44)): self.assertAlmostEqual(a, b, delta=3)
        gan(1, 2, 2, xanh); gan(10, 18, 32, nau); gan(45, 18, 48, nau); gan(45, 18, 10, [0, 0, 0]); gan(45, 3, 48, [0, 0, 0])

    def test_am_luong_ca_lop(self):
        def do(**a2):
            p = self.lam(dict(track="V1", file="m.mp4", **{"in": "0", "out": "3"}), dict(track="A1", file="m.mp4", **{"in": "1.1", "out": "1.4"}, start="0.5"), dict(track="A1", file="m.mp4", **{"in": "1.1", "out": "1.4"}, start="1.5", gain="-3", **a2))
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
            return [20 * np.log10(np.sqrt(np.mean(x[int(t * 48000):int((t + .15) * 48000)] ** 2)) + 1e-6) for t in (.58, 1.58)]
        goc, giam, tat = do(), do(lopdb="-6"), do(lopdb="tat")
        for a, b in zip(goc, giam): self.assertAlmostEqual(a - b, 6, delta=.3)
        self.assertLess(max(tat), -80)

    def test_hinh_tren_video_quay_doc(self):
        ff("-f", "lavfi", "-i", "color=red:s=64x36:r=30:d=1,drawbox=x=0:y=0:w=16:h=36:c=blue:t=fill,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", 4, *NHOM, self.t / "n0.mp4"); ff("-display_rotation", "-90", "-i", self.t / "n0.mp4", "-c", "copy", self.t / "doc.mp4")
        anh = [np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.lam(dict(track="V1", file="doc.mp4", **{"in": "0", "out": "0.5"}, hinh=h))), "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(36, 64, 3).astype(int) for h in ("", "mo:0.999")]
        self.assertLess(np.abs(anh[0] - anh[1])[:, 24:40].mean(), 14); self.assertGreater(anh[1][3, 32, 2], 150); self.assertGreater(anh[1][30, 32, 0], 150); self.assertLess(anh[1][18, 5].max(), 12)

    def test_anh(self):
        p = self.lam(dict(track="V1", file="m.mp4", **{"in": "0", "out": "2"}), dict(track="V2", file="a.png", **{"in": "0", "out": "1"}, start="0.5"))
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
        F = np.frombuffer(b, np.uint8).reshape(-1, 36, 64, 3).astype(int)
        self.assertEqual(len(F), 60); xanh = F[:, 18, 32, 1] - F[:, 18, 32, 0]; self.assertLess(xanh[14], 6); self.assertGreater(xanh[15], 90); self.assertGreater(xanh[44], 90); self.assertLess(xanh[45], 6); self.assertLess(F[30, 18, 2, 1] - F[30, 18, 2, 0], 6)


if __name__ == "__main__": unittest.main()
