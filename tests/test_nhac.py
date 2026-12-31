import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from mebo import nhac
from mebo.nhac import LoiNhac


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def bai(i, **k):
    return {"ten": f"Bài {i}", "nguoi": "A", "nhom": "Hoài niệm", "hop": "Đoạn mở", "link": f"https://vi-du.example/{i}", **k}


class Nen(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.da = self.t / "da"
        self.d = self.da / nhac.THU_MUC
        self.d.mkdir(parents=True)

    def ghi(self, ten, d):
        (self.d / ten).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


class Them(Nen):
    @classmethod
    def setUpClass(cls):
        cls.kho = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        for i, (duoi, ma) in enumerate({"mp3": "libmp3lame", "wav": "pcm_s16le", "m4a": "aac", "aac": "aac", "flac": "flac", "ogg": "libvorbis"}.items()):
            ff("-f", "lavfi", "-i", f"sine={300 + i * 50}:d=2", "-ac", "2", "-c:a", ma, cls.kho / f"bài {duoi}.{duoi}")

    def test_du_cac_dang_va_ban_goc_con_nguyen(self):
        ds = sorted(self.kho.glob("*"))
        truoc = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in ds}
        r = nhac.them(self.da, [str(p) for p in ds])
        self.assertEqual((len(r["xong"]), r["loi"]), (6, []))
        self.assertEqual({p: (p.read_bytes(), p.stat().st_mtime_ns) for p in ds}, truoc)
        f = nhac.cac_file(self.da)
        self.assertEqual({x["file"] for x in f}, {f"Sound/Music/{p.name}" for p in ds})
        self.assertTrue(all(1.5 < x["dai"] < 3 for x in f), f)

    def test_tha_hai_lan_va_trung_ten(self):
        a = self.kho / "bài wav.wav"
        nhac.them(self.da, [str(a), str(a)])
        nhac.them(self.da, [str(a)])
        self.assertEqual(len(nhac.cac_file(self.da)), 1)
        (self.t / "khac").mkdir()
        b = self.t / "khac/bài wav.wav"
        ff("-f", "lavfi", "-i", "sine=900:d=3", b)
        self.assertEqual(nhac.them(self.da, [str(b)])["xong"], ["bài wav (2).wav"])
        self.assertEqual((self.da / "Sound/Music/bài wav.wav").read_bytes(), a.read_bytes())

    def test_file_hong_khong_chan_file_tot(self):
        (self.t / "rac.mp3").write_bytes(os.urandom(5000))
        (self.t / "la.exe").write_bytes(b"MZ")
        ff("-f", "lavfi", "-i", "color=s=64x64:d=1", self.t / "cam.mp4")
        (self.t / "cam.mp4").rename(self.t / "cam.m4a")  # có hình, không có tiếng
        r = nhac.them(self.da, [str(self.t / x) for x in ("rac.mp3", "la.exe", "cam.m4a", "khong-co.mp3")] + [str(self.kho / "bài mp3.mp3")])
        self.assertEqual(r["xong"], ["bài mp3.mp3"])
        self.assertEqual([x[0] for x in r["loi"]], ["rac.mp3", "la.exe", "cam.m4a", "khong-co.mp3"])
        self.assertEqual([p.name for p in (self.da / "Sound/Music").iterdir()], ["bài mp3.mp3"])

    def test_nhac_ghi_trong_brief(self):
        a = self.kho / "bài mp3.mp3"
        self.assertEqual(nhac.trong_brief(f'nhẹ nhàng thôi\n"{a}"'), [str(a)])
        self.assertEqual(len(nhac.trong_brief(str(self.kho))), 6)
        self.assertEqual(nhac.trong_brief("de_xuat"), [])
        self.assertEqual(nhac.trong_brief(None), [])

    def test_khong_tinh_file_phu(self):
        for x in ("Duoi", "Cat"):
            (self.da / "Sound/Music" / x).mkdir(parents=True)
            (self.da / "Sound/Music" / x / "a.wav").write_bytes((self.kho / "bài wav.wav").read_bytes())
        self.assertEqual(nhac.cac_file(self.da), [])


class Kiem(Nen):
    def setUp(self):
        super().setUp()
        self.ghi("cam-xuc.json", {"dai": 60, "dinh": 40, "chuong": [], "doan": [{"tu": 0, "den": 60, "ten": "Mở", "cam_giac": "vui", "muc": 2}]})

    def sai(self, buoc="goi_y", tm=False):
        with self.assertRaises(LoiNhac) as e:
            nhac.kiem(self.da, buoc, tm)
        return str(e.exception)

    def test_goi_y(self):
        self.ghi("goi-y.json", {"bai": [bai(i) for i in range(19)]})
        self.assertIn("19", self.sai())
        self.ghi("goi-y.json", {"bai": [bai(i) for i in range(19)] + [bai(3, link="https://vi-du.example/khac")]})
        self.assertIn("19", self.sai())
        self.ghi("goi-y.json", {"bai": [bai(i) for i in range(19)] + [bai(20, link="http://a.b")]})
        self.assertIn("19", self.sai())
        self.ghi("goi-y.json", {"bai": [bai(i) for i in range(20)]})
        nhac.kiem(self.da, "goi_y", False)
        self.assertIn("giấy phép", self.sai(tm=True))
        self.ghi("goi-y.json", {"bai": [bai(i, giay_phep="CC BY") for i in range(20)]})
        nhac.kiem(self.da, "goi_y", True)
        self.ghi("cam-xuc.json", {"doan": []})
        self.assertIn("cảm xúc", self.sai())

    def test_nghe(self):
        self.sai("nghe")
        pa = [{"id": i, "ten": i, "dat": [{"file": "Sound/Music/x.mp3", "vao": 0, "ra": 5, "luc": 0}]} for i in "abc"]
        self.ghi("phuong-an.json", {"phuong_an": pa})
        self.assertIn("nghe thử", self.sai("nghe"))
        v = self.da / nhac.NGHE
        v.mkdir(parents=True)
        for i in "abc":
            (v / f"{i}.mp4").write_bytes(b"x")
        nhac.kiem(self.da, "nghe", False)
        cu = time.time() - 60
        os.utime(v / "b.mp4", (cu, cu))
        self.sai("nghe")
        for hong in (pa[:2], [pa[0], pa[0], pa[1]], [{**pa[0], "id": "../x"}, *pa[1:]]):
            self.ghi("phuong-an.json", {"phuong_an": hong})
            self.sai("nghe")


