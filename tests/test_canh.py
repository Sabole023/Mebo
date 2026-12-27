import csv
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

    def test_khong_co_hoac_hong(self):
        self.assertIsNone(canh.dai(self.da))
        (self.da / "Project/Docs/plan.csv").write_bytes(b"\xff\xfe\x00rac")
        (self.scan / "inventory.csv").write_bytes(b"\xff\xfe\x00rac")
        self.assertEqual((canh.dai(self.da), canh.kho(self.da)), (None, []))


if __name__ == "__main__":
    unittest.main()
