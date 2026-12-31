import json
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from mebo import xuatphim as x

V = "Export/Preview/Edit_001.mp4"
PHIM = {"plan": "plan_Edit_001.csv", "w": 1920, "h": 1080, "fps": "30/1", "dai": 60, "net": 2160, "tieng": True, "co_nhac": True, "co_phu_de": True, "thieu": []}


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class ThongSo(unittest.TestCase):
    def test_hop_le(self):
        self.assertEqual(x.hop_le({"dang": "h265", "la": 1})["dang"], "h265")
        for sai in ({"dang": "avi"}, {"canh": 5000}, {"fps": "61"}, {"mbps": 900}, {"mbps": "8"}, {"tu": 5, "den": 5}, {"tu": -1}, {"lufs": 0}, {"aac": 64}, {"phu_de": "x"}, {"den": float("nan")}):
            with self.assertRaises(x.LoiXuatPhim, msg=sai):
                x.hop_le(sai)
        for ma, (_, d) in x.MAU.items():
            self.assertTrue(x.hop_le(d), ma)

    def test_ten(self):
        self.assertEqual(x.ten_sach(' Kỷ niệm: "Huế"?. '), "Kỷ niệm Huế")
        for sai in ("", "???", "con", "NUL.mp4", ".."):
            with self.assertRaises(x.LoiXuatPhim, msg=sai):
                x.ten_sach(sai)

    def test_khung_theo_phim(self):
        self.assertEqual(x.co_khung(PHIM, 1080), (1920, 1080))
        self.assertEqual(x.co_khung({**PHIM, "w": 1080, "h": 1920}, 2160), (2160, 3840))
        self.assertEqual(x.co_khung(PHIM, 0), (3840, 2160))
        self.assertEqual(x.co_khung({**PHIM, "net": 360}, 0), (1920, 1080))

    def test_uoc_dung_luong(self):
        u = lambda **k: x.uoc_mb(x.hop_le(k), PHIM)
        self.assertTrue(110 < u() < 130, u())
        self.assertLess(u(tu=0, den=10), u() / 4)
        self.assertGreater(u(dang="prores"), u() * 10)
        self.assertLess(u(dang="wav"), 20)


