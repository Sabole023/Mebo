import csv
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from fractions import Fraction
from pathlib import Path

from mebo import bandung as B, canh, mau, xem, xemnhe

VEDIT = Path(__file__).parent.parent / "quy-trinh/skills/dung-video/scripts/vedit.py"
COT = "track,file,in,out,start,fade,lut,gain,note,muc,clean".split(",")


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class BanDung(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory()
        cls.mau = Path(cls.t.name) / "phim"
        docs, raw = cls.mau / canh.DOCS, cls.mau / "Video raw"
        docs.mkdir(parents=True), raw.mkdir(), (cls.mau / "Export/Preview").mkdir(parents=True)
        for ten, dai in (("A1", 4), ("A2", 5)):
            ff("-f", "lavfi", "-i", f"testsrc=s=320x180:r=30:d={dai}", "-f", "lavfi", "-i", f"sine=d={dai}", "-pix_fmt", "yuv420p", "-shortest", raw / f"{ten}.mp4")
        ff("-f", "lavfi", "-i", "sine=f=300:d=9", raw / "nhac.wav")
        ff("-f", "lavfi", "-i", "color=red@0.5:s=320x180:r=30:d=2,format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", 4444, docs / "T01_TieuDe.mov")
        with open(docs / "plan.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([COT, ["V1+A1", "../../Video raw/A1.mp4", ".5", "3", "", "", "", "=-27", "SC01_CauSang_Toan", "", "giong"], ["V1+A1", "../../Video raw/A2.mp4", "1", "4.5", "", "10", "", "", "SC02", "", ""],
                                     ["V2", "T01_TieuDe.mov", "0", "1.5", "1", "", "", "", "CHU", "", ""], ["A2", "../../Video raw/nhac.wav", "0", "6", "0", "15", "", "-12", "", "2:0 2.5:-6", ""]])
        cls.phim(cls.mau, "plan.csv", "Edit_001")

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    @staticmethod
    def phim(da, plan, ten):
        r = subprocess.run([sys.executable, "-X", "utf8", str(VEDIT), "preview", str(da / canh.DOCS / plan), str(da / f"Export/Preview/{ten}.mp4"), "--fps", "30", "--size", "320x180"], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise AssertionError(r.stdout[-600:] + r.stderr[-600:])

    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory())) / "phim"
        shutil.copytree(self.mau, self.da)
        self.docs = self.da / canh.DOCS

    def test_doc_roi_ghi_lai_ra_dung_phim_cu(self):
        ban = B.mo(self.da, "Export/Preview/Edit_001.mp4")
        self.assertEqual((ban["fps"], ban["w"], ban["h"], len(ban["clip"])), ([30, 1], 320, 180, 6))
        v = [c for c in ban["clip"] if c["lop"] == "V1"]
        self.assertEqual([(c["vao"], c["ra"], c["dau"], c["fade"]) for c in v], [(15, 90, 0, 0), (30, 135, 75, 10)])
        a = next(c for c in ban["clip"] if c["lop"] == "A1")
        self.assertEqual((a["noi"], a["gain"], a["cot"]), (v[0]["noi"], "=-27", {"clean": "giong"}))
        self.assertNotEqual(a["db"], 0)
        self.assertEqual(ban["tep"]["T01_TieuDe.mov"]["trong"], True)
        self.assertEqual(B.kiem(ban), "")
        truoc = canh.lop(self.da)
        B.ghi_plan(ban, self.docs / "plan_Edit_002.csv")
        self.assertEqual(canh.lop(self.da, "plan_Edit_002.csv"), truoc)
        self.assertEqual([d.get("clean") for d in canh._doc(self.docs / "plan_Edit_002.csv") if d["track"] == "V1+A1"], ["giong", ""])
        self.phim(self.da, "plan_Edit_002.csv", "Edit_002")
        lai = B.mo(self.da, "Export/Preview/Edit_002.mp4")
        self.assertEqual(lai["plan"], "plan_Edit_002.csv")
        bo = ("id", "noi")
        self.assertEqual(sorted([{k: x for k, x in c.items() if k not in bo} for c in lai["clip"]], key=str), sorted([{k: x for k, x in c.items() if k not in bo} for c in ban["clip"]], key=str))

    def test_hieu_ung_chuyen_canh_chu_va_phu_de(self):
        cot = "track,file,in,out,start,fade,note,hinh,fx,chuyen,chu,kieu".split(",")
        (self.docs / "phu-de.srt").write_text("1\n00:00:00,500 --> 00:00:01,500\nXin chào cả nhà\n\n2\n00:00:02,000 --> 00:00:03,000\nHai dòng\nđây nè\n", "utf-8")
        (self.docs / "phu-de.tu.json").write_text('[[0.5,0.7,"Xin"],[0.7,0.9,"chào"],[0.9,1.1,"cả"],[1.1,1.5,"nhà"]]', "utf-8")
        with open(self.docs / "plan_Edit_001.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([cot, ["V1+A1", "../../Video raw/A1.mp4", "0", "3", "", "", "", "", "rung vhs:0.5"], ["V1+A1", "../../Video raw/A2.mp4", "0", "3", "", "10", "", "", "", "gat_trai:giu"],
                                     ["V2", "", "0", "2", "1", "", "Cũ", "", "phim_cu"], ["V3", "", "0", "1", "0.5", "", "", "co:1.2", "", "", "Chợ\\nsớm, \"vui\"", "k:meme"], ["V4", "", "0", "3", "0", "", "", "", "", "", "@phu-de.srt", "k:pd_gon"]])
        ban = B.mo(self.da, "Export/Preview/Edit_001.mp4")
        L = {l: [c for c in ban["clip"] if c["lop"] == l] for l in ("V1", "V2", "V3", "V4")}
        self.assertEqual((L["V1"][0]["fx"], L["V1"][1]["chuyen"], L["V1"][1]["fade"]), ("rung vhs:0.5", "gat_trai:giu", 10))
        self.assertEqual((L["V2"][0]["fx"], L["V2"][0]["tep"], L["V3"][0]["chu"], L["V3"][0]["hinh"]), ("phim_cu", canh.TRONG, 'Chợ\nsớm, "vui"', "co:1.2"))
        self.assertEqual([(c["dau"], c["ra"] - c["vao"], c["chu"]) for c in L["V4"]], [(15, 30, "Xin chào cả nhà"), (60, 30, "Hai dòng\nđây nè")])
        self.assertIn("gio:0,0.2,0.4,0.6", L["V4"][0]["kieu"])
        self.assertEqual(B.kiem(ban), "")
        self.assertEqual({c.get("loai") for c in canh.lop(self.da, "plan_Edit_001.csv")["V4"]}, {"pd"})
        f = self.docs / "plan_Edit_002.csv"
        B.ghi_plan(ban, f)
        dong = canh._doc(f)
        self.assertEqual([d["chu"] for d in dong if d.get("chu", "").startswith("@")], ["@phu-de_Edit_002.srt"])
        self.phim(self.da, f.name, "Edit_002")
        lai = B.mo(self.da, "Export/Preview/Edit_002.mp4")
        gon = lambda b: sorted(({k: x for k, x in c.items() if k not in ("id", "noi", "note")} for c in b["clip"]), key=str)
        self.assertEqual(gon(lai), gon(ban))
        L["V4"][1]["kieu"] += " mau:ff0000"  # một câu chỉnh riêng thì đứng riêng, câu kia vẫn còn
        B.ghi_plan(ban, f)
        self.assertEqual(sorted(d["chu"] for d in canh._doc(f) if d["track"] == "V4"), ["Hai dòng\\nđây nè", "Xin chào cả nhà"])

    def test_toc_do_va_anh(self):
        ff("-f", "lavfi", "-i", "color=blue:s=80x60", "-frames:v", 1, self.docs / "anh.png")
        with open(self.docs / "plan_Edit_001.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["track", "file", "in", "out", "start", "toc"], ["V1+A1", "../../Video raw/A1.mp4", "1", "3", "", "2"], ["V1+A1", "../../Video raw/A2.mp4", "1", "2", "", "-0.5"], ["V1", "anh.png", "0", "1.5", "", ""], ["V1", "../../Video raw/A2.mp4", "0", "1", "", ""]])
        ban = B.mo(self.da, "Export/Preview/Edit_001.mp4")
        v = [c for c in ban["clip"] if c["lop"] == "V1"]
        self.assertEqual([(c["vao"], c["ra"], c["dau"], c["toc"]) for c in v], [(15, 45, 0, 2), (180, 240, 30, -.5), (0, 45, 90, 1), (0, 30, 135, 1)])
        self.assertTrue(ban["tep"]["anh.png"]["anh"] and ban["tep"]["anh.png"]["khung"] == 108000)
        self.assertEqual(B.kiem(ban), "")
        self.assertEqual([(c["dau"], c["dai"]) for c in canh.lop(self.da, "plan_Edit_001.csv")["V1"]], [(0, 1), (1, 2), (3, 1.5), (4.5, 1)])
        self.assertEqual([c["dau"] for c in mau._canh(self.da, "plan_Edit_001.csv")], [0, 1, 3, 4.5])
        B.ghi_plan(ban, self.docs / "plan_Edit_002.csv")
        d = canh._doc(self.docs / "plan_Edit_002.csv")
        self.assertEqual([(x["in"], x["out"], x["toc"]) for x in d], [("1", "3", "2"), ("1", "2", "-0.5"), ("0", "1.5", ""), ("0", "1", "")])
        self.phim(self.da, "plan_Edit_002.csv", "Edit_002")
        self.assertAlmostEqual(B.soi(self.da / "Export/Preview/Edit_002.mp4")["giay"], 5.5, delta=.02)
        lai = B.mo(self.da, "Export/Preview/Edit_002.mp4")
        self.assertEqual([(c["vao"], c["ra"], c["dau"], c["toc"]) for c in lai["clip"] if c["lop"] == "V1"], [(c["vao"], c["ra"], c["dau"], c["toc"]) for c in v])
        ten = B.tao_phim(self.da, {**ban, "tep": {}}, lambda plan, ra, fps, co: (ra.parent.mkdir(exist_ok=True), shutil.copy(self.da / "Export/Preview/Edit_002.mp4", ra)), lambda: False)
        self.assertEqual([x["in"] for x in canh._doc(self.docs / f"plan_{Path(ten).stem}.csv")], ["1", "1", "0", "0"])
        for c in ban["clip"]:
            c["giu"] = True
        B.ghi_plan(ban, self.docs / "plan_Edit_003.csv")
        B.ghi_tay(self.da, "Edit_003", ban, ban["clip"])
        (self.docs / "plan.csv").write_text("track,file,in,out,start\nV1+A1,../../Video raw/A1.mp4,1,3,\n", encoding="utf-8")
        self.assertIn("A1", B.mat(self.da, "plan.csv"))  # AI bỏ mất tốc độ người dùng đã đặt

    def test_nhip_le(self):
        fps = Fraction(30000, 1001)
        ban = {"fps": [30000, 1001], "clip": [{"id": i, "lop": "V1", "tep": "../../Video raw/A1.mp4", "vao": i * 7, "ra": i * 7 + 5, "dau": i * 5, "fade": 0, "gain": "0", "muc": "", "lut": "", "note": "", "noi": 0, "giu": True, "cot": {}} for i in range(12)]}
        B.ghi_plan(ban, self.docs / "p.csv")
        d = B.doc_plan(self.da, "p.csv", fps)["clip"]
        self.assertEqual([(c["vao"], c["ra"], c["dau"], c["giu"]) for c in d], [(c["vao"], c["ra"], c["dau"], True) for c in ban["clip"]])

    def test_am_luong_ca_lop(self):
        ban = B.mo(self.da, "Export/Preview/Edit_001.mp4")
        self.assertEqual(ban["lop"], {})
        for lop in ({"A1": {"db": -4.5, "tat": False}}, {"A1": {"db": 0, "tat": True}, "A2": {"db": 3, "tat": False}}):
            B.ghi_plan({**ban, "lop": lop}, self.docs / "p3.csv")
            self.assertEqual(B.doc_plan(self.da, "p3.csv", Fraction(30))["lop"], lop)

    def test_nhap_anh_dien_thoai_xoay_dung_chieu(self):
        f = self.da / "chụp dọc.jpg"
        ff("-f", "lavfi", "-i", "color=red:s=80x40,drawbox=x=0:y=0:w=20:h=40:c=blue:t=fill", "-frames:v", 1, "-pix_fmt", "yuvj444p", f)
        b = f.read_bytes()  # gắn EXIF Orientation 6: máy cầm dọc, hiện ra phải xoay phải 90 độ
        exif = b"Exif\0\0MM\0*\0\0\0\x08\0\x01\x01\x12\0\x03\0\0\0\x01\0\x06\0\0\0\0\0\0"
        f.write_bytes(b[:2] + b"\xff\xe1" + (len(exif) + 2).to_bytes(2, "big") + exif + b[2:])
        p = B.nhap_anh(self.da, f)
        d = B.soi(p)
        self.assertEqual((d["w"], d["h"], p.parent.name), (40, 80, "anh"))
        px = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "crop=2:2:19:4,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
        self.assertGreater(px[2], 200)  # cạnh trái của file gốc lên trên
        self.assertNotEqual(B.nhap_anh(self.da, f), p)
        self.assertIsNone(B.nhap_anh(self.da, self.da / "không có.jpg"))

    def test_tach_tieng_va_kiem(self):
        ban = B.mo(self.da, "Export/Preview/Edit_001.mp4")
        a = next(c for c in ban["clip"] if c["lop"] == "A1")
        a["dau"] += 3
        a["ra"] -= 3
        self.assertEqual([d["track"] for d in B.dong_plan(ban)[1]], ["V1", "A2", "A1", "V2", "V1+A1"])
        B.ghi_plan(ban, self.docs / "p2.csv")
        lai = B.doc_plan(self.da, "p2.csv", Fraction(30))["clip"]
        self.assertEqual(len({c["noi"] for c in lai if c["dau"] in (0, 3) and c["lop"] in ("V1", "A1")}), 1)  # tiếng lệch hình vẫn nhớ là đi cùng
        ban["clip"][-1]["lop"] = "A1"
        self.assertIn("đè", B.kiem(ban))
        self.assertIn("trống", B.kiem({**ban, "clip": []}))

    def test_nhap(self):
        self.assertIsNone(B.doc_nhap(self.da))
        with self.assertRaises(B.LoiDung):
            B.luu_nhap(self.da, {"ban": 1})
        B.luu_nhap(self.da, {"ban": {"clip": [{"id": 1}]}, "lich": []})
        self.assertEqual(B.doc_nhap(self.da)["ban"]["clip"], [{"id": 1}])
        (self.da / B.NHAP).write_text("{hỏng", encoding="utf-8")
        self.assertIsNone(B.doc_nhap(self.da))

    def test_giao_lai_cho_ai(self):
        self.assertEqual((B.loi_nhan(self.da), B.mat(self.da, "plan.csv"), B.ten_moi(self.da)), ("", [], "Edit_002"))
        ban = B.mo(self.da, "Export/Preview/Edit_001.mp4")
        cu = [dict(c) for c in ban["clip"]]
        ban["clip"] = [c for c in ban["clip"] if c["lop"] != "V2"]
        for c in ban["clip"]:
            c["giu"] = c["noi"] == 1
        B.ghi_plan(ban, self.docs / "plan_Edit_002.csv")
        B.ghi_tay(self.da, "Edit_002", ban, cu)
        self.assertIn("plan_Edit_002.csv", B.loi_nhan(self.da))
        self.assertIn("T01_TieuDe.mov", B.loi_nhan(self.da))
        self.assertEqual(B.ten_moi(self.da), "Edit_003")
        shutil.copy(self.docs / "plan_Edit_002.csv", self.docs / "plan_Edit_003.csv")
        self.assertEqual(B.mat(self.da, "plan_Edit_003.csv"), [])
        f = self.docs / "plan_Edit_003.csv"
        f.write_text(f.read_text("utf-8-sig").replace("A1.mp4,0.5,3,", "A1.mp4,0.5,2,"), encoding="utf-8-sig")
        self.assertEqual(B.mat(self.da, "plan_Edit_003.csv"), ["Cau Sang"])
        shutil.copy(self.docs / "plan_Edit_002.csv", f)
        B.ghi_plan({**ban, "lop": {"A1": {"db": -6, "tat": False}}}, self.docs / "plan_Edit_002.csv")
        self.assertEqual(B.mat(self.da, "plan_Edit_003.csv"), ["âm lượng lớp A1"])

    def test_ban_xem_nhe(self):
        n = xemnhe.Nhe(xem.Xem(lambda: None))
        tep = ["../../Video raw/A1.mp4", "T01_TieuDe.mov", "../../Video raw/nhac.wav", "mat.mp4"]
        self.assertEqual([list(x) for x in n.xin(self.da, tep, "nhe").values()], [["cho"], ["cho"], ["cho"], ["loi"]])
        het = time.time() + 40
        d = n.xin(self.da, tep, "nhe")
        while any("cho" in x for x in d.values()) and time.time() < het:
            time.sleep(.1)
            d = n.xin(self.da, tep, "nhe")
        self.assertEqual([sorted((k, Path(v).suffix) for k, v in d[t].items()) for t in tep[:3]], [[("hinh", ".mp4"), ("tieng", ".wav")], [("hinh", ".webm")], [("tieng", ".wav")]])
        i = B.soi(self.da / d[tep[0]]["hinh"])
        def do(f):  # cùng một khung, đọc theo hệ 709 như lúc tạo phim
            return subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=2:2:flags=area:in_color_matrix=bt709", "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
        self.assertLessEqual(max(abs(x - y) for x, y in zip(do(self.da / "Video raw/A1.mp4"), do(self.da / d[tep[0]]["hinh"]), strict=True)), 3)
        self.assertIn("bt709,bt709,bt709", subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_space,color_transfer,color_primaries", "-of", "csv=p=0", str(self.da / d[tep[0]]["hinh"])], capture_output=True, text=True).stdout)
        self.assertEqual((i["w"], i["h"], i["tieng"]), (320, 180, False))  # nhỏ sẵn thì không phóng to
        self.assertAlmostEqual(i["giay"], 4, delta=.06)
        w = (self.da / d[tep[2]]["tieng"]).read_bytes()
        self.assertEqual((w[36:40], len(w)), (b"data", 44 + 9 * 48000 * 4))
        cham = [f"{tep[0]}|-0.4"]
        while (y := n.xin(self.da, cham, "nhe")[cham[0]]).get("cho"):
            time.sleep(.05)
        hinh, tieng = B.soi(self.da / y["hinh"]), B.soi(self.da / y["tieng"])
        self.assertAlmostEqual(hinh["giay"], B.soi(self.docs / tep[0])["giay"], delta=.05)
        self.assertAlmostEqual(tieng["giay"], hinh["giay"] / .4, delta=.15)
        x = n.xin(self.da, tep[:1], "vua")[tep[0]]
        self.assertTrue(x["cho"] and x["hinh"].endswith("_360.mp4"))  # chờ mức mới thì xem tạm mức cũ
        luong = n._luong
        n.thoi()
        if luong:
            luong.join(30)  # file đang làm dở phải xong, không thì folder tạm chưa xóa được
        self.assertEqual(B.soi(self.da / n.khung(self.da, tep[0], 1.5))["w"], 320)
        self.assertAlmostEqual(len(n.song(self.da, tep[2])), 180, delta=2)
        self.assertEqual(n.song(self.da, tep[1]), [])


if __name__ == "__main__":
    unittest.main()
