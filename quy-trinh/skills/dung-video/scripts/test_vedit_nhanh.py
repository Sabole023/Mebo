"""Kho đoạn, card đồ họa, tiến độ, quét dùng lại, lệnh gộp, và màu trong timeline DaVinci."""
import csv, json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace as N
from unittest import mock
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).parent))
import vedit

VEDIT = Path(__file__).with_name("vedit.py")
DAU = "track,file,in,out,start,fade,lut,gain,note,muc\n"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class Nhanh(unittest.TestCase):
    def setUp(self):
        self.g = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve() / "001_dự án's"  # dấu nháy trong tên dễ làm hỏng danh sách ghép
        self.app = self.g / "Project/Docs/app"
        self.app.mkdir(parents=True)
        (self.g / "Video raw").mkdir()
        for i, m in enumerate(("testsrc2", "smptebars", "testsrc"), 1):
            ff("-f", "lavfi", "-i", f"{m}=s=640x360:r=30:d=4", "-f", "lavfi", "-i", f"sine=f={300 * i}:r=48000:d=4", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", self.g / f"Video raw/c{i}.mp4")
        self.lut("a.cube", "--exposure", .3)
        self.plan = self.g / "Project/Docs/plan.csv"
        self.ghi("V1+A1,../../Video raw/c1.mp4,0,2,,,a.cube,,,\nV1+A1,../../Video raw/c2.mp4,1,3,,10,,,,\nV1+A1,../../Video raw/c3.mp4,1,3,,,,,,\n")

    def ghi(self, dong):
        self.plan.write_text(DAU + dong, encoding="utf-8")

    def lut(self, ten, *a):
        self.chay("lut", self.g / "Project/Docs" / ten, *a)

    def chay(self, *a, ma=0, cwd=None):
        r = subprocess.run([sys.executable, "-X", "utf8", str(VEDIT), *map(str, a)], capture_output=True, text=True, encoding="utf-8", cwd=cwd)
        self.assertEqual(r.returncode, ma, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def xem(self, ten="x.mp4"):
        ra = self.chay("preview", self.plan, self.g / ten, "--fps", 30, "--size", "320x180")
        return tuple(map(int, re.search(r"doan: lam (\d+), dung lai (\d+)", ra).groups()))

    def khung(self, f, n):
        o = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"select=eq(n\\,{n}),scale=8:4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return list(o)

    def so_khung(self, f):
        return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip(",\n"))

    def co(self, f):
        from PIL import Image
        with Image.open(f) as i:
            return i.size

    def test_bang_hinh_theo_che_do(self):
        """Chất lượng cao nhất: khung phim dọc rộng từ 200 điểm ảnh để AI không nhìn nhầm. Tiết kiệm thì y như cũ."""
        doc, ngang = self.g / "Export/doc.mp4", self.g / "Export/ngang.mp4"
        doc.parent.mkdir()
        ff("-f", "lavfi", "-i", "testsrc2=s=270x480:r=30:d=1", "-pix_fmt", "yuv420p", doc)
        ff("-f", "lavfi", "-i", "testsrc2=s=480x270:r=30:d=1", "-pix_fmt", "yuv420p", ngang)
        self.chay("qc", doc)
        self.assertEqual(self.co(self.g / "Export/doc.board01.jpg"), (6 * 136, 240))
        self.chay("match", self.plan, self.g / "Export/m.jpg", "--fps", 30)
        self.assertEqual(self.co(self.g / "Export/m.jpg")[0], 8 * 426)
        (self.app / "che-do.txt").write_text("chat_luong", encoding="utf-8")
        self.chay("qc", doc), self.chay("qc", ngang)
        self.assertEqual(self.co(self.g / "Export/doc.board01.jpg"), (9 * 240, 426))
        self.assertEqual(self.co(self.g / "Export/ngang.board01.jpg"), (6 * 426, 240))
        self.chay("match", self.plan, self.g / "Export/m.jpg", "--fps", 30)
        self.assertEqual(self.co(self.g / "Export/m.jpg")[0], 6 * 426)

    def test_bang_mau_dai_thi_chia_trang(self):
        """Quá 30 cảnh mà dồn một ảnh thì hãng thu nhỏ lại, nhìn không ra."""
        (self.app / "che-do.txt").write_text("chat_luong", encoding="utf-8")
        self.ghi("V1,../../Video raw/c1.mp4,0,0.2,,,,,,\n" * 31)
        ra = self.chay("match", self.plan, self.g / "m.jpg", "--fps", 30)
        self.assertEqual((self.co(self.g / "m.jpg"), self.co(self.g / "m-2.jpg")), ((6 * 426, 5 * 270), (6 * 426, 270)))
        self.assertIn("m-2.jpg", ra)

    def test_chi_lam_lai_doan_doi(self):
        self.assertEqual(self.xem(), (4, 0))  # ba cảnh và một mối nối
        self.assertEqual(self.xem("y.mp4"), (0, 4))
        self.assertEqual(self.khung(self.g / "x.mp4", 100), self.khung(self.g / "y.mp4", 100))
        self.assertEqual(self.so_khung(self.g / "y.mp4"), 180)
        truoc = self.khung(self.g / "y.mp4", 20)
        self.lut("a.cube", "--exposure", -.8)  # cùng tên, khác nội dung
        self.assertEqual(self.xem("z.mp4"), (2, 2))  # cảnh 1 và mối nối cạnh nó
        self.assertLess(sum(self.khung(self.g / "z.mp4", 20)), sum(truoc) * .85)
        p = self.g / "Video raw/c3.mp4"
        shutil.copy(self.g / "Video raw/c1.mp4", p)
        os.utime(p, (1, 1))
        self.assertEqual(self.xem("t.mp4"), (1, 3))

    def test_ngoai_mebo_thi_khong_de_lai_gi(self):
        shutil.rmtree(self.app)
        self.assertEqual(self.xem(), (4, 0))
        self.assertEqual(self.xem("y.mp4"), (4, 0))
        self.assertFalse(self.app.exists())

    def test_don_kho(self):
        kho = self.app / "doan"
        kho.mkdir()
        for i, tuoi in enumerate((9000, 8000, 7000, 10)):
            (kho / f"{i}.mp4").write_bytes(b"x" * 100)
            t = (kho / f"{i}.mp4").stat().st_mtime - tuoi
            os.utime(kho / f"{i}.mp4", (t, t))
        vedit.don_kho(kho, {"0"}, 150)
        self.assertEqual(sorted(p.stem for p in kho.iterdir()), ["0", "3"])  # đang dùng, và vừa dùng trong một giờ

    def test_card_hong_van_ra_phim(self):
        for i, (co, thu) in enumerate(((None, None), ("nvidia", {"nvidia": ["-c:v", "bo_nen_khong_co"]}))):
            out = self.g / f"e{i}.mp4"
            with mock.patch.object(vedit, "co_card", lambda: co), mock.patch.object(vedit, "NEN", thu or vedit.NEN), mock.patch("builtins.print"):
                vedit.export(N(src=str(self.plan), out=str(out), fps="30", size="320x180", mbps=2, lufs=-14, h265=False, card=None, prores=False, aac=384, giu_tieng=False, bo_phu_de=False, bo_nhac=False, tu=0, den=0, fps_ra=""))
            self.assertEqual(self.so_khung(out), 180)

    def test_chon_ky_nhat_thi_khong_dung_card(self):
        (self.app / "ban-cuoi.txt").write_text("ky", encoding="utf-8")
        with mock.patch.object(vedit, "co_card", lambda: "intel"):
            self.assertFalse(vedit.dung_card(N(card=None), self.app))
            self.assertTrue(vedit.dung_card(N(card="auto"), self.app))
            (self.app / "ban-cuoi.txt").write_text("nhanh", encoding="utf-8")
            self.assertTrue(vedit.dung_card(N(card=None), self.app))

    def test_tim_card_theo_thu_tu(self):
        for duoc, ra in (("h264_qsv h264_amf", "intel"), ("h264_amf", "amd"), ("h264_amf h264_nvenc", "nvidia"), ("", None)):
            with mock.patch.object(vedit, "CARD", []), mock.patch.object(vedit.sp, "run", side_effect=lambda l, **k: N(returncode=0 if l[l.index("-c:v") + 1] in duoc.split() else 1)):
                self.assertEqual(vedit.co_card(), ra)

    def test_may_yeu_lam_it_viec_cung_luc(self):
        with mock.patch.object(vedit.os, "cpu_count", return_value=4):
            self.assertEqual((vedit.so_luong(4), vedit.so_luong(3), vedit.so_luong(1)), (2, 1, 1))

    def test_ghi_tien_do(self):
        self.xem()
        d = json.loads((self.app / "may/preview.json").read_text("utf-8"))
        self.assertEqual((d["lenh"], d["viec"], d["xong"], d["tong"]), ("preview", "xong", 1, 1))
        self.chay("preview", self.g / "khong-co.csv", self.g / "h.mp4", "--fps", 30, ma=1, cwd=self.g)
        self.assertEqual(json.loads((self.app / "may/preview.json").read_text("utf-8"))["viec"], "loi")

    def test_quet_lai_thi_dung_ban_cu(self):
        out = self.g / "Project/Docs/scan"
        a = ("scan", self.g / "Video raw", out, "--fps", 30)
        self.chay(*a)
        f = out / "inventory.csv"
        f.write_text(f.read_text("utf-8-sig") + "ghi them,,\n", encoding="utf-8-sig")  # AI đã điền thêm vào bảng
        self.assertIn("da co san", self.chay(*a))
        self.assertIn("ghi them", f.read_text("utf-8-sig"))
        anh = {p.name: p.stat().st_mtime_ns for p in (out / "sheets").iterdir()}
        self.chay(*a[:-1], 25)  # khác fps: tính lại cờ, không vẽ lại ảnh
        self.assertNotIn("ghi them", f.read_text("utf-8-sig"))
        self.assertIn("CONVERT:fps", f.read_text("utf-8-sig"))
        self.assertEqual(anh, {p.name: p.stat().st_mtime_ns for p in (out / "sheets").iterdir()})
        ff("-i", self.g / "Video raw/c1.mp4", "-t", 1, self.g / "Video raw/moi.mp4")
        self.chay(*a)
        with open(f, encoding="utf-8-sig") as h:
            ds = list(csv.DictReader(h))
        self.assertEqual(len(ds), 4)
        self.assertTrue(all((out / "sheets" / d["sheet"]).exists() and d["blur"] for d in ds))

    def test_xong_gop_bon_buoc(self):
        ra = self.chay("xong", self.plan, self.g / "Export/Edit_001.mp4", "--fps", 30, "--size", "320x180", "--timeline", self.g / "Project/DR/Edit_001", "--cho", "davinci")
        self.assertTrue((self.g / "Export/Edit_001.mp4").exists() and (self.g / "Export/Edit_001.mau.jpg").exists() and (self.g / "Export/Edit_001.board01.jpg").exists())
        self.assertTrue((self.g / "Project/DR/Edit_001.fcpxml").exists())
        self.assertIn("KET QUA", ra)

    def test_mau_vao_timeline_davinci(self):
        self.lut("b.cube", "--temp", .4, "--sat", -.4)
        n = 33  # đảo kênh màu: slope, offset, power không tả nổi
        (self.plan.parent / "la.cube").write_text(f"LUT_3D_SIZE {n}\n" + "".join(f"{g / 32:.5f} {b / 32:.5f} {r / 32:.5f}\n" for b in range(n) for g in range(n) for r in range(n)), encoding="ascii")
        v = "V1,../../Video raw/c1.mp4,{},,,{},,,\n"
        self.ghi(v.format("0,1", "a.cube") + v.format("1,2", "b.cube") + v.format("2,3", "la.cube") + v.format("3,4", ""))
        self.chay("build", self.plan, self.g / "t", "--fps", 30, "--name", "t", "--cho", "davinci")
        x = ET.parse(self.g / "t.fcpxml").getroot()
        co = [c.find("filter-video/info-asc-cdl") for c in x.find(".//spine")]
        self.assertEqual([c is not None for c in co], [True, True, False, False])
        self.assertIn(co and x.find(".//spine/clip/filter-video").get("ref"), [e.get("id") for e in x.iter("effect")])
        r, _, b = map(float, co[1].get("slope").split())
        self.assertGreater(r, b)  # ấm lên
        d = json.loads((self.g / "t.mau.json").read_text("utf-8"))
        self.assertAlmostEqual(d["b.cube"]["no"], 30, delta=1)
        self.assertIsNone(d["la.cube"]["no"])
        self.assertAlmostEqual(d["a.cube"]["no"], 50, delta=1)

    def test_lut_la_thi_de_lam_tay(self):
        f = self.g / "mot_chieu.cube"
        f.write_text("LUT_1D_SIZE 2\n0 0 0\n1 1 1\n", encoding="ascii")
        self.assertIsNone(vedit.cdl(f))
        f.write_text("hỏng", encoding="utf-8")
        self.assertIsNone(vedit.cdl(f))


if __name__ == "__main__":
    unittest.main()
