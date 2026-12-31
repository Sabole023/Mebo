import csv
import json
import tempfile
import unittest
from pathlib import Path

from mebo import macanh as M
from mebo import phanloai as P
from mebo import source

SKILL = Path(__file__).resolve().parents[1] / "quy-trinh/skills/dung-video"


def clip(i, ma, ngay="", file=None, **k):
    return {"id": i, "ma": ma, "ngay": ngay, "file": file or f"{i}.mp4", **k}


class Ma(unittest.TestCase):
    def test_chuan(self):
        for x, y in {"a7": "A7", "A 7": "A7", " Cảnh 3 ": "3", "cảnh a5": "A5", "Scene: 12b": "12B", "5.1": "5.1", "SC03": "SC03", "a/b:1": "A-B-1", "con": "C-CON", "..": "", None: ""}.items():
            self.assertEqual(M.chuan(x), y, x)

    def test_hau_to_theo_gio_quay(self):
        t = M.dat_ten([clip("x", "A5", "2026-01-01T09:00"), clip("y", "A5", "2026-01-01T08:00"), clip("z", "A5"), clip("k", "")], [])
        self.assertEqual(t, {"y": "A5", "x": "A5.1", "z": "A5.2"})  # không rõ giờ thì đứng cuối

    def test_kich_ban_da_dung_dau_cham(self):
        t = M.dat_ten([clip("1", "5.1"), clip("2", "5.1"), clip("3", "5")], [{"ma": "5.1"}, {"ma": "5.2"}])
        self.assertEqual(t, {"1": "5.1", "2": "5.1-1", "3": "5"})
        self.assertEqual(M.tach("5.1", ["5", "5.1", "5.2"]), ("5.1", None))

    def test_khong_trung_ten(self):
        t = M.dat_ten([clip("1", "A5"), clip("2", "A5"), clip("3", "", file="a5.1.mp4"), clip("4", "A5-1")], [])
        self.assertEqual(len({x.lower() for x in t.values()} | {"a5.1"}), 4)

    def test_nguoi_dung_chi_dinh_cho(self):
        self.assertEqual(M.tach("a5.2", ["A5"]), ("A5", 2))
        t = M.dat_ten([clip("1", "A5"), clip("2", "A5"), clip("3", "A5", so=0)], [])
        self.assertEqual(t, {"3": "A5", "1": "A5.1", "2": "A5.2"})

    def test_xep_canh(self):
        kb = [{"ma": m, "ten": ""} for m in ("B1", "A5", "A7", "A10")]
        self.assertEqual([c["ma"] for c in M.xep_canh(kb, {"A7B", "A6", "Z1", "A7"})], ["B1", "A5", "A6", "A7", "A7B", "A10", "Z1"])


