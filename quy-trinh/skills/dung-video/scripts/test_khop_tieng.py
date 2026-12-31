"""Khop tieng thu roi voi video. Tieng gia: cac am ngan ngau nhien, giong nhip noi. Chay: python -m unittest test_khop_tieng -v"""
import csv, subprocess, sys, tempfile, unittest, wave
from pathlib import Path

VEDIT, SR = Path(__file__).with_name("vedit.py"), 16000


def tieng(giay, so):
    import numpy as np
    r = np.random.default_rng(so); x = np.zeros(giay * SR); t = 0.2
    while t < giay - .4:
        n = int(r.uniform(.06, .3) * SR); k = np.arange(n) / SR; f = r.uniform(250, 3000); i = int(t * SR)
        x[i:i + n] += r.uniform(.1, .4) * np.sin(2 * np.pi * f * k) * np.hanning(n); t += n / SR + r.exponential(.12)
    return x


def ghi(p, x):
    import numpy as np
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


class KhopTieng(unittest.TestCase):
    def test_tim_dung_file_dung_cho(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as t:
            s, o = Path(t) / "src", Path(t) / "scan"; s.mkdir(); a, b = tieng(70, 1), tieng(40, 2); r = np.random.default_rng(9)
            ghi(s / "ZOOM1.wav", a); ghi(s / "ZOOM2.wav", b); ghi(s / "la.wav", tieng(30, 3))
            cho = {"v1": (a, 12.4, 10), "v2": (b, 25.13, 8), "v3": (a, 63, 12)}  # v3 quay tiep sau khi may ghi da tat
            for ten, (x, dau, dai) in cho.items():
                y = x[int(dau * SR):int((dau + dai) * SR)]; y = np.concatenate([y, np.zeros(dai * SR - len(y))]); y = .4 * y + .2 * np.concatenate([np.zeros(700), y[:-700]]) + r.normal(0, .01, len(y)); ghi(Path(t) / "x.wav", y)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=s=160x90:r=30:d={dai}", "-i", str(Path(t) / "x.wav"), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(s / f"{ten}.mp4")], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=160x90:r=30:d=6", "-pix_fmt", "yuv420p", str(s / "cam.mp4")], check=True)
            q = subprocess.run([sys.executable, "-X", "utf8", str(VEDIT), "scan", str(s), str(o), "--fps", "30"], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(q.returncode, 0, q.stderr)
            with open(o / "khop-tieng.csv", encoding="utf-8-sig") as h: d = {Path(x["video"]).stem: x for x in csv.DictReader(h)}
            self.assertEqual({k: Path(x["tieng"]).name for k, x in d.items()}, {"v1": "ZOOM1.wav", "v2": "ZOOM2.wav", "v3": "ZOOM1.wav"})
            for k, (_, dau, _d) in cho.items(): self.assertAlmostEqual(float(d[k]["lech"]), dau, delta=.02)
            self.assertAlmostEqual(float(d["v3"]["cuoi"]), 7, delta=.1)

    def test_khong_co_file_ghi_am(self):
        with tempfile.TemporaryDirectory() as t:
            s, o = Path(t) / "src", Path(t) / "scan"; s.mkdir()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=160x90:r=30:d=4", "-pix_fmt", "yuv420p", str(s / "cam.mp4")], check=True)
            q = subprocess.run([sys.executable, "-X", "utf8", str(VEDIT), "scan", str(s), str(o), "--fps", "30"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(q.returncode, 0, q.stderr); self.assertFalse((o / "khop-tieng.csv").exists())


if __name__ == "__main__":
    unittest.main()
