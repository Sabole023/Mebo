"""Test co anh quet. Chay: python -m unittest test_vedit_scan -v (trong folder scripts)"""
import csv, json, subprocess, sys, tempfile, unittest
from pathlib import Path

VEDIT = Path(__file__).with_name("vedit.py")


def vedit(*a):
    return subprocess.run([sys.executable, str(VEDIT), *map(str, a)], capture_output=True, text=True, encoding="utf-8")


def co(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "json", str(p)], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"]


class AnhQuet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.src, cls.out = Path(cls.tmp.name) / "source goc", Path(cls.tmp.name) / "scan"
        cls.src.mkdir()
        for ten, s in (("doc", "1080x1920"), ("ngang", "1920x1080")):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s={s}:r=30:d=2", "-pix_fmt", "yuv420p", str(cls.src / f"{ten}.mp4")], check=True)
        cls.r = vedit("scan", cls.src, cls.out, "--fps", 30)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_anh_quet_mac_dinh_nho(self):
        self.assertEqual(self.r.returncode, 0, self.r.stderr)
        with open(self.out / "inventory.csv", encoding="utf-8-sig") as f:
            c = {Path(x["file"]).stem: co(self.out / "sheets" / x["sheet"]) for x in csv.DictReader(f)}
        self.assertEqual((c["doc"][0], c["ngang"][0]), (720, 720))
        self.assertLess(c["doc"][1], 1290)
        self.assertLess(c["ngang"][1], 420)

    def test_may_gom_clip_giong(self):
        src, out = Path(self.tmp.name) / "lap", Path(self.tmp.name) / "scan-lap"
        src.mkdir()
        for ten, nguon, loc in (("a1", "testsrc", "null"), ("a2", "testsrc", "eq=brightness=0.08,crop=iw-30:ih-16:14:6,scale=640:360"), ("b1", "smptebars", "null"), ("c den", "color=black", "null"), ("d den", "color=black", "null")):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"{nguon}{':' if '=' in nguon else '='}s=640x360:r=30:d=2", "-vf", loc, "-pix_fmt", "yuv420p", str(src / f"{ten}.mp4")], check=True)
        self.assertEqual(vedit("scan", src, out, "--fps", 30).returncode, 0)

        def doc():
            with open(out / "nhom.csv", encoding="utf-8-sig", newline="") as f:
                return {Path(x["file"]).stem: x for x in csv.DictReader(f)}
        d = doc()
        self.assertEqual(d["a1"]["nhom"], d["a2"]["nhom"])
        self.assertEqual(len({d[k]["nhom"] for k in ("a1", "b1", "c den", "d den")}), 4)  # khung tron thi khong ket luan
        self.assertEqual([d["a1"]["dai_dien"], d["a2"]["dai_dien"], d["a2"]["so"]], ["x", "", "1"])
        self.assertTrue((out / d["a2"]["anh"]).is_file())
        (out / "nhom.csv").unlink()
        self.assertEqual(vedit("scan", src, out, "--fps", 30).returncode, 0)  # quet lai thu da quet van co nhom
        self.assertEqual(doc(), d)

    def test_soi_ra_anh_lon(self):
        r = vedit("soi", self.src / "doc.mp4", self.out / "soi 1.jpg", "--tu", 0.5, "--den", 1.5)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(co(self.out / "soi 1.jpg")[0], 1278)

    def test_soi_moc_sai(self):
        for a in (("--tu", 5), ("--tu", 1, "--den", 1)):
            r = vedit("soi", self.src / "doc.mp4", self.out / "x.jpg", *a)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("LOI", r.stderr)


if __name__ == "__main__":
    unittest.main()
