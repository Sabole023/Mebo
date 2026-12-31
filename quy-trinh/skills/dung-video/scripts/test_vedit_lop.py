"""Hiệu ứng, chuyển cảnh, chữ, phụ đề và hòa lớp trong plan.csv ra đúng chỗ, đúng số khung."""
import csv, json, subprocess as sp, tempfile, unittest
from fractions import Fraction
from pathlib import Path

import vedit

COT = "track,file,in,out,start,fade,lut,gain,note,toc,hinh,lopdb,fx,chuyen,chu,kieu,giu".split(",")

NHOM = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def ff(*a): sp.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Lop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(); cls.d = Path(cls.t.name)
        for ten, mau in (("do", "0xc02020"), ("lam", "0x2020c0"), ("xam", "0x808080")):
            ff("-f", "lavfi", "-i", f"color={mau}:s=320x180:r=30:d=2", "-f", "lavfi", "-i", "sine=440:d=2", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *NHOM, "-crf", 4, "-c:a", "aac", "-shortest", cls.d / f"{ten}.mp4")

    @classmethod
    def tearDownClass(cls): cls.t.cleanup()

    def phim(self, *dong, ten="plan.csv"):
        p = self.d / ten
        with open(p, "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, COT, restval=""); w.writeheader(); w.writerows(dong)
        r = self.d / f"{p.stem}.mp4"
        x = sp.run(["python", "-X", "utf8", vedit.__file__, "preview", str(p), str(r), "--fps", "30"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(x.returncode, 0, x.stdout[-800:] + x.stderr[-1500:])
        self.ra = x.stdout
        return r

    def khung(self, f, i, loc=""):
        b = sp.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"select=eq(n\\,{i}),scale=in_color_matrix=bt709{loc},format=rgb24", "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        return b

    def diem(self, f, i, x, y):
        d = vedit.probe(f); k = (int(y * d["h"]) * d["w"] + int(x * d["w"])) * 3; return tuple(self.khung(f, i)[k:k + 3])

    def so_khung(self, f):
        return int(sp.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)

    def gan(self, a, b, l=12): self.assertTrue(all(abs(x - y) <= l for x, y in zip(a, b)), (a, b))

    def test_hieu_ung_va_loc_mau(self):
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 1, "fx": "am_ban"}, {"track": "V1+A1", "file": "lam.mp4", "in": 0, "out": 1, "fx": "den_trang"})
        self.assertEqual(self.so_khung(r), 60); self.gan(self.diem(r, 10, .5, .5), (63, 223, 223)); a = self.diem(r, 45, .5, .5); self.assertLess(max(a) - min(a), 8)

    def test_chuyen_canh_va_dung_hinh_o_mep(self):
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 2}, {"track": "V1+A1", "file": "lam.mp4", "in": 0, "out": 2, "fade": 20, "chuyen": "gat_trai:giu"})
        self.assertEqual(self.so_khung(r), 120); self.gan(self.diem(r, 45, .5, .5), (192, 32, 32)); self.gan(self.diem(r, 80, .5, .5), (32, 32, 192))
        self.gan(self.diem(r, 60, .05, .5), (192, 32, 32)); self.gan(self.diem(r, 60, .95, .5), (32, 32, 192))

    def test_thieu_hinh_du_ma_khong_dung_hinh_thi_bao(self):
        p = self.d / "sai.csv"; p.write_text("track,file,in,out,fade,chuyen\nV1+A1,do.mp4,0,2,,\nV1+A1,lam.mp4,0,2,20,gat_trai\n", "utf-8-sig")
        x = sp.run(["python", "-X", "utf8", vedit.__file__, "preview", str(p), str(self.d / "sai.mp4"), "--fps", "30"], capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(x.returncode, 0); self.assertIn("dissolve", x.stdout + x.stderr)

    def test_sai_ten_thi_bao(self):
        for cot, gia in (("fx", "khong_co:1"), ("kieu", "k:khong_co")):
            p = self.d / "sai2.csv"; p.write_text(f"track,file,in,out,start,chu,{cot}\nV1+A1,do.mp4,0,2,,,\nV2,,0,1,0,{'Chào' if cot == 'kieu' else ''},{gia}\n", "utf-8-sig")
            x = sp.run(["python", "-X", "utf8", vedit.__file__, "preview", str(p), str(self.d / "sai2.mp4"), "--fps", "30"], capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(x.returncode, 0); self.assertIn("khong_co", x.stdout + x.stderr)

    def test_chu_co_chu_nen_dung_cho_dung_luc(self):
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 2}, {"track": "V2", "in": 0, "out": ".5", "start": ".5", "chu": "Ổ khoá", "kieu": "co:20 vt:gg nen:hop maun:00ff00 don:100 bo:0 mau:00ff00"},
                      {"track": "V2", "in": 0, "out": ".5", "start": "1.5", "chu": "*Hai*\\ndòng", "kieu": "hoa:1 maut:0000ff co:20 vt:gg nen:hop maun:0000ff don:100 mau:0000ff"})
        self.gan(self.diem(r, 10, .5, .5), (192, 32, 32)); self.gan(self.diem(r, 20, .5, .5), (0, 255, 0), 20); self.gan(self.diem(r, 35, .5, .5), (192, 32, 32)); self.gan(self.diem(r, 50, .5, .5), (0, 0, 255), 20); self.gan(self.diem(r, 20, .05, .05), (192, 32, 32))

    def test_motion_graphic(self):
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 2}, {"track": "V2", "in": 0, "out": 1, "start": .5, "chu": "MƯA|dòng nhỏ", "kieu": "dh:toi_gian/cuoi_phim"}, {"track": "V3", "in": 0, "out": ".6", "start": 0, "chu": "|", "kieu": "dh:dien_anh/nhan_vat anh:lam.mp4#0.5 kv:1 kr:1"}, ten="mg.csv")
        self.gan(self.diem(r, 9, .9, .2), (32, 32, 192), 40); self.gan(self.diem(r, 30, .03, .5), (21, 19, 19), 14); self.gan(self.diem(r, 55, .5, .5), (192, 32, 32)); self.assertEqual(self.so_khung(r), 60)
        for kieu, loi in (("dh:toi_gian/khong_co", "khong_co"), ("dh:toi_gian/khung_anh anh:anh/mat.png", "khong thay anh")):
            p = self.d / "sai3.csv"; p.write_text(f"track,file,in,out,start,chu,kieu\nV1+A1,do.mp4,0,2,,,\nV2,,0,1,0,Chào,{kieu}\n", "utf-8-sig")
            x = sp.run(["python", "-X", "utf8", vedit.__file__, "preview", str(p), str(self.d / "sai3.mp4"), "--fps", "30"], capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(x.returncode, 0); self.assertIn(loi, x.stdout + x.stderr)

    def test_phu_de_tu_file(self):
        (self.d / "phu-de.srt").write_text("1\n00:00:00,200 --> 00:00:00,600\nMột câu\n\n2\n00:00:01,000 --> 00:00:01,400\nCâu hai\n", "utf-8")
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 2}, {"track": "V2", "in": 0, "out": 2, "start": 0, "chu": "@phu-de.srt", "kieu": "co:20 vt:gg nen:hop maun:00ff00 don:100 bo:0 mau:00ff00"})
        k = [self.diem(r, i, .5, .5)[1] > 200 for i in (3, 8, 15, 20, 32, 40, 45)]; self.assertEqual(k, [False, True, True, False, True, True, False])

    def test_lop_hieu_ung_phu_len_nhieu_canh(self):
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 1}, {"track": "V1+A1", "file": "lam.mp4", "in": 0, "out": 1}, {"track": "V2", "in": 0, "out": 1, "start": .5, "fx": "am_ban"})
        self.assertEqual(self.so_khung(r), 60); self.gan(self.diem(r, 5, .5, .5), (192, 32, 32)); self.gan(self.diem(r, 20, .5, .5), (63, 223, 223)); self.gan(self.diem(r, 40, .5, .5), (223, 223, 63)); self.gan(self.diem(r, 55, .5, .5), (32, 32, 192))

    def test_hoa_lop(self):
        r = self.phim({"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 2}, {"track": "V2", "file": "xam.mp4", "in": 0, "out": 1, "start": .5, "hinh": "hoa:nhan"})
        self.gan(self.diem(r, 5, .5, .5), (192, 32, 32)); self.gan(self.diem(r, 30, .5, .5), (96, 16, 16)); self.gan(self.diem(r, 55, .5, .5), (192, 32, 32))

    def test_mang_qua_phan_mem_khac_va_do_nhip(self):
        (self.d / "a.csv").write_text("track,file,in,out,start,fade,chuyen,chu,fx,kieu\nV1+A1,do.mp4,0,1.5,,,,,,\nV1+A1,lam.mp4,0.5,1.5,,10,gat_trai,,,\nV2,,0,1,0.2,,,Chào,,co:12\nV3,,0,1,0.2,,,,am_ban,\n", "utf-8-sig")
        with tempfile.TemporaryDirectory() as t:
            tr = vedit.load(self.d / "a.csv", Fraction(30), noi=Path(t), co=(320, 180)); self.assertEqual(sorted(tr), ["A1", "V1", "V2"]); c = tr["V2"][0]; self.assertTrue(c["p"].is_file()); self.assertEqual((c["at"], c["n"]), (6, 30)); self.assertTrue(c["note"].startswith("CHU"))
        self.assertEqual(sorted(vedit.load(self.d / "a.csv", Fraction(30))), ["A1", "V1"])

    def test_hieu_ung_sang_premiere_va_davinci(self):
        p = self.d / "nle.csv"
        with open(p, "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, COT, restval=""); w.writeheader(); w.writerows([
                {"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 1.5}, {"track": "V1+A1", "file": "lam.mp4", "in": .5, "out": 1.5, "fade": 10, "chuyen": "gat_trai"}, {"track": "V1+A1", "file": "do.mp4", "in": 0, "out": 1, "fx": "am_ban"},
                {"track": "V2", "file": "xam.mp4", "in": 0, "out": .5, "start": .2, "hinh": "hoa:nhan"}, {"track": "V3", "in": 0, "out": 1, "start": 2, "fx": "am_ban"}])
        for cho in ("premiere", "davinci"):
            x = sp.run(["python", "-X", "utf8", vedit.__file__, "build", str(p), str(self.d / f"{cho}.xml"), "--fps", "30", "--size", "320x180", "--name", "x", "--cho", cho, "--tieng", str(self.d / cho)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(x.returncode, 0, x.stdout[-800:] + x.stderr[-2500:])
        import opentimelineio as otio
        tl = otio.adapters.read_from_file(str(self.d / "premiere.otio")); V = {t.name: t for t in tl.video_tracks()}
        ds = lambda n: [(Path(c.media_reference.target_url).stem.split("_")[0], round(c.range_in_parent().start_time.value), round(c.duration().value), c.enabled) for c in V[n].find_clips()]
        self.assertEqual(ds("V1"), [("do", 0, 40, True), ("ChuyenCanh", 40, 10, True), ("lam", 50, 25, True), ("do", 75, 30, True)])
        self.assertEqual(ds("V2"), [("HieuUng", 6, 15, True)]); self.assertEqual(ds("V3"), [("HieuUng", 60, 30, True)])
        self.assertEqual(ds("V4"), [("xam", 6, 15, False), ("do", 75, 30, False)])
        c = {n: list(V[n].find_clips()) for n in V}; f = lambda x: x.media_reference.target_url; dau = lambda x: round(x.source_range.start_time.value)
        self.gan(self.diem(f(c["V1"][1]), 5, .05, .5), (192, 32, 32)); self.gan(self.diem(f(c["V1"][1]), 5, .95, .5), (32, 32, 192)); self.assertEqual(self.so_khung(f(c["V1"][1])), 10)
        self.gan(self.diem(f(c["V2"][0]), dau(c["V2"][0]) + 5, .5, .5), (96, 16, 16)); a = c["V3"][0]
        self.gan(self.diem(f(a), dau(a) + 5, .5, .5), (223, 223, 63)); self.gan(self.diem(f(a), dau(a) + 20, .5, .5), (192, 32, 32))
        self.assertEqual((self.d / "premiere.xml").read_text("utf-8").count("<enabled>FALSE</enabled>"), 2); self.assertEqual((self.d / "davinci.fcpxml").read_text("utf-8").count('enabled="0"'), 2)

        x = sp.run(["python", "-X", "utf8", vedit.__file__, "layers", str(p), str(self.d / "capcut"), "--fps", "30", "--size", "320x180"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(x.returncode, 0, x.stdout[-800:] + x.stderr[-2500:]); ten = {q.name[:2]: q for q in (self.d / "capcut").iterdir()}; self.assertEqual(sorted(ten), ["A1", "V1", "V2", "V3"])
        self.gan(self.diem(ten["V1"], 45, .95, .5), (32, 32, 192)); self.gan(self.diem(ten["V3"], 65, .5, .5), (223, 223, 63))

    def test_toc_vi_tri_co_xoay_con_sua_duoc(self):
        import xml.etree.ElementTree as ET
        ff("-f", "lavfi", "-i", "color=0x208020:s=180x320:r=30:d=2", "-pix_fmt", "yuv420p", self.d / "doc.mp4"); ff("-f", "lavfi", "-i", "sine=600:d=1", "-c:a", "libvorbis", self.d / "coi.ogg")
        p = self.d / "sua.csv"
        with open(p, "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, COT, restval=""); w.writeheader(); w.writerows([
                {"track": "V1+A1", "file": "do.mp4", "in": 0, "out": .5}, {"track": "V1+A1", "file": "do.mp4", "in": 0, "out": .5},
                {"track": "V1", "file": "do.mp4", "in": 0, "out": 1, "toc": 2}, {"track": "V1", "file": "doc.mp4", "in": 0, "out": .5, "hinh": "x:0.1 y:0.2 co:0.5 xoay:10"},
                {"track": "A2", "file": "coi.ogg", "in": 0, "out": .5, "start": 0}])
        for cho in ("premiere", "davinci"):
            x = sp.run(["python", "-X", "utf8", vedit.__file__, "build", str(p), str(self.d / f"s_{cho}.xml"), "--fps", "30", "--size", "320x180", "--name", "x", "--cho", cho], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(x.returncode, 0, x.stdout[-800:] + x.stderr[-2500:])
        ds = ET.parse(self.d / "s_premiere.xml").findall(".//sequence/media/video/track/clipitem")
        self.assertEqual([(c.findtext("name"), c.findtext("start"), c.findtext("end")) for c in ds], [("do.mp4", "0", "15"), ("do.mp4", "15", "30"), ("do.mp4", "30", "45"), ("doc.mp4", "45", "60")])
        self.assertEqual(len({c.get("id") for c in ds}), 4); self.assertEqual([[f.findtext("effect/name") for f in c.findall("filter")] for c in ds], [[], [], ["Time Remap"], ["Basic Motion"]])
        g = {q.findtext("parameterid"): q.find("value") for q in ds[3].iter("parameter")}
        self.assertAlmostEqual(float(g["scale"].text), 28.125, 3); self.assertEqual(float(g["rotation"].text), 10)
        self.assertAlmostEqual(float(g["center"].findtext("horiz")), .1 * 320 / 180, 4); self.assertAlmostEqual(float(g["center"].findtext("vert")), .2 * 180 / 320, 4)
        v = ds[3].find("file/media/video/samplecharacteristics"); self.assertEqual((v.findtext("width"), v.findtext("height")), ("180", "320"))  # thieu co hinh thi Premiere coi la 720x480 va dat lech
        r = ET.parse(self.d / "s_davinci.fcpxml"); ds = [c for c in r.iter() if c.tag in ("clip", "asset-clip") and c.get("lane") is None]
        self.assertEqual([c.tag for c in ds], ["clip", "clip", "asset-clip", "clip"]); self.assertEqual(len(ds[2].findall("timeMap/timept")), 2)
        a = ds[3].find("adjust-transform"); X, Y = map(float, a.get("position").split())
        self.assertAlmostEqual(X, 10 * (320 / 180) * 320 / 101.25, 2); self.assertAlmostEqual(Y, -20, 3); self.assertEqual(float(a.get("rotation")), -10)
        nguon = {q.get("id"): q for q in r.iter("asset")}; self.assertIsNone(nguon[ds[2].get("ref")].get("hasAudio"))  # clip doi toc do khong keo theo tieng goc
        for f in ("s_premiere.xml", "s_davinci.fcpxml"): self.assertNotIn(".ogg", (self.d / f).read_text("utf-8")); self.assertIn("coi.wav", (self.d / f).read_text("utf-8"))


if __name__ == "__main__": unittest.main()