class TrenBang(unittest.TestCase):
    def setUp(self):
        t = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.da, self.goc = t / "001_Phim_010126", t / "the"
        self.docs = self.da / "Project/Docs"
        (self.docs / "scan").mkdir(parents=True)
        (self.docs / "app").mkdir()
        (self.da / "Video raw").mkdir()
        self.goc.mkdir()
        self.f = [self.goc / f"C{i}.MP4" for i in range(1, 6)] + [self.goc / "thu.wav"]
        for f in self.f:
            f.write_bytes(f.name.encode())
        ma = ["A5", "a5", "A6", "", "A5", ""]
        with open(self.docs / "scan/inventory.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.writer(h)
            w.writerow("file sec made tag verdict reason ma ma_phu".split())
            w.writerows([f, 4, f"2026-01-01T0{i}:00", "", "chon", "", m, "A9" if i == 2 else ""] for i, (f, m) in enumerate(zip(self.f, ma)))
        with open(self.docs / "bang.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.writer(h)
            w.writerow(["file", "loai", "the"])
            w.writerows([f, "SoundMic" if f.suffix == ".wav" else "A roll", ""] for f in self.f)
        (self.docs / "app/canh-kich-ban.json").write_text(json.dumps([{"ma": m, "ten": "t" + m} for m in ("A5", "A6", "A8", "A9")]), encoding="utf-8")

    def ten(self):
        return [c["ma_day"] for c in P.kho(self.da)]

    def id(self, i):
        return P.kho(self.da)[i]["id"]

    def test_doc_bang(self):
        self.assertEqual(self.ten(), ["A5", "A5.1", "A6", "", "A5.2", ""])
        ds = P.kho(self.da)
        self.assertEqual([c["roll"] for c in ds], ["a"] * 5 + [None])
        self.assertEqual([(c["ma"], c["phu"]) for c in P.canh_kb(self.da, ds)], [("A5", False), ("A6", False), ("A8", False), ("A9", True)])

    def test_nguoi_dung_nhap_va_ai_khong_doi_duoc(self):
        P.dat_ma(self.da, [self.id(3)], "a6")
        P.dat_ma(self.da, [self.id(4)], "a5.0")
        P.chon(self.da, {self.id(0): {"roll": "c"}})
        self.assertEqual(self.ten(), ["A5.1", "A5.2", "A6", "A6.1", "A5", ""])
        nhan = P.ap(self.da)
        self.assertIn("C4.MP4 là A6", nhan)
        self.assertIn("C1.MP4 là C roll", nhan)
        self.assertNotIn("C4.MP4 là", P.ap(self.da))  # đã báo rồi
        self.assertEqual([x[1] for x in source._bang(self.da)][:2], ["C roll", "A roll"])
        f = self.docs / "scan/inventory.csv"
        f.write_text(f.read_text("utf-8-sig").replace(",A6", ",A1"), encoding="utf-8-sig")
        self.assertEqual(self.ten()[3], "A6")
        P.dat_ma(self.da, [self.id(3)], "")
        self.assertEqual(self.ten()[3], "")
        with self.assertRaises(P.LoiPhanLoai):
            P.dat_ma(self.da, [self.id(5)], "A1")  # file tiếng không có mã cảnh

    def test_doi_ten_file_roi_tra_ve(self):
        P.chot_ma(self.da)
        self.assertEqual(source.di_chuyen(self.da, SKILL, [str(self.goc)]), 6)
        a = self.da / "Video raw/A roll"
        self.assertEqual(sorted(p.name for p in a.iterdir()), ["A5.1.MP4", "A5.2.MP4", "A5.MP4", "A6.MP4", "C4.MP4"])
        self.assertEqual((a / "A5.1.MP4").read_bytes(), b"C2.MP4")
        self.assertEqual(self.ten(), ["A5", "A5.1", "A6", "", "A5.2", ""])
        f = self.docs / "scan/inventory.csv"
        f.write_text(f.read_text("utf-8-sig").replace(",A6", ",A1"), encoding="utf-8-sig")
        self.assertEqual(self.ten()[2], "A6")  # đã thành tên file thì AI viết lại bảng cũng không đổi
        P.ban_quay(self.da)
        with open(self.docs / "ban-quay.csv", encoding="utf-8-sig", newline="") as h:
            d = list(csv.DictReader(h))
        self.assertEqual([(x["ban"], x["so_ban"], Path(x["file"]).name) for x in d], [("A5", "3", "A5.MP4"), ("A5.1", "3", "A5.1.MP4"), ("A5.2", "3", "A5.2.MP4"), ("A6", "1", "A6.MP4")])
        source.dua_ve(self.da, SKILL)
        self.assertEqual([f.read_bytes() for f in self.f], [f.name.encode() for f in self.f])

    def test_tieng_thu_roi(self):
        thu = self.f[5]
        with open(self.docs / "scan/khop-tieng.csv", "w", encoding="utf-8-sig", newline="") as h:
            csv.writer(h).writerows([["video", "tieng", "lech", "dau", "cuoi", "khop", "troi_ms"], [self.f[0], thu, "12.4", "0", "9", "0.6", ""], [self.f[2], thu, "-1.5", "1.5", "8", "0.5", "40"]])
        ds = P.kho(self.da)
        self.assertEqual((ds[5]["canh"], ds[5]["kieu"], len(ds[5]["thu_roi"])), (["A5", "A6"], "mic", 2))
        self.assertEqual((ds[0]["thu_roi"], ds[1]["thu_roi"], ds[0]["canh"]), ([ds[5]["id"]], [], []))
        P.chot_ma(self.da)
        source.di_chuyen(self.da, SKILL, [str(self.goc)])
        P.tieng_roi(self.da)
        with open(self.docs / "tieng-roi.csv", encoding="utf-8-sig", newline="") as h:
            d = list(csv.DictReader(h))
        self.assertEqual([(x["ban"], Path(x["video"]).name, x["lech"], x["troi_ms"]) for x in d], [(P.kho(self.da)[0]["ma_day"], Path(d[0]["video"]).name, "12.4", ""), ("A6", "A6.MP4", "-1.5", "40.0")])
        self.assertTrue(all(Path(x[k]).is_file() for x in d for k in ("video", "tieng")))  # đường dẫn sau khi chuyển vào dự án
        P.chon(self.da, {ds[5]["id"]: {"chon": False}})
        P.tieng_roi(self.da)
        self.assertFalse((self.docs / "tieng-roi.csv").exists())

    def test_dung_giua_chung_roi_chay_lai(self):
        P.chot_ma(self.da)
        T = source.nap(SKILL)
        ke = T._lap_ke_hoach(source._con_lai(self.da), self.da)
        T._thuc_hien(ke[:2], self.da)
        P.chot_ma(self.da)
        self.assertEqual(source.di_chuyen(self.da, SKILL, [str(self.goc)]), 4)
        self.assertEqual(sorted(p.name for p in (self.da / "Video raw/A roll").iterdir()), ["A5.1.MP4", "A5.2.MP4", "A5.MP4", "A6.MP4", "C4.MP4"])

    def test_bang_cu_khong_co_ma(self):
        f = self.docs / "scan/inventory.csv"
        with open(f, encoding="utf-8-sig", newline="") as h:
            d = [x[:6] for x in csv.reader(h)]
        with open(f, "w", encoding="utf-8-sig", newline="") as h:
            csv.writer(h).writerows(d)
        (self.docs / "app/canh-kich-ban.json").unlink()
        self.assertEqual(self.ten(), [""] * 6)
        P.chot_ma(self.da)
        source.di_chuyen(self.da, SKILL, [str(self.goc)])
        self.assertTrue((self.da / "Video raw/A roll/C1.MP4").exists())
        P.ban_quay(self.da)
        self.assertFalse((self.docs / "ban-quay.csv").exists())


if __name__ == "__main__":
    unittest.main()