class Hang(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mau = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=4", "-f", "lavfi", "-i", "aevalsrc=0.05*sin(2*PI*300*t):d=4:s=48000", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", cls.mau / "v.mp4")
        ff("-f", "lavfi", "-i", "sine=f=800:d=6", cls.mau / "n.wav")

    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve() / "001_Huế vui"
        for a, b in (("v.mp4", "Video raw/C01.mp4"), ("n.wav", "Sound/Music/bài.wav"), ("v.mp4", V)):
            (self.da / b).parent.mkdir(parents=True, exist_ok=True)
            (self.da / b).write_bytes((self.mau / a).read_bytes())
        self.docs = self.da / "Project/Docs"
        self.docs.mkdir(parents=True)
        (self.docs / "phu-de.srt").write_text("1\n00:00:00,500 --> 00:00:01,500\nXin chào\n\n2\n00:00:02,000 --> 00:00:03,500\nHẹn gặp lại\n", encoding="utf-8")
        self.plan = self.docs / "plan_Edit_001.csv"
        self.plan.write_text("track,file,in,out,start,gain,chu,kieu\nV1+A1,../../Video raw/C01.mp4,0,4,,,,\nV2,,0,4,0,,@phu-de.srt,pd:1\nA2,../../Sound/Music/bài.wav,0,4,0,-10,,\n", encoding="utf-8")
        self.h = x.HangCho()
        self.addCleanup(self.h.tat)

    def cho(self, h=None, giay=60):
        h, het = h or self.h, time.time() + giay
        while h.ban() and time.time() < het:
            time.sleep(.02)
        return h.hien()

    def sot(self):
        return [p.name for p in self.da.rglob(".*xuat-*")]

    def test_xuat_that(self):
        self.h.them(self.da, V, {"canh": 720, "ban_khong_nhac": True, "phu_de": "ca_hai", "nen": "khong"}, "Huế_v01")
        ds = self.cho()
        self.assertEqual([(d["tt"], d["loi"], Path(d["file"]).name) for d in ds], [("xong", "", "Huế_v01.mp4"), ("xong", "", "Huế_v01_khong-nhac.mp4")])
        s = x.soi(Path(ds[0]["file"]))
        self.assertEqual((s["w"], s["h"], round(s["dai"])), (1280, 720, 4))
        self.assertEqual(sorted(p.name for p in (self.da / "Export/Final").iterdir()), ["Huế_v01.mp4", "Huế_v01.srt", "Huế_v01_khong-nhac.mp4"])
        self.assertIn("Hẹn gặp lại", (self.da / "Export/Final/Huế_v01.srt").read_text("utf-8-sig"))
        self.assertEqual((self.sot(), [y["nang"] for y in ds[0]["qc"] if y["nang"]]), ([], []))
        self.assertEqual(len(x.da_xuat(self.da)), 2)
        (self.da / "Export/Final/Cũ.mp4").write_bytes(b"x")  # bản AI xuất trước đây vẫn nằm trong danh sách
        self.assertEqual([Path(d["file"]).name for d in x.da_xuat(self.da)][-1], "Cũ.mp4")
        self.assertNotIn("_du_an", json.dumps(ds))

    def test_xuat_mot_khuc_ra_noi_khac(self):
        noi = self.da.parent / "nơi khác"
        self.h.them(self.da, V, {"dang": "wav", "tu": 1, "den": 2.5}, "tiếng", str(noi))
        self.h.them(self.da, V, {"canh": 720, "phu_de": "srt", "tu": 1, "den": 3, "nen": "khong"}, "khúc", str(noi))
        self.assertEqual([(d["tt"], d["loi"]) for d in self.cho()], [("xong", "")] * 2)
        self.assertAlmostEqual(x.soi(noi / "tiếng.wav")["dai"], 1.5, delta=.05)
        self.assertIn("00:00:00,000 --> 00:00:00,500\nXin chào", (noi / "khúc.srt").read_text("utf-8-sig"))
        self.assertEqual(x.mac_dinh(self.da, V, "a", [])["folder"], str(noi))

    def gia(self, lam=None):
        """Máy xuất giả: tạo file bằng cách chép bản xem thử, hoặc làm việc khác."""
        self.lenh = []

        def chay(lenh, huy, nhip):
            self.lenh.append(lenh)
            if lenh[0] == "export":
                nhip()
                if lam:
                    lam(lenh, huy)
                Path(lenh[2]).write_bytes((self.mau / "v.mp4").read_bytes())
            return ""
        self.h = x.HangCho(chay=chay)
        self.addCleanup(self.h.tat)
        return self.h

    def test_sua_phim_khi_dang_cho_thi_ban_xuat_van_la_ban_cu(self):
        thay = []
        den = threading.Event()
        h = self.gia(lambda lenh, huy: (den.wait(10), thay.append(Path(lenh[1]).read_text("utf-8"))))
        h.them(self.da, V, {}, "a")
        self.plan.write_text("track,file\n", encoding="utf-8")
        (self.docs / "phu-de.srt").write_text("khac", encoding="utf-8")
        den.set()
        self.assertEqual(self.cho(h)[0]["tt"], "xong")
        self.assertIn("C01.mp4", thay[0])
        self.assertNotIn("@phu-de.srt", thay[0])

    def test_doi_fps_khong_lech_nhip(self):
        """0,25 giây là 8 khung ở 30 fps mà chỉ 6 khung ở 24 fps: tính lại từng cảnh thì 20 cảnh lệch nhạc 1/3 giây."""
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=5.3333", "-f", "lavfi", "-i", "sine=f=300:d=5.3333", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-y", self.da / V)
        self.plan.write_text("track,file,in,out\n" + "V1+A1,../../Video raw/C01.mp4,1,1.25\n" * 20, encoding="utf-8")
        self.h.them(self.da, V, {"canh": 720, "fps": "24", "nen": "khong"}, "24")
        d, = self.cho()
        self.assertEqual((d["tt"], d["loi"]), ("xong", ""))
        s = x.soi(Path(d["file"]))
        self.assertEqual(float(x.Fraction(s["fps"])), 24)
        self.assertAlmostEqual(s["dai"], 5.333, delta=.06)

    def test_khong_ghi_de(self):
        h = self.gia()
        for ten in ("phim_v01", "phim_v01", "phim", "phim"):
            h.them(self.da, V, {}, ten)
        self.assertEqual([Path(d["file"]).name for d in self.cho(h)], ["phim_v01.mp4", "phim_v02.mp4", "phim.mp4", "phim_v03.mp4"])

    def test_huy(self):
        vao = threading.Event()

        def lam(lenh, huy):
            vao.set()
            while not huy():
                time.sleep(.01)
            raise x.LoiXuatPhim("Đã hủy")
        h = self.gia(lam)
        a, b = h.them(self.da, V, {}, "a")[0], h.them(self.da, V, {}, "b")[0]
        self.assertTrue(vao.wait(10))
        h.huy(b)
        h.huy(a)
        self.assertEqual([(d["tt"], d["loi"]) for d in self.cho(h)], [("huy", "")] * 2)
        self.assertEqual((self.sot(), list((self.da / "Export/Final").iterdir())), ([], []))

    def test_mot_ban_hong_thi_ban_sau_van_chay(self):
        def lam(lenh, huy):
            if lenh[2].stem == "a":
                raise OSError(28, "No space left on device")
        h = self.gia(lam)
        h.them(self.da, V, {}, "a")
        h.them(self.da, V, {}, "b")
        self.assertEqual([(d["tt"], d["loi"]) for d in self.cho(h)], [("loi", "Ổ đĩa đầy hoặc bị rút ra giữa chừng"), ("xong", "")])
        self.assertEqual(self.sot(), [])

    def test_bao_som(self):
        with mock.patch("mebo.xuatphim.shutil.disk_usage", return_value=mock.Mock(free=1000)), self.assertRaisesRegex(x.LoiXuatPhim, "Ổ này còn"):
            self.h.them(self.da, V, {}, "a")
        with self.assertRaisesRegex(x.LoiXuatPhim, "nằm ngoài"):
            self.h.them(self.da, V, {"tu": 100, "den": 200}, "a")
        (self.da / "Video raw/C01.mp4").unlink()
        with self.assertRaisesRegex(x.LoiXuatPhim, "C01.mp4"):
            self.h.them(self.da, V, {}, "a")
        self.assertEqual((self.h.hien(), self.sot()), ([], []))

    def test_phim_khong_tieng_khong_nhac(self):
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=2", "-pix_fmt", "yuv420p", self.da / "Video raw/cam.mp4")
        (self.da / V).write_bytes((self.da / "Video raw/cam.mp4").read_bytes())
        self.plan.write_text("track,file,in,out\nV1,../../Video raw/cam.mp4,0,2\n", encoding="utf-8")
        with self.assertRaisesRegex(x.LoiXuatPhim, "không có tiếng"):
            self.h.them(self.da, V, {"dang": "wav"}, "a")
        self.assertEqual(len(self.h.them(self.da, V, {"canh": 720, "ban_khong_nhac": True, "phu_de": "srt", "nen": "khong"}, "a")), 1)
        d = self.cho()[0]
        self.assertEqual((d["tt"], d["loi"], [y["chu"] for y in d["qc"] if y["nang"]]), ("xong", "", []))
        self.assertEqual([p.name for p in (self.da / "Export/Final").iterdir()], ["a.mp4"])

    def test_don_ban_chup_sot(self):
        (self.docs / ".xuat-abc.csv").write_text("x", encoding="utf-8")
        x.don(self.da)
        self.assertEqual((self.sot(), self.plan.exists()), ([], True))

    def test_nho_hong_thi_dung_mac_dinh(self):
        f = self.da / x.F_NHO
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('{"ts": {"dang": "avi"}, "folder": "Z:/khong"}', encoding="utf-8")
        d = x.mac_dinh(self.da, V, "a", [{"ten": "Của tôi", "ts": x.GOC}])
        self.assertEqual((d["ts"], d["folder"], d["mau"][-1]["ten"]), (x.GOC, "", "Của tôi"))


if __name__ == "__main__":
    unittest.main()
