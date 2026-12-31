import hashlib
import json
import subprocess as sp
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import tieng_noi as T

LENH = [sys.executable, "-X", "utf8", str(Path(T.__file__).resolve())]


class Thuan(unittest.TestCase):
    def test_moc_cat_cua_auto_editor(self):
        d = {"timebase": "30/1", "chunks": [[0, 30, 1], [30, 60, 0], [60, 90, 99999.0], [90, 120, 1.0]]}
        self.assertEqual(T.tu_v1(d, Fraction(25)), [[0, 1], [3, 4]])
        self.assertEqual(T.tu_v1({"chunks": [[0, 25, 1]]}, Fraction(25)), [[0, 1]])

    def test_srt_doc_lai_dung(self):
        ds = [(0.0, 1.5, "Chào bà"), (3661.25, 3662.0, "Dòng một\nDòng hai")]
        self.assertEqual(T.doc_srt(T.viet_srt(ds)), ds)
        self.assertEqual(T.doc_srt("\ufeff1\r\n00:00:01.000 --> 00:00:02.000\r\nA\r\n\r\nrác\r\n\r\n3\r\n00:00:05,000 --> 00:00:04,000\r\nB"), [(1, 2, "A")])

    def test_gom_dong(self):
        tu = [[0, .3, "Cá", 0], [.3, .6, "tươi", 0], [.6, .9, "đây.", 0], [1, 1.2, "Mời", 0], [2.5, 2.8, "bà", 0], [2.8, 3, "mua", 1]]
        self.assertEqual([c for *_, c in T.gom(tu, 40)], ["Cá tươi đây.", "Mời", "bà", "mua"])
        ds = T.gom([[i * .3, i * .3 + .28, "bánh", 0] for i in range(20)], 20)
        self.assertTrue(all(len(c) <= 20 for *_, c in ds))
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(ds, ds[1:])))


class Chay(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        (self.d / "Project/Docs/app").mkdir(parents=True)
        self.w = self.d / "Lời nói.wav"  # 1 giây tiếng, 2 giây lặng, 1 giây tiếng
        sp.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "aevalsrc='0.3*sin(880*t)*(lt(t,1)+gt(t,3))':d=4:s=16000", str(self.w)], check=True)

    def chay(self, *a, ma=0):
        r = sp.run([*LENH, *map(str, a)], cwd=self.d, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, ma, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def cong_cu(self, **k):
        (self.d / "Project/Docs/app/cong-cu.json").write_text(json.dumps(k), encoding="utf-8")

    def doc(self, duoi):
        return json.loads(next((self.d / "Project/Docs/tieng-noi").glob(f"*.{duoi}.json")).read_text("utf-8"))

    def test_lang_bang_ffmpeg(self):
        self.cong_cu(auto_editor=None, whisper=None)
        self.chay("lang", self.w)
        g = self.doc("lang")["giu"]
        self.assertEqual(len(g), 2, g)
        for co, muon in zip(sum(g, []), (0, 1.2, 2.8, 4)):
            self.assertAlmostEqual(co, muon, delta=.08)
        self.chay("lang", self.w, "--muc", "gat")
        self.assertLess(sum(b - a for a, b in self.doc("lang")["giu"]), 2.3)

    def test_auto_editor_hong_thi_van_co_moc(self):
        self.cong_cu(auto_editor=str(self.d / "khong-co.exe"), whisper=None)
        self.assertIn("dung FFmpeg", self.chay("lang", self.w))
        self.assertEqual(self.doc("lang")["cach"], "FFmpeg")

    def whisper_gia(self):
        lib = self.d / "lib/faster_whisper"
        lib.mkdir(parents=True)
        (lib / "__init__.py").write_text('''
from types import SimpleNamespace as N
class WhisperModel:
    def __init__(self, model, device, **k):
        if device == "cuda": raise RuntimeError("CUDA out of memory")
    def transcribe(self, f, language=None, **k):
        w = [N(start=.1, end=.5, word=" Chào"), N(start=.5, end=.9, word=" bà."), N(start=3.1, end=3.6, word=" Dạ")]
        return iter([N(start=.1, end=3.6, text=" Chào bà. Dạ", words=w)]), N(language=language or "cy", language_probability=.3)
''', encoding="utf-8")
        self.cong_cu(auto_editor=None, whisper=dict(python=sys.executable, lib=str(lib.parent), model="x", thiet_bi="cuda", dll=[]))

    def test_nghe_roi_ra_phu_de_theo_plan(self):
        self.whisper_gia()
        self.assertIn("dung CPU", self.chay("nghe", self.w))
        self.assertEqual(self.doc("loi")["ngon_ngu"], "vi")
        self.assertNotIn("CPU", self.chay("nghe", self.w))  # đã nghe rồi thì không nghe lại
        plan = self.d / "Project/Docs/plan.csv"
        plan.write_text("track,file,in,out,start,note\nA1,../../Lời nói.wav,3,4,,\nA1,../../Lời nói.wav,0,1,5,\n", encoding="utf-8")
        self.chay("srt", plan, "Project/Docs/phu-de.srt")
        ds = T.doc_srt((self.d / "Project/Docs/phu-de.srt").read_text("utf-8"))
        self.assertEqual([(round(a, 2), c) for a, _, c in ds], [(.1, "Dạ"), (5.1, "Chào bà.")])

    def test_chua_cai_whisper(self):
        self.cong_cu(auto_editor=None, whisper=None)
        self.assertIn("chua co faster-whisper", self.chay("nghe", self.w, ma=1))

    def test_chi_gan_phu_de_da_soat(self):
        s = self.d / "Project/Docs/phu-de.srt"
        s.write_text(T.viet_srt([(.5, 1.5, "Ấm ữ ệ ợ đ Ẵ")]), encoding="utf-8", newline="\n")
        plan = self.d / "Project/Docs/plan.csv"
        plan.write_text("track,file,in,out,start,note\nV1+A1,../../a.mp4,0,2,,Cảnh\nV2,../../b.png,0,1,0,\n", encoding="utf-8")
        a = ("gan", s, plan, "--size", "360x640")
        self.assertIn("chua soat", self.chay(*a, ma=1))
        (self.d / "Project/Docs/app/phu-de-soat.json").write_text(json.dumps({"md5": hashlib.md5(s.read_bytes()).hexdigest()}))
        for _ in range(2):  # chạy lại thì thay dòng cũ, không chồng thêm
            self.chay(*a)
        with open(plan, encoding="utf-8", newline="") as h:
            ds = list(T.csv.DictReader(h))
        self.assertEqual([(d["track"], d["chu"], d["kieu"]) for d in ds], [("V1+A1", "", ""), ("V2", "", ""), ("V3", "@phu-de.srt", "k:pd_tiktok pd:1")])
        self.assertEqual((ds[0]["note"], ds[2]["start"], ds[2]["out"]), ("Cảnh", "0", "1.5"))


if __name__ == "__main__":
    unittest.main()
