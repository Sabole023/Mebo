import csv
import os
import tempfile
import unittest
from pathlib import Path

from mebo import canh


class Canh(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.scan = self.da / "Project/Docs/scan"
        (self.scan / "sheets").mkdir(parents=True)
        (self.scan / "sheets/0001_C01.jpg").write_bytes(b"x")

    def ghi(self, f, *dong):
        with open(f, "w", encoding="utf-8-sig", newline="") as h:
            w = csv.DictWriter(h, sorted({k for d in dong for k in d}))
            w.writeheader()
            w.writerows(dong)

    def inventory(self):
        self.ghi(self.scan / "inventory.csv",
                 {"file": r"F:\a\C01.MP4", "sec": "4.5", "sheet": "0001_C01.jpg", "tag": "SC07_BonBanDem_Can", "verdict": "chon", "reason": ""},
                 {"file": r"F:\a\C02.MP4", "sec": "", "sheet": "0002_mat.jpg", "tag": "", "verdict": "Dự phòng", "reason": "mờ"},
                 {"file": r"F:\a\C03.MP4", "sec": "x", "sheet": "", "tag": "", "verdict": "loại", "reason": "trùng"},
                 {"file": r"F:\a\C04.MP4", "sec": "1", "sheet": "../../../mat.jpg", "tag": "", "verdict": "", "reason": ""})

    def test_kho(self):
        self.assertEqual(canh.kho(self.da), [])
        self.inventory()
        k = canh.kho(self.da)
        self.assertEqual([x["nhom"] for x in k], ["chon", "du_phong", "loai", "chua"])
        self.assertEqual((k[0]["ten"], k[0]["file"], k[0]["giay"], k[0]["anh"]), ("Bon Ban Dem", "C01.MP4", 4.5, "Project/Docs/scan/sheets/0001_C01.jpg"))
        self.assertEqual([x["anh"] for x in k[1:]], [None, None, None])
        self.assertEqual((k[1]["ten"], k[1]["ly_do"], k[2]["giay"]), ("C02", "mờ", 0))

    def test_dai(self):
        self.inventory()
        self.ghi(self.da / "Project/Docs/plan.csv",
                 {"track": "V1+A1", "file": "../../Converted/C01_001000_ab12cd.mov", "in": "1", "out": "3.5", "start": "0", "note": "SC01 cầu"},
                 {"track": "V1", "file": "x/C010.mov", "in": "0", "out": "2", "start": "", "note": ""},
                 {"track": "V2", "file": "T02_TieuDe.mov", "in": "0", "out": "1", "start": "3", "note": "CHU T02_TieuDe"},
                 {"track": "V1", "file": "x/hong.mov", "in": "a", "out": "2", "start": "", "note": ""})
        d = canh.dai(self.da)
        self.assertEqual(d["dai"], 4.5)
        self.assertEqual([(c["dau"], c["dai"], c["ten"]) for c in d["lop"]["V1"]], [(0, 2.5, "cầu"), (2.5, 2, "C010")])
        self.assertEqual([bool(c["anh"]) for c in d["lop"]["V1"]], [True, False])  # C010 không phải C01
        self.assertEqual(d["lop"]["V1"][0]["goc"], "C01.MP4")  # để biết đoạn này là bản quay nào
        self.assertEqual((d["lop"]["V2"][0]["ten"], d["lop"]["A1"][0]["dai"]), ("Tieu De", 2.5))

    def test_doan_co_du_thong_tin_de_ve_layer(self):
        d = {"track": "A2", "in": "12", "out": "20", "start": "", "note": ""}
        self.ghi(self.da / "Project/Docs/plan.csv",
                 {**d, "track": "V1", "file": "x/a.mov"},
                 {**d, "file": "F:/_ThuVien/Nhạc/bài.mp3", "gain": "-18", "muc": "2:0 2.5:-12"},
                 {**d, "file": "b.wav", "gain": "=-20", "muc": "hỏng"},
                 {**d, "file": "c.wav", "gain": "nan", "muc": "1:2:3 nan:1"})
        a = canh.dai(self.da)["lop"]["A2"]
        self.assertEqual([(c["file"], c["vao"], c["gain"], c["muc"]) for c in a],
                         [("bài.mp3", 12.0, -18.0, [[2.0, 0.0], [2.5, -12.0]]), ("b.wav", 12.0, 0.0, []), ("c.wav", 12.0, 0.0, [])])

    def dat(self, f, luc, chu="x"):
        p = self.da / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(chu, encoding="utf-8")
        os.utime(p, (luc, luc))

    def test_moi_ban_dung_ke_hoach_cua_no(self):
        P, D = "Export/Preview/", "Project/Docs/"
        self.dat(D + "plan.csv", 1000)
        self.dat(P + "Edit_001.mp4", 1010)
        self.assertEqual(canh.plan_cua(self.da, P + "Edit_001.mp4"), "plan.csv")
        for i, x in enumerate("ABC"):  # AI dựng ba phiên bản, plan.csv vẫn là của Edit_001
            self.dat(f"{D}plan_002{x}.csv", 2000 + i, x)
            self.dat(f"{P}Edit_002_{x}.mp4", 2010 + i)
        self.dat(P + "Edit_003.mp4", 3000)
        self.assertEqual([canh.plan_cua(self.da, f"{P}{x}.mp4") for x in ("Edit_001", "Edit_002_A", "Edit_002_C", "Edit_003", "khong_co")],
                         ["plan.csv", "plan_002A.csv", "plan_002C.csv", None, None])  # Edit_003 không chắc theo kế hoạch nào
        self.dat(D + "plan.csv", 4000)  # kế hoạch đã sửa cho bản sau thì không còn là của Edit_001
        self.assertIsNone(canh.plan_cua(self.da, P + "Edit_001.mp4"))

    def test_ban_luu_giong_het_thi_van_dung_plan(self):
        self.dat("Project/Docs/plan.csv", 1000)
        self.dat("Project/Docs/plan_Edit_002.csv", 1005)
        self.dat("Export/Final/Phim.mp4", 1100)
        self.assertEqual(canh.plan_cua(self.da, "Export/Final/Phim.mp4"), "plan.csv")

    def test_dai_theo_tung_ban(self):
        for ten, out in (("plan_Edit_001.csv", "2"), ("plan_Edit_002.csv", "3")):
            self.ghi(self.da / "Project/Docs" / ten, {"track": "V1", "file": "x/a.mov", "in": "0", "out": out})
        for n in "123":
            self.dat(f"Export/Preview/Edit_00{n}.mp4", 1)
        d = canh.cac_ban(self.da, [f"Export/Preview/Edit_00{n}.mp4" for n in "123"])
        self.assertEqual({v: d["plan"][p]["dai"] for v, p in d["ban"].items()}, {"Export/Preview/Edit_001.mp4": 2, "Export/Preview/Edit_002.mp4": 3})

    def test_khong_co_hoac_hong(self):
        self.assertIsNone(canh.dai(self.da))
        (self.da / "Project/Docs/plan.csv").write_bytes(b"\xff\xfe\x00rac")
        (self.scan / "inventory.csv").write_bytes(b"\xff\xfe\x00rac")
        self.assertEqual((canh.dai(self.da), canh.kho(self.da)), (None, []))


if __name__ == "__main__":
    unittest.main()
