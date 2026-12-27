"""Hình, chữ và tiếng phải rơi đúng mốc trong bản xem thử và bản cuối. Clip giả, không cần source thật."""
import subprocess, sys, tempfile, unittest
from pathlib import Path

VEDIT = Path(__file__).with_name("vedit.py")
FPS, N = 30, 24  # 24 cú máy, mỗi cú 0,5 giây


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Khop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        (cls.g / "Video raw").mkdir()
        # clip 20 giây: tiếng bíp 0,1 giây ở đầu mỗi giây chẵn 0, 2, 4...
        bip = "aevalsrc='0.5*sin(2*PI*1000*t)*lt(mod(t,2),0.1)':s={}:d=20"
        ff("-f", "lavfi", "-i", "color=0x202020:s=320x180:r=30:d=20", "-f", "lavfi", "-i", bip.format(44100), "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", "-c:a", "aac", cls.g / "Video raw/a.mp4")
        # clip mang nhãn màu khác: FFmpeg từng khởi động lại bộ ghép ở mỗi chỗ đổi nhãn, làm chữ trễ dần và tiếng lệch
        ff("-i", cls.g / "Video raw/a.mp4", "-c", "copy", "-bsf:v", "h264_metadata=colour_primaries=6:transfer_characteristics=6:matrix_coefficients=6", cls.g / "Video raw/c.mp4")
        ff("-f", "lavfi", "-i", bip.format(48000), cls.g / "b.wav")
        ff("-f", "lavfi", "-i", "color=white:s=320x180:r=30:d=1", "-vf", "format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", "4", cls.g / "chu.mov")
        dong = ["track,file,in,out,start,fade,lut,gain,note"]
        dong += [f"V1,Video raw/{"ac"[i % 2]}.mp4,{i % 30 * .5},{i % 30 * .5 + .5},,,,," for i in range(N)]
        cls.chu = [1, 5, 9.5]
        dong += [f"V2,chu.mov,0,1,{t},,,," for t in cls.chu]
        cls.tieng = [0.5 + 2.9 * k for k in range(4)]  # mỗi clip cắt đúng từ một tiếng bíp
        dong += [f"A1,Video raw/a.mp4,{k % 8 * 2 + 2},{k % 8 * 2 + 2.4},{t},,,," for k, t in enumerate(cls.tieng)]
        dong += [f"A2,b.wav,4,4.4,{t + 1.3},,,," for t in cls.tieng[:3]]
        (cls.g / "plan.csv").write_text("\n".join(dong) + "\n", encoding="utf-8")

    def chay(self, *a):
        r = subprocess.run([sys.executable, str(VEDIT), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def do(self, f):
        import numpy as np
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        to = np.abs(a[:len(a) // 80 * 80]).reshape(-1, 80).max(1) > .05  # từng 10 ms
        bip = [i / 100 for i in range(len(to)) if to[i] and not to[max(0, i - 15):i].any()]
        v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=1:1,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8)
        sang = v > 128
        chu = [i / FPS for i in range(len(sang)) if sang[i] and not (i and sang[i - 1])]
        return len(a) / 8000, len(v) / FPS, bip, chu

    def dung(self, f):
        tieng, hinh, bip, chu = self.do(f)
        self.assertAlmostEqual(hinh, N * .5, delta=.05)
        self.assertAlmostEqual(tieng, N * .5, delta=.08)
        dich = sorted([*self.tieng, *(t + 1.3 for t in self.tieng[:3])])
        self.assertEqual(len(bip), len(dich), bip)
        for a, b in zip(bip, dich):
            self.assertAlmostEqual(a, b, delta=.05)
        self.assertEqual(len(chu), len(self.chu), chu)
        for a, b in zip(chu, self.chu):
            self.assertAlmostEqual(a, b, delta=.04)

    def test_ban_xem_thu(self):
        self.chay("preview", self.g / "plan.csv", self.g / "xem.mp4", "--fps", FPS, "--size", "320x180")
        self.dung(self.g / "xem.mp4")

    def test_ban_cuoi(self):
        self.chay("export", self.g / "plan.csv", self.g / "cuoi.mp4", "--fps", FPS, "--size", "320x180", "--mbps", 2)
        self.dung(self.g / "cuoi.mp4")

    def test_nhan_mau_khong_lam_doi_mau(self):
        """Cùng một màu đỏ: ghi nhãn 709, không ghi nhãn, và quay thật bằng 601. Lên bản dựng phải ra cùng một màu."""
        import numpy as np
        nguon = lambda m: ["-f", "lavfi", "-i", "color=0xC83C28:s=320x180:r=30:d=1", "-vf", f"scale=out_color_matrix={m}:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", 1]
        nhan = lambda m: ["-bsf:v", f"h264_metadata=colour_primaries={m}:transfer_characteristics={m}:matrix_coefficients={m}"]
        ff(*nguon("bt709"), *nhan(1), self.g / "m709.mp4")
        ff("-i", self.g / "m709.mp4", "-c", "copy", *nhan(2), self.g / "mkhong.mp4")
        tron = nguon("bt709"); tron[5] += ",setparams=colorspace=unknown:color_primaries=unknown:color_trc=unknown"
        ff(*tron, self.g / "mtron.mp4")  # cả vỏ file lẫn khung hình đều không ghi nhãn
        ff(*nguon("bt601"), *nhan(6), self.g / "m601.mp4")
        n = [i / 16 for i in range(17)]
        (self.g / "id.cube").write_text("LUT_3D_SIZE 17\n" + "\n".join(f"{r} {g} {b}" for b in n for g in n for r in n) + "\n")
        for lut in ("", "id.cube"):
            (self.g / "mau.csv").write_text("track,file,in,out,start,fade,lut,gain,note\n" + "".join(f"V1,{x}.mp4,0,1,,,{lut},,\n" for x in ("m709", "mkhong", "m601", "mtron")), encoding="utf-8")
            self.chay("preview", self.g / "mau.csv", self.g / "mau.mp4", "--fps", FPS, "--size", "320x180")
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.g / "mau.mp4"), "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
            k = np.frombuffer(raw, np.uint8).reshape(-1, 86400).astype(float)
            for i in (15, 45, 75, 105):
                for a, b, dung in ((0, 57600, 91), (57600, 72000, 105), (72000, 86400, 190)):
                    self.assertAlmostEqual(k[i][a:b].mean(), dung, delta=2.5, msg=f"lut={lut!r} khung {i}")


if __name__ == "__main__":
    unittest.main()
