"""Đo nhạc, ghép nghe thử và bắt lỗi nhạc. Nhạc giả do máy tạo nên biết trước đáp án."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

import numpy as np

import nhac

NHAC = Path(__file__).with_name("nhac.py")
SR = 22050


def bai(dai, muc, bpm=100, het=None):
    """muc: [(giây, dB)]. Nền đều cộng tiếng gõ mỗi phách. het: tắt dần tới giây này."""
    t = np.arange(int(dai * SR)) / SR
    go = np.exp(-(t % (60 / bpm)) * 30) * np.sin(2 * np.pi * 1800 * t)
    x = (.35 * np.sin(2 * np.pi * 220 * t) + .15 * np.sin(2 * np.pi * 331 * t) + .5 * go) * 10 ** (np.interp(t, *zip(*muc)) / 20)
    if het:
        x *= np.clip((het - t) / 3, 0, 1) ** 2
    return (x * .9).astype(np.float32)


def ghi(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(p)], input=x.tobytes(), check=True)


LEN = [(0, -20), (20, -20), (30, -4), (40, -4), (41, -14), (60, -18)]


class Goc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Path(cls.enterClassContext(tempfile.TemporaryDirectory())).resolve()
        cls.docs, m = cls.g / "Project/Docs", cls.g / "Sound/Music"
        cls.docs.mkdir(parents=True)
        (cls.g / "Video raw").mkdir()
        ghi(m / "len.wav", bai(60, LEN, het=58))
        ghi(m / "cat.wav", bai(60, LEN)[:35 * SR])
        ghi(m / "deu.wav", bai(100, [(0, -10), (100, -10)], het=98))
        # phim 90 giây: dâng từ 30, đỉnh 45 đến 55, rồi xuống và kết
        ghi(m / "phim.wav", bai(100, [(0, -22), (30, -20), (45, -4), (55, -4), (57, -13), (100, -18)], het=89))
        for i in range(4):
            ghi(m / f"b{i}.wav", bai(60, [(0, -14), (60, -12)], het=59))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=160x90:r=30:d=200", "-f", "lavfi", "-i", "sine=300:d=200", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "40", "-pix_fmt", "yuv420p", str(cls.g / "Video raw/v.mp4")], check=True)

    def chay(self, *a):
        return subprocess.run([sys.executable, "-X", "utf8", str(NHAC), *map(str, a)], cwd=self.g, capture_output=True, text=True, encoding="utf-8")

    def plan(self, nhac_, dai=90, ten="p.csv"):
        d = ["track,file,in,out,start,fade,lut,gain,note,muc", f"V1+A1,../../Video raw/v.mp4,0,{dai},,,,-20,cảnh,"]
        d += [f"A{8 + i % 2},../../Sound/Music/{f},{a},{b},{luc},{fade},,{gain},NHAC," for i, (f, a, b, luc, fade, gain) in enumerate(nhac_)]
        (self.docs / ten).write_text("\n".join(d) + "\n", encoding="utf-8")
        return f"Project/Docs/{ten}"

    def cam(self, dinh=50, chuong=(), doan=(), dai=90):
        f = self.docs / "nhac/cam-xuc.json"
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps({"dai": dai, "dinh": dinh, "chuong": list(chuong), "doan": list(doan)}), encoding="utf-8")


class Do(Goc):
    def do_(self, ten):
        r = self.chay("do", f"Sound/Music/{ten}")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads((self.docs / "nhac/do.json").read_text(encoding="utf-8"))[f"Sound/Music/{ten}"]

    def test_bai_co_len_xuong(self):
        d = self.do_("len.wav")
        self.assertAlmostEqual(d["bpm"], 100, delta=1)
        self.assertTrue(30 <= d["dinh"] <= 40, d["dinh"])
        self.assertTrue(any(a <= 26 and b >= 24 for a, b in d["dang"]), d["dang"])
        self.assertTrue(any(a >= 40 for a, b in d["lang"]), d["lang"])
        self.assertTrue(d["ket_that"] and not d["phang"], {k: v for k, v in d.items() if k != "muc"})

    def test_bai_bi_cat_va_bai_deu(self):
        self.assertFalse(self.do_("cat.wav")["ket_that"])
        self.assertTrue(self.do_("deu.wav")["phang"])

    def test_giu_ket_qua_bai_khac(self):
        self.do_("cat.wav")
        self.do_("deu.wav")
        self.assertLessEqual({"Sound/Music/cat.wav", "Sound/Music/deu.wav"}, set(json.loads((self.docs / "nhac/do.json").read_text(encoding="utf-8"))))

    def test_so_bai(self):
        self.assertEqual([nhac.so_bai_toi_da(x) for x in (60, 89, 90, 150, 151, 240, 241, 331)], [1, 1, 2, 2, 3, 3, 4, 5])

    def test_la_nhac(self):
        self.assertTrue(nhac.la_nhac("F:/x/Project/Docs/../../Sound/Music/a b.mp3"))
        self.assertFalse(nhac.la_nhac("F:/x/Sound/Soundfx/a.wav"))
        self.assertFalse(nhac.la_nhac("F:/Music/Sound/a.wav"))


class Soi(Goc):
    def soi(self, *a, **k):
        r = self.chay("soi", self.plan(*a, **k))
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode, int("LOI" in r.stdout), r.stdout + r.stderr)
        self.assertTrue(r.stdout, r.stderr)
        return [x[4:] for x in r.stdout.splitlines() if x.startswith("LOI")]

    def mot(self, loi, ten, giay=None):
        self.assertEqual(len(loi), 1, loi)
        self.assertIn(ten, loi[0])
        if giay is not None:
            p, s = loi[0].split()[0].split(":")
            self.assertAlmostEqual(int(p) * 60 + float(s), giay, delta=1.5)

    def test_plan_dung(self):
        self.cam()
        self.assertEqual(self.soi([("phim.wav", 0, 90, 0, 0, 0)]), [])

    def test_nhac_tat(self):
        ho = [("phim.wav", 0, 20, 0, 5, 0), ("phim.wav", 23, 90, 23, 5, 0)]
        self.cam()
        loi = self.soi(ho)
        self.assertTrue(any("tắt" in x and x.startswith("0:2") for x in loi), loi)
        self.cam(doan=[{"tu": 19, "den": 24, "lang": True}])
        self.assertFalse(any("tắt" in x for x in self.soi(ho)))

    def test_vun_va_doi_bai_gan_dinh(self):
        self.cam(chuong=[5])
        self.assertTrue(any("vụn" in x for x in self.soi([("b0.wav", 0, 5, 0, 3, -8), ("phim.wav", 5, 90, 5, 3, 0)])))
        self.cam(chuong=[46])
        loi = self.soi([("phim.wav", 0, 46, 0, 3, 0), ("deu.wav", 54, 98, 46, 3, 0)])
        self.assertTrue(any("đổi bài sai chỗ" in x and "cách đỉnh" in x for x in loi), loi)

    def test_doi_bai_dung_chuong(self):
        self.cam(chuong=[25])
        self.assertEqual(self.soi([("b0.wav", 0, 25, 0, 3, -8), ("phim.wav", 25, 90, 25, 3, 0)]), [])
        self.cam(chuong=[])
        self.mot(self.soi([("b0.wav", 0, 25, 0, 3, -8), ("phim.wav", 25, 90, 25, 3, 0)]), "đổi bài sai chỗ", 25)

    def test_phang(self):
        self.cam()
        self.mot(self.soi([("deu.wav", 8, 98, 0, 0, 0)]), "phẳng")

    def test_dinh_lech(self):
        self.cam(dinh=61)
        self.mot(self.soi([("phim.wav", 0, 90, 0, 0, 0)]), "đỉnh lệch", 61)

    def test_dinh_la_khoang_lang(self):
        self.cam(dinh=22, doan=[{"tu": 19, "den": 24, "lang": True}])
        self.assertFalse(any("đỉnh" in x or "phẳng" in x for x in self.soi([("phim.wav", 0, 90, 0, 0, 0)])))

    def test_ket_cut_va_cuu_bang_duoi(self):
        self.cam()
        self.mot(self.soi([("phim.wav", 0, 80, 0, 0, 0)], dai=80), "kết cụt", 80)
        r = self.chay("duoi", "Sound/Music/phim.wav", "--tai", 80, "--dai", 3, "--ra", "Sound/Music/Duoi/phim.wav")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.soi([("phim.wav", 0, 80, 0, 0, 0), ("Duoi/phim.wav", 0, 3, 80, 0, 0)], dai=83), [])

    def test_qua_so_bai(self):
        self.cam(dinh=100, chuong=[45, 90, 135], dai=180)
        loi = self.soi([(f"b{i}.wav", 0, 45, 45 * i, 3, 0) for i in range(4)], dai=180)
        self.assertTrue(any("quá số bài" in x and "4 bài" in x for x in loi), loi)

    def test_khong_nhac(self):
        self.cam()
        self.assertEqual(self.soi([]), [])


class Ghep(Goc):
    def pa(self, *ds):
        self.cam()
        (self.docs / "nhac/phuong-an.json").write_text(json.dumps({"phuong_an": [{"id": i, "ten": i, "dat": d} for i, d in ds]}), encoding="utf-8")

    def luong(self, f, loai):
        return subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", f"0:{loai}", "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True, check=True).stdout

    def test_ba_ban_chung_hinh(self):
        d = lambda f, a, b, luc=0: {"file": f"Sound/Music/{f}", "vao": a, "ra": b, "luc": luc, "gain": -6, "fade": 5}
        self.pa(("a", [d("phim.wav", 0, 20)]), ("b", [d("phim.wav", 40, 60)]), ("c", [d("b0.wav", 0, 9), {**d("b1.wav", 0, 12, 8), "muc": "1:0 2:-6"}]))
        r = self.chay("ghep", self.plan([("deu.wav", 0, 5, 0, 0, 0)], dai=20, ten="plan-tho.csv"), "--size", "160x90")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        f = [self.g / f"Export/Preview/nhac/{i}.mp4" for i in "abc"]
        self.assertEqual(len({self.luong(x, "v") for x in f}), 1)
        self.assertEqual(len({self.luong(x, "a") for x in f}), 3)
        duong = json.loads((self.docs / "nhac/duong.json").read_text(encoding="utf-8"))
        self.assertEqual([len(duong[i]) for i in "abc"], [20, 20, 20])
        self.assertEqual(sorted(p.name for p in self.g.glob("Export/Preview/nhac/*")), ["a.mp4", "b.mp4", "c.mp4"])

    def test_lay_qua_cuoi_bai(self):
        self.pa(("z", [{"file": "Sound/Music/b0.wav", "vao": 0, "ra": 75, "luc": 0}]))
        r = self.chay("ghep", self.plan([], dai=20, ten="plan-tho.csv"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("b0.wav chỉ dài 60.0 giây", r.stderr)
        self.assertFalse((self.g / "Export/Preview/nhac/z.mp4").exists())

    def test_tach_va_moc(self):
        p = self.plan([("phim.wav", 0, 45, 0, 0, 0), ("b0.wav", 0, 45, 45, 0, 0)])
        self.assertEqual(self.chay("tach", p, "Project/Docs/kn.csv").returncode, 0)
        self.assertEqual((self.docs / "kn.csv").read_text(encoding="utf-8").splitlines(), (self.docs / "p.csv").read_text(encoding="utf-8").splitlines()[:2])
        self.assertNotEqual(self.chay("tach", p, "kn.csv").returncode, 0)
        self.chay("moc", p, "gan.txt")
        self.assertIn("Không gắn lại được bằng một âm thanh trên TikTok", (self.g / "gan.txt").read_text(encoding="utf-8"))
        self.chay("moc", self.plan([("phim.wav", 12, 90, 0, 0, 0)]), "gan.txt")
        t = (self.g / "gan.txt").read_text(encoding="utf-8")
        self.assertIn("lấy từ 0:12.0", t)
        self.assertNotIn("Không gắn", t)


if __name__ == "__main__":
    unittest.main()
