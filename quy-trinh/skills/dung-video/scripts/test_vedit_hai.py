"""Tự soát miếng hài: chỉ chạy khi thể loại trong brief có Hài."""
import subprocess, sys, tempfile, unittest
from pathlib import Path

VEDIT = Path(__file__).with_name("vedit.py")
DAU = "track,file,in,out,start,gain,note,muc,chu,kieu,lopdb\n"


class Hai(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory()
        cls.g = Path(cls.t.name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=160x90:r=30:d=60", "-f", "lavfi", "-i", "sine=d=60:r=48000", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(cls.g / "a.mp4")], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def soat(self, *dong, the="Vlog + Hài"):
        """dong: (ghi chú, giây) là các cảnh V1 nối nhau; chuỗi là dòng viết sẵn."""
        (self.g / "brief.md").write_text(f"# Brief\n- Thể loại: {the}\n", encoding="utf-8")
        ra, luc = [], 0
        for d in dong:
            ra.append(d if isinstance(d, str) else f"V1+A1,a.mp4,{luc},{luc + d[1]},,,{d[0]},,,")
            luc += 0 if isinstance(d, str) else d[1]
        (self.g / "p.csv").write_text(DAU + "\n".join(ra) + "\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-X", "utf8", str(VEDIT), "pace", str(self.g / "p.csv"), "--fps", "30"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return [d for d in r.stdout.splitlines() if "hai:" in d]

    DU = (("[gài 1: lặp ba]", 3), ("[nghỉ 1]", 1), ("[chốt 1]", 2), ("[phản ứng 1]", 1.5))

    def test_du_thi_im(self):
        self.assertEqual(self.soat(*self.DU), [])
        self.assertEqual(self.soat(("mở", 2), ("[gài 1] [nghỉ 1: 2-3]", 3), ("[chốt 1] [phản ứng 1]", 2)), [])

    def test_phim_khac_thi_khong_soat(self):
        self.assertEqual(self.soat(("mở", 3), ("[gài 1]", 2), the="Vlog"), [])

    def test_chua_danh_dau(self):
        self.assertEqual(len(self.soat(("mở", 3))), 1)

    def test_thieu_phan(self):
        for bo, chu in ((0, "gai"), (2, "chot"), (3, "phan ung")):
            ra = self.soat(*(d for i, d in enumerate(self.DU) if i != bo))
            self.assertEqual(len(ra), 1, ra)
            self.assertIn(f"mieng 1 thieu {chu}", ra[0])

    def test_nghi_bi_de(self):
        chu = "V2,,0,1,3.2,,,,Ủa?,"
        tieng = "A2,a.mp4,0,1,3.3,,,,,"
        nhac = "A2,a.mp4,0,9,0,,,,,"
        for d in (chu, tieng, nhac):
            self.assertEqual(len(self.soat(*self.DU, d)), 1, d)
        for d in ("V2,,0,1.5,2,,,,Ủa?,", "A2,a.mp4,0,9,0,,,2.5:0 3:-30 4:-30 4.2:0,,", "A2,a.mp4,0,9,0,,,,,,tat", "A2,a.mp4,0,1,4,,,,,"):  # chữ của câu trước còn đọng, nhạc đã hạ, lớp tắt, tiếng rơi đúng cú chốt
            self.assertEqual(self.soat(*self.DU, d), [], d)

    def test_mot_tro_ba_lan_va_cach_deu(self):
        m = lambda n, kieu, dai=3: ((f"[gài {n}: {kieu}]", dai), (f"[chốt {n}]", 1), (f"[phản ứng {n}]", 1))
        ra = self.soat(*m(1, "lặp"), *m(2, "im"), *m(3, "Lặp", 6), *m(4, "lặp", 1))
        self.assertEqual(len(ra), 1, ra)
        self.assertIn("3 lan", ra[0])
        ra = self.soat(*m(1, "a"), *m(2, "b"), *m(3, "c"), *m(4, "d"))
        self.assertEqual(len(ra), 1, ra)
        self.assertIn("cach deu", ra[0])


if __name__ == "__main__":
    unittest.main()