class Doc(Nen):
    def test_rong_va_hong(self):
        self.assertEqual(nhac.doc(self.da), {"cam_xuc": None, "goi_y": [], "file": [], "gan": {}, "phuong_an": []})
        for x in ("cam-xuc.json", "goi-y.json", "phuong-an.json", "link-hong.json", "duong.json", "do.json"):
            for rac in ("{", "[]", '{"bai": 3, "phuong_an": {"a": 1}, "doan": [1], "dai": "x"}', "null"):
                (self.d / x).write_text(rac, encoding="utf-8")
                nhac.doc(self.da)

    def test_day_du(self):
        self.ghi("cam-xuc.json", {"dai": 60, "dinh": 40, "chuong": [30], "doan": [{"tu": 0, "den": 60, "ten": "Mở", "cam_giac": "vui", "muc": 9}]})
        self.ghi("goi-y.json", {"bai": [bai(1), bai(2), bai(3, link="javascript:1")]})
        self.ghi("link-hong.json", ["https://vi-du.example/2"])
        self.ghi("phuong-an.json", {"phuong_an": [{"id": "a", "ten": "Êm", "ghi": "g", "dat": [{"file": "Sound/Music/x y.mp3", "vao": 0, "ra": 5, "luc": 0}]}]})
        self.ghi("duong.json", {"a": [-30, -20.5]})
        self.ghi("do.json", {"Sound/Music/x y.mp3": {"phang": True}})
        (self.da / nhac.NGHE).mkdir(parents=True)
        (self.da / nhac.NGHE / "a.mp4").write_bytes(b"x")
        d = nhac.doc(self.da)
        self.assertEqual(d["cam_xuc"]["doan"][0]["muc"], 5)
        self.assertEqual([x["link"] for x in d["goi_y"]], ["https://vi-du.example/1", "", ""])
        self.assertEqual(d["phuong_an"], [{"id": "a", "ten": "Êm", "ghi": "g", "bai": ["x y"], "deu": ["x y"], "video": "Export/Preview/nhac/a.mp4", "duong": [-30.0, -20.5]}])


class Link(unittest.TestCase):
    def thu(self, ds, ma):
        goi = []

        def mo(u):
            goi.append(u)
            if isinstance(ma, Exception):
                raise ma
            return ma
        return nhac.kiem_link(ds, mo), goi

    def test_link_chuyen_huong_cua_google(self):
        """Gemini chỉ thấy link chuyển hướng, nên app đổi ra trang thật rồi mới kiểm."""
        G = "https://vertexaisearch.cloud.google.com/grounding-api-redirect/"
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / nhac.THU_MUC / "goi-y.json"
            f.parent.mkdir(parents=True)
            ds = [G + "A", G + "B", G + "C", "https://youtu.be/z"]
            f.write_text(json.dumps({"bai": [{"ten": str(i), "link": u} for i, u in enumerate(ds)]}), encoding="utf-8")
            hoi = []

            def mo(u):
                hoi.append(u)
                if u.endswith("C"):
                    raise OSError
                return {"A": "https://www.youtube.com/watch?v=1", "B": "http://la.example/x"}[u[-1]]
            nhac.giai_link(Path(t), mo)
            self.assertEqual([b["link"] for b in json.loads(f.read_text(encoding="utf-8"))["bai"]], ["https://www.youtube.com/watch?v=1", "", "", "https://youtu.be/z"])
            self.assertEqual(sorted(hoi), ds[:3])  # link thường không bị đụng tới
            nhac.giai_link(Path(t) / "khong_co", mo)

    def test_khong_goi_trang_la(self):
        la = ["http://127.0.0.1/a", "http://192.168.1.1", "https://la.example/x", "http://youtube.com/watch?v=1", "https://youtube.com" + "@la.example/", "https://youtube.com.la.example/",
              "https://youtube.com:8443/x", "file:///c:/a", "https://[", ""]
        self.assertEqual(self.thu(la, 404), (set(), []))

    def test_youtube(self):
        u = "https://www.youtube.com/watch?v=abc"
        hong, goi = self.thu([u], 404)
        self.assertEqual(hong, {u})
        self.assertTrue(goi[0].startswith("https://www.youtube.com/oembed?"))
        for ma in (200, 401, 403, 429, 500):
            self.assertEqual(self.thu([u], ma)[0], set())

    def test_mat_mang(self):
        self.assertEqual(self.thu(["https://open.spotify.com/track/1", "https://youtu.be/x"], OSError())[0], set())


if __name__ == "__main__":
    unittest.main()
