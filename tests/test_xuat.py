import csv
import os
import re
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import unquote
from xml.etree import ElementTree as ET

from mebo import hocfx, phong, xuat

COT = ["track", "file", "in", "out", "start", "fade", "lut", "gain", "note", "muc"]
V = "Export/Preview/Edit_002.mp4"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Xuat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mau = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        ff("-f", "lavfi", "-i", "testsrc2=s=180x320:r=30:d=3", "-f", "lavfi", "-i", "sine=d=3", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", cls.mau / "v.mp4")
        ff("-f", "lavfi", "-i", "sine=f=800:d=5", cls.mau / "n.wav")
        ff("-f", "lavfi", "-i", "color=red:s=180x320:r=30:d=1,format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", "4444", cls.mau / "t.mov")

    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.da = self.t / "001_Hue"
        self.tv = self.t / "thư viện"
        self.dat("v.mp4", self.da / "Video raw/A/C01.mp4")
        self.dat("v.mp4", self.da / "Video raw/B/C01.mp4", b"khac")
        self.dat("t.mov", self.da / "Project/Titles/T01_Ten.mov")
        self.dat("n.wav", self.tv / "Bài cũ.wav")
        self.dat("n.wav", self.tv / "vút.wav")
        (self.da / "Project/Docs").mkdir(parents=True)
        (self.da / "Project/Docs/ấm.cube").write_text("LUT_3D_SIZE 2\n" + "".join(f"{r} {g} {b}\n" for b in (0, 1) for g in (0, 1) for r in (0, 1)), encoding="utf-8")
        self.dat("v.mp4", self.da / V)
        self.dong = [["V1+A1", "../../Video raw/A/C01.mp4", 0, 1, "", "", "ấm.cube", "", "SC01 mở", ""],
                     ["V1+A1", "../../Video raw/B/C01.mp4", 0, 1, "", "", "", "", "SC02", ""],
                     ["V1+A1", "../../Video raw/A/C01.mp4", 1, 2, "", "", "", "", "SC03", ""],
                     ["V2", "../Titles/T01_Ten.mov", 0, 1, 0, "", "", "", "CHU T01", ""],
                     ["A2", self.tv / "Bài cũ.wav", 1, 4, 0, "", "", -6, "Nhạc", "1:0 1.5:-9"],
                     ["A3", self.tv / "vút.wav", 0, 1, 1, "", "", 0, "Vút", ""]]
        self.ghi()

    def dat(self, tu, den, them=b""):
        den.parent.mkdir(parents=True, exist_ok=True)
        den.write_bytes((self.mau / tu).read_bytes() + them)

    def ghi(self):
        p = self.da / "Project/Docs/plan_Edit_002.csv"
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([COT, *self.dong])

    def chay(self, pm="Premiere", **k):
        return xuat.xuat(self.da, k.pop("video", V), pm, k.pop("dich", None), k.pop("ten", "Huế: ngày về?"), **k)

    def ds(self, d):
        return sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file())

    def khong_rac(self):
        self.assertEqual([p.name for p in (self.da / "Export").rglob("*") if "dang-xuat" in p.name], [])

    def test_do(self):
        d = xuat.do(self.da, V)
        self.assertEqual((d["so_file"], d["du_cho"], d["co_mau"], d["thieu"]), (7, True, True, []))  # 5 file dựng, 1 LUT, 1 bản xem thử
        self.assertEqual(Path(d["dich"]), self.da / "Export/Project")
        self.assertFalse((self.da / "Export/Project").exists())

    def test_folder_va_timeline(self):
        truoc = {p: (p.stat().st_mtime_ns, p.read_bytes()) for g in (self.da / "Video raw", self.tv) for p in g.rglob("*") if p.is_file()}
        d = self.chay()
        self.assertEqual(d, self.da / "Export/Project/Huế ngày về_Edit_002_Premiere")
        self.assertEqual(self.ds(d), sorted(["01 Hình/C01.mp4", "01 Hình/C01 (2).mp4", "02 Chữ/T01_Ten.mov", "04 Nhạc/Bài cũ.wav", "05 Hiệu ứng/vút.wav",
                                             "06 Màu/ấm.cube", "06 Màu/Màu cho từng đoạn.csv", "Mở file này.xml", "Xem thử.mp4"]))
        x = ET.parse(d / "Mở file này.xml")
        u = [Path(unquote(e.text[len("file://localhost/"):])) for e in x.iter("pathurl")]
        self.assertEqual(len(u), 5)
        self.assertTrue(all(p.is_file() and p.is_relative_to(d) for p in u), u)
        c = x.find(".//sequence/media/video/format/samplecharacteristics")
        self.assertEqual((c.findtext("width"), c.findtext("height")), ("180", "320"))
        self.assertEqual(len(x.findall(".//effectid")), 10)  # 3 đoạn tiếng thật, nhạc, hiệu ứng, mỗi đoạn hai kênh
        self.assertIn("ấm.cube", (d / "06 Màu/Màu cho từng đoạn.csv").read_text(encoding="utf-8-sig"))
        self.assertEqual({p: (p.stat().st_mtime_ns, p.read_bytes()) for p in truoc}, truoc)
        self.khong_rac()

    def test_chu_phu_de_hieu_ung_di_theo(self):
        docs = self.da / "Project/Docs"
        (docs / "phu-de.srt").write_text("1\n00:00:00,200 --> 00:00:00,800\nMột câu\n", encoding="utf-8")
        phong.ghi(self.da, phong.tat_ca())
        ct = "return tr(u)?mix(A(u),B(u),p):vec4(0.,0.,0.,1.);"
        k = hocfx.Kho(None, self.t / "rieng.json")
        k.nhan(x := hocfx.doc_loi('{"ten": "Riêng", "ct": "%s"}' % ct, "n", ""))
        k.ghi_du_an(self.da)
        cot = COT + ["fx", "chuyen", "chu", "kieu", "hinh"]
        dong = [["V1+A1", "../../Video raw/A/C01.mp4", 0, 1, *[""] * 6], ["V1+A1", "../../Video raw/B/C01.mp4", 1, 2, "", 8, *[""] * 4, "", x["ma"]],
                ["V2", "", 0, 1, .5, *[""] * 5, "", "", "Chào", "k:tieu_de"], ["V3", "", 0, 2, 0, *[""] * 5, "", "", "@phu-de.srt", "k:pd_gon pd:1"], ["V4", "", 0, 1, .5, *[""] * 5, "am_ban"],
                ["V5", "", 0, 1, 0, *[""] * 5, "", "", "Bữa cơm", "dh:hoai_co/khung_anh nhan:ff0000 anh:../../Video%20raw/A/C01.mp4#1"]]  # ảnh của đồ họa tính từ Project/Docs, khi xuất kế hoạch nằm chỗ khác
        with open(docs / "plan_Edit_002.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([cot, *dong])
        (self.t / "chỗ khác").mkdir()
        d = self.chay(dich=str(self.t / "chỗ khác"))
        x = ET.parse(d / "Mở file này.xml")
        ten = [[Path(unquote(u.text)).stem.split("_")[0] for u in t.iter("pathurl")] for t in x.findall(".//sequence/media/video/track")]
        self.assertEqual([len(t.findall("clipitem")) for t in x.findall(".//sequence/media/video/track")][:5], [3, 1, 1, 1, 1], ten)
        tep = self.ds(d)
        self.assertFalse([t for t in tep if t.endswith((".png", ".srt", ".json"))], tep)
        self.assertTrue(all(Path(unquote(u.text[len("file://localhost/"):])).is_file() for u in x.iter("pathurl")))

    def test_xuat_lai_khong_ghi_de(self):
        a, b = self.chay("DaVinci"), self.chay("DaVinci")
        self.assertEqual([p.name for p in a.glob("Mở file này*")], ["Mở file này.fcpxml"])  # file số màu tạm không lọt vào folder xuất
        self.assertEqual((a.name[-7:], b.name[-11:]), ("DaVinci", "DaVinci (2)"))

    def test_mau_cho_davinci(self):
        n = 17
        for ten, no in (("nhạt.cube", .6), ("giữ.cube", 1)):
            with open(self.da / "Project/Docs" / ten, "w", encoding="utf-8") as f:
                f.write(f"LUT_3D_SIZE {n}\n")
                for i in range(n ** 3):
                    m = [i % n / 16, i // n % n / 16, i // n // n / 16]
                    y = .2126 * m[0] + .7152 * m[1] + .0722 * m[2]
                    f.write(" ".join(f"{(y + (c - y) * no) * .9:.6f}" for c in m) + "\n")
        self.dong[0][6], self.dong[1][6], self.dong[2][6] = "nhạt.cube", "giữ.cube", "ấm.cube"
        self.ghi()
        d = self.chay("DaVinci")
        with open(d / "06 Màu/Màu cho từng đoạn.csv", encoding="utf-8-sig") as f:
            ds = {x["LUT"]: (x["Saturation"], x["Việc cần làm trong DaVinci"]) for x in csv.DictReader(f)}
        self.assertEqual(ds["nhạt.cube"], ("30", "Đã có màu trong timeline. Gõ Saturation 30 ở trang Color"))
        self.assertEqual(ds["giữ.cube"], ("50", "Đã có màu trong timeline"))
        self.assertEqual(ds["ấm.cube"], ("", "Áp LUT này bằng tay ở trang Color"))
        x = ET.parse(d / "Mở file này.fcpxml")
        self.assertEqual([c.get("slope").split()[0] for c in x.iter("info-asc-cdl")], ["0.900000"] * 2)

    def test_capcut(self):
        d = self.chay("CapCut")
        ten = self.ds(d)
        self.assertEqual([x for x in ten if x.startswith("00")], [f"00 Kéo vào CapCut/{x}" for x in ("A1 Tiếng thật.wav", "A2 Nhạc.wav", "A3 Hiệu ứng.wav", "V1 Hình.mp4", "V2 Chữ.mov")])
        self.assertNotIn("Mở file này.xml", ten)
        self.assertIn("01 Hình/C01.mp4", ten)

    def test_clip_doi_toc_do_va_anh_di_kem_du(self):
        ff("-f", "lavfi", "-i", "color=blue:s=64x64", "-frames:v", 1, self.da / "Video raw/A/anh.png")
        self.dong = [[*d, "", ""] for d in self.dong] + [["V3", "../../Video raw/A/anh.png", 0, 1, 1, "", "", "", "Ảnh", "", "", "co:0.5@0~em>0.8@1~em x:0.2"]]
        self.dong[0][-2] = 2
        with open(self.da / "Project/Docs/plan_Edit_002.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([[*COT, "toc", "hinh"], *self.dong])
        for pm, duoi in (("Premiere", ".xml"), ("DaVinci", ".fcpxml")):
            with self.subTest(pm=pm):
                kq = self.chay(pm)
                d = Path(kq["folder"] if isinstance(kq, dict) else kq)
                san = [x for x in self.ds(d) if "_" in x and x.rsplit("_", 1)[-1].split(".")[0].isalnum() and len(x.rsplit("_", 1)[-1].split(".")[0]) == 20]
                self.assertEqual(sorted(x[-4:] for x in san), [".mov", ".wav"])  # anh co chuyen dong va tieng doi toc do; hinh doi toc do giu file goc
                chu = unquote(next(d.glob("*" + duoi)).read_text("utf-8"))
                for x in san:
                    self.assertIn(Path(x).name, chu)
                self.assertNotIn("dang-xuat", chu); self.assertIn("timeremap" if pm == "Premiere" else "<timeMap", chu)

    def test_can_tang_qua_nhieu_thi_co_file_chinh_san(self):
        self.dong[4][7] = 15
        self.ghi()
        d = self.chay()
        self.assertEqual(len(list((d / "04 Nhạc").iterdir())), 1)
        self.assertEqual(len(list((d / "07 Đã làm sẵn").glob("*.wav"))), 1)

    def test_thieu_file_thi_dung(self):
        (self.tv / "vút.wav").unlink()
        self.assertEqual(xuat.do(self.da, V)["thieu"], ["vút.wav"])
        with self.assertRaisesRegex(xuat.LoiXuat, "vút.wav"):
            self.chay()
        self.assertFalse((self.da / "Export/Project").exists())

    def test_khong_ro_ke_hoach(self):
        self.dat("v.mp4", self.da / "Export/Preview/Edit_009.mp4")
        for f in (lambda v: xuat.do(self.da, v), lambda v: self.chay(video=v)):
            with self.assertRaisesRegex(xuat.LoiXuat, "kế hoạch dựng"):
                f("Export/Preview/Edit_009.mp4")

    def test_ke_hoach_hong_thi_noi_ro(self):
        self.dong[0][3] = 99
        self.ghi()
        with self.assertRaisesRegex(xuat.LoiXuat, "(?i)không dựng được"):
            self.chay()
        self.khong_rac()

    def test_noi_luu(self):
        ngoai = self.t / "Ổ khác"
        ngoai.mkdir()
        self.assertEqual(self.chay(dich=str(ngoai)).parent, ngoai)
        for x in (self.da / "Video raw", self.t / "khong co"):
            with self.assertRaises(xuat.LoiXuat):
                self.chay(dich=str(x))

    def test_het_cho(self):
        with mock.patch("shutil.disk_usage", return_value=mock.Mock(free=10)):
            self.assertFalse(xuat.do(self.da, V)["du_cho"])
            with self.assertRaisesRegex(xuat.LoiXuat, "không đủ chỗ"):
                self.chay()

    def test_chep_sai_thi_bo(self):
        with mock.patch("mebo.luu._bam", return_value="sai"), self.assertRaisesRegex(xuat.LoiXuat, "không khớp"):
            self.chay()
        self.khong_rac()

    def test_huy_luc_chep_va_luc_xuat(self):
        with self.assertRaisesRegex(xuat.LoiXuat, "Đã hủy"):
            self.chay(huy=lambda: True)
        self.khong_rac()
        h = threading.Event()

        def bao(phan, viec):
            if viec == "xuat":
                threading.Timer(.3, h.set).start()
        t = time.time()
        with mock.patch("mebo.xuat._lenh", lambda *a: ["python", "-c", "import subprocess;subprocess.run(['ping','-n','30','127.0.0.1'])"]), self.assertRaisesRegex(xuat.LoiXuat, "Đã hủy"):
            self.chay(bao=bao, huy=h.is_set)
        self.assertLess(time.time() - t, 15)
        self.khong_rac()

    def test_ten_an_toan(self):
        for x in ('a/b:c*?"<>|', "CON", "  .. ", "x" * 200, ""):
            t = xuat.ten_folder(x, "Edit_001", "CapCut")
            self.assertRegex(t, r"Edit_001_CapCut$")
            self.assertIsNone(re.search(r'[\\/:*?"<>|]', t))
            self.assertLess(len(t), 80)
        self.assertEqual(xuat.ten_folder("Huế", "Huế_Edit_002_C", "DaVinci"), "Huế_Edit_002_C_DaVinci")


if __name__ == "__main__":
    unittest.main()
