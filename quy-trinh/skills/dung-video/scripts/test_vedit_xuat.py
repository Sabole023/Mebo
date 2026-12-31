"""Âm lượng trong timeline XML, và xuất từng track thành một file."""
import json, math, re, subprocess, sys, tempfile, unittest
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

VEDIT = Path(__file__).with_name("vedit.py")
DAU = "track,file,in,out,start,fade,lut,gain,note,muc\n"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Xuat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Path(cls.enterClassContext(tempfile.TemporaryDirectory())).resolve()
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=6", "-f", "lavfi", "-i", "aevalsrc='0.05*sin(2*PI*300*t)|0.05*sin(2*PI*300*t)':s=48000:d=6", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", cls.g / "v.mp4")
        ff("-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*1000*t)|0.2*sin(2*PI*1000*t)':s=48000:d=9", cls.g / "n.wav")
        ff("-f", "lavfi", "-i", "color=red:s=320x180:r=30:d=2,format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", "4444", cls.g / "T01_chu.mov")

    def chay(self, *a):
        r = subprocess.run([sys.executable, str(VEDIT), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def build(self, dong, *them, v1="0,6"):
        (self.g / "p.csv").write_text(DAU + f"V1+A1,v.mp4,{v1},,,,,,\n" + dong, encoding="utf-8")
        self.ra = self.chay("build", self.g / "p.csv", self.g / "t", "--fps", 30, "--name", "t", *them)
        x = ET.parse(self.g / "t.xml")
        return x, [t.findall("clipitem") for t in x.findall(".//sequence/media/audio/track")[::2]]  # mỗi track tiếng ghi thành hai kênh

    def xuat(self, ten, *them):
        ra = self.g / ten; ra.unlink(missing_ok=True); self.chay("export", self.g / "x.csv", ra, "--fps", 30, "--size", "320x180", "--card", "khong", *them)
        d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-of", "json", "-show_streams", "-show_format", str(ra)], capture_output=True, text=True).stdout)
        return {s["codec_type"]: s for s in d["streams"]}, float(d["format"]["duration"]), ra

    def diem(self, f, giay):  # mau trung binh nua duoi khung o mot giay
        return list(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(giay), "-i", str(f), "-frames:v", "1", "-vf", "crop=iw:ih/3:0:ih*2/3,scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout)

    def to(self, f):
        e = subprocess.run(["ffmpeg", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8").stderr
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])

    def test_dinh_dang_khuc_va_bo_phu_de_bo_nhac(self):
        (self.g / "Sound/Music").mkdir(parents=True, exist_ok=True); ff("-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*1000*t)|0.2*sin(2*PI*1000*t)':s=48000:d=9", self.g / "Sound/Music/bai.wav")
        ff("-f", "lavfi", "-i", "color=black:s=320x180:r=30:d=6", "-f", "lavfi", "-i", "aevalsrc='0.05*sin(2*PI*300*t)|0.05*sin(2*PI*300*t)':s=48000:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", self.g / "den.mp4")
        (self.g / "x.csv").write_text("track,file,in,out,start,gain,chu,kieu\nV1+A1,den.mp4,0,6,,,,\nV2,,0,6,0,,MMMMMMMM,co:20 vt:dg ley:2 pd:1\nA2,Sound/Music/bai.wav,0,6,0,-6,,\n", encoding="utf-8")
        s, dai, f = self.xuat("a.mp4", "--aac", 192)
        self.assertEqual((s["video"]["codec_name"], s["video"]["pix_fmt"], s["audio"]["codec_name"], round(dai)), ("h264", "yuv420p", "aac", 6)); self.assertAlmostEqual(self.to(f), -14, delta=1)
        self.assertGreater(self.diem(f, 3)[0], 40)
        s, dai, f = self.xuat("b.mov", "--prores", "--bo-phu-de", "--tu", 1, "--den", 3.5)
        self.assertEqual((s["video"]["codec_name"], s["audio"]["codec_name"], round(dai, 1)), ("prores", "pcm_s24le", 2.5)); self.assertLess(self.diem(f, 1)[0], 8)
        co = self.to(self.xuat("c.wav", "--giu-tieng")[2]); s, dai, f = self.xuat("d.wav", "--giu-tieng", "--bo-nhac")
        self.assertEqual((list(s), s["audio"]["codec_name"], round(dai)), (["audio"], "pcm_s24le", 6)); self.assertLess(self.to(f), co - 3)
        self.assertEqual([x.name for x in self.g.glob(".xuat-*")], [])

    def moc(self, c):
        p = c.find("filter/effect/parameter")
        self.assertEqual((c.findtext("filter/effect/effectid"), p.findtext("parameterid")), ("audiolevels", "level"))
        return [(int(k.findtext("when")), 20 * math.log10(float(k.findtext("value")) or 1e-9)) for k in p.findall("keyframe")] or 20 * math.log10(float(p.findtext("value")))

    def test_muc_va_gain(self):
        _, t = self.build("A2,n.wav,1,7,0,,,-6,,2:0 2.5:-12 4:-12 4.5:0\n")
        self.assertAlmostEqual(self.moc(t[0][0]), 0, places=3)
        m = dict(self.moc(t[1][0]))
        for giay, db in ((2, -6), (2.5, -18), (4, -18), (4.5, -6)):  # đoạn lấy từ giây 1 của file nên mốc dời 30 frame
            self.assertAlmostEqual(m[round((giay + 1) * 30)], db, places=2)
        ds = sorted(m.items())
        self.assertLessEqual(max(abs(b[1] - a[1]) for a, b in zip(ds, ds[1:])), 3.4)  # làm tròn về khung hình nên hơn 3 dB một chút

    def test_giu_hai_kenh(self):
        ff("-f", "lavfi", "-i", "sine=d=3", "-ac", 1, self.g / "mono.wav")
        x, _ = self.build("A2,n.wav,0,2,0,,,-6,,\nA2,mono.wav,0,2,2,,,,,\n")
        t = x.findall(".//sequence/media/audio/track")
        self.assertEqual([(e.get("premiereTrackType"), e.get("currentExplodedTrackIndex"), e.get("totalExplodedTrackCount")) for e in t], [("Stereo", "0", "2"), ("Stereo", "1", "2")] * 2)
        self.assertEqual([[c.findtext("sourcetrack/trackindex") for c in e.findall("clipitem")] for e in t], [["1"], ["2"], ["1", "1"], ["2", "1"]])
        self.assertEqual({f.findtext("name"): f.findtext("media/audio/channelcount") for f in x.iter("file") if f.find("name") is not None}, {"v.mp4": "2", "n.wav": "2", "mono.wav": "1"})
        id_ = [c.get("id") for c in x.iter("clipitem")]
        self.assertEqual(len(id_), len(set(id_)))
        self.assertEqual({k.text for k in x.iter("linkclipref")} - set(id_), set())

    def test_davinci_fcpxml(self):
        ff("-f", "lavfi", "-i", "sine=d=3", "-ac", 1, self.g / "mono.wav")
        ff("-i", self.g / "v.mp4", "-c", "copy", "-timecode", "10:00:00:00", self.g / "tc.mov")
        self.build("V1+A1,tc.mov,1,5,,10,,,SC02,\nV2,T01_chu.mov,0,1,7,,,,CHU T01,\nA2,n.wav,1,7,0,30,,-6,,2:0 2.5:-12\nA3,mono.wav,0,2,8,,,-9,,\n", "--cho", "davinci", "--size", "1080x1920", v1="0,5")
        x = ET.parse(self.g / "t.fcpxml").getroot()
        giay = lambda e, k: float(Fraction(e.get(k)[:-1]))
        q = x.find(".//sequence"); f = x.find(f"resources/format[@id='{q.get('format')}']")
        self.assertEqual((f.get("width"), f.get("height"), f.get("frameDuration"), giay(q, "duration")), ("1080", "1920", "1/30s", 10))
        a = {e.get("name"): e for e in x.iter("asset")}
        self.assertEqual({k: e.get("audioChannels") for k, e in a.items()}, {"v.mp4": "2", "tc.mov": "2", "T01_chu.mov": None, "n.wav": "2", "mono.wav": "1"})
        self.assertEqual(giay(a["tc.mov"], "start"), 36000)
        spine = q.find("spine"); self.assertEqual([e.tag for e in spine], ["clip", "transition", "clip", "gap"])
        self.assertAlmostEqual(giay(spine[1], "offset") - giay(q, "tcStart"), 5 - 5 / 30, places=5)
        cho = {}
        for v in (spine[0], spine[2]):  # chỗ thật trên phim = chỗ của clip cha + khoảng lệch
            for c in v.findall("clip"): cho[c.get("name"), c.find("audio") is not None] = (giay(v, "offset") - giay(q, "tcStart") + giay(c, "offset") - giay(v, "start"), giay(c, "start"), giay(c, "duration"), c)
        self.assertEqual({k: v[:3] for k, v in cho.items()}, {("v.mp4", True): (0, 0, 5), ("n.wav", True): (0, 1, 6), ("tc.mov", True): (5, 36001, 4), ("T01_chu.mov", False): (7, 0, 1), ("mono.wav", True): (8, 0, 2)})
        self.assertAlmostEqual(float(cho["mono.wav", True][3].find("adjust-volume").get("amount")), -9, places=2)
        m = {round(giay(k, "time") - 1, 3): float(k.get("value")) for k in cho["n.wav", True][3].iter("keyframe")}
        for t, db in ((0, -100), (.5, -12), (1, -6), (2, -6), (2.5, -18), (6, -100)): self.assertAlmostEqual(m[t], db, delta=.1)
        self.assertEqual([e.get("value") for e in x.iter("marker")], ["CHU T01", "SC02"])

    def test_fade_va_gain_do(self):
        _, t = self.build("A2,n.wav,0,6,0,30,,=-20,,\n")
        m = dict(self.moc(t[1][0]))
        self.assertLess(m[0], -90); self.assertLess(m[180], -90)
        self.assertAlmostEqual(m[15], m[30] - 6.02, delta=.1)
        self.assertAlmostEqual(m[30], -20 + 17, delta=.3)  # sóng 0,2 trung bình -17 dB

    def test_qua_12_db_thi_xuat_san(self):
        x, t = self.build("A2,n.wav,1,4,2,,,15,,\n", "--tieng", self.g / "san")
        f = next(iter((self.g / "san").glob("*.wav")))
        self.assertIn(f.name, [e.findtext("name") for e in x.iter("file")])
        c = t[1][0]
        self.assertEqual((c.findtext("start"), c.findtext("in"), c.findtext("out")), ("60", "0", "90"))
        self.assertAlmostEqual(self.moc(c), 0, places=3)
        self.build("A2,n.wav,1,4,2,,,15,,\n")
        self.assertIn("CANH BAO", self.ra)

    def test_khung_hinh_theo_size(self):
        x, _ = self.build("", "--size", "1080x1920")
        c = x.find(".//sequence/media/video/format/samplecharacteristics")
        self.assertEqual((c.findtext("width"), c.findtext("height")), ("1080", "1920"))

    def test_layers(self):
        import numpy as np
        (self.g / "l.csv").write_text(DAU + "V1+A1,v.mp4,0,6,,,,,,\nV2,T01_chu.mov,0,1,2,,,,CHU T01,\nA2,n.wav,1,5,1,15,,-6,,2:0 2.5:-12\n", encoding="utf-8")
        self.chay("layers", self.g / "l.csv", self.g / "l", "--fps", 30, "--size", "320x180")
        self.chay("preview", self.g / "l.csv", self.g / "l.mp4", "--fps", 30, "--size", "320x180")
        ds = {p.name: p for p in (self.g / "l").iterdir()}
        self.assertEqual(sorted(ds), ["A1 Tiếng thật.wav", "A2 Nhạc.wav", "V1 Hình.mp4", "V2 Chữ.mov"])
        for p in ds.values():
            d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout
            self.assertAlmostEqual(float(d), 6, delta=.04, msg=p.name)

        def pcm(p):
            return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        a, b = pcm(ds["A1 Tiếng thật.wav"])[:47000] + pcm(ds["A2 Nhạc.wav"])[:47000], pcm(self.g / "l.mp4")[:47000]
        for t in (.5, 2, 3.2, 4, 5.5):
            r = [20 * np.log10(np.sqrt((x[int(t * 8000) - 400:int(t * 8000) + 400] ** 2).mean())) for x in (a, b)]
            self.assertAlmostEqual(*r, delta=1, msg=t)

        def trong(t):
            o = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(ds["V2 Chữ.mov"]), "-frames:v", "1", "-vf", "alphaextract,scale=1:1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
            return o[0]
        self.assertLess(trong(1), 5); self.assertGreater(trong(2.5), 250); self.assertLess(trong(3.5), 5)


if __name__ == "__main__":
    unittest.main()
