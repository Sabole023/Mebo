import json
import os
import random
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from mebo import tiendo
from mebo.tiendo import LichSu, TienDo

APP = "Project/Docs/app"


class TienDoTest(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.da / APP / "may").mkdir(parents=True)
        self.luc = time.time()
        p = mock.patch("mebo.tiendo.time.time", lambda: self.luc)
        p.start()
        self.addCleanup(p.stop)
        self.tu = self.luc
        self.ls = LichSu(self.da / "thoi-gian.json")

    def td(self, *buoc, **k):
        return TienDo(self.da, list(buoc), k.pop("tu", self.tu), self.ls, {"thoi_luong": "60 giây"}, **k)

    def file(self, ten, chu="x"):
        p = self.da / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(chu, encoding="utf-8")

    def may(self, lenh, viec, xong=1, tong=1):
        self.file(f"{APP}/may/{lenh}.json", json.dumps({"lenh": lenh, "viec": viec, "xong": xong, "tong": tong, "luc": self.luc}))

    def troi(self, td, giay):
        for _ in range(int(giay)):
            self.luc += 1
            td.nhip()

    def tt(self, td):
        return {v["ma"].split(".")[1]: v["tt"] for v in td.anh_chup()["viec"]}

    def test_tich_dung_viec_du_khac_thu_tu(self):
        td = self.td("G3")
        self.assertEqual(self.tt(td), {"doc": "dang", "ke": "sap", "tl": "sap", "xem": "sap", "kiem": "sap"})
        self.file("Project/PR/Edit_001.xml")  # AI dựng timeline trước khi app thấy plan
        td.nhip()
        self.assertEqual(self.tt(td), {"doc": "xong", "ke": "xong", "tl": "xong", "xem": "dang", "kiem": "sap"})

    def test_file_cu_khong_tinh(self):
        self.file("Project/PR/Edit_001.xml")
        self.luc += 100
        self.assertEqual(self.tt(self.td("G3", tu=self.luc))["tl"], "sap")

    def test_lenh_loi_khong_duoc_tich(self):
        td = self.td("G3")
        self.file("Project/PR/Edit_001.xml")
        self.file("Export/Preview/Edit_001.mp4")
        self.may("preview", "loi")
        self.troi(td, 9)
        self.assertEqual(self.tt(td)["xem"], "dang")
        self.may("preview", "ghep", 5, 10)
        td.nhip()
        self.assertEqual(td.anh_chup()["viec"][3]["phan"], .35)
        self.may("preview", "xong")
        td.nhip()
        self.assertEqual(self.tt(td)["xem"], "xong")

    def test_viec_ai_dung_o_95(self):
        td = self.td("G0")
        self.troi(td, 1000)
        a = td.anh_chup()
        self.assertEqual(a["viec"][0]["phan"], .95)
        self.assertTrue(a["tre"])
        self.assertGreater(a["con"][0], 0)
        self.assertLess(a["phan"], 1)

    def test_viec_cuoi_cho_toi_khi_het_luot(self):
        td = self.td("G5")
        self.may("export", "nen", 3, 10)
        td.nhip()
        self.assertEqual(self.tt(td), {"ghep": "xong", "nen": "dang", "tieng": "sap", "kiem": "sap"})
        self.may("export", "xong")
        self.troi(td, 5)
        self.assertEqual(self.tt(td)["kiem"], "dang")
        td.dung(True)
        self.assertEqual((set(self.tt(td).values()), td.anh_chup()["phan"]), ({"xong"}, 1))

    def test_phan_loai_theo_so_that(self):
        td = self.td("G0", "G1")
        dong = lambda n: "file,sec,w,h,verdict\n" + "".join(f"c{i}.mp4,3,1920,1080,{'chon' if i < n else ''}\n" for i in range(10))
        self.file("Project/Docs/scan/inventory.csv", dong(0))
        td.nhip()
        self.assertEqual((self.tt(td)["quet"], self.tt(td)["ke"]), ("xong", "sap"))  # app quét sẵn không có nghĩa là AI đã qua Brief
        for i in range(4):
            td.su_kien({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": f"C:\\d\\scan\\sheets\\000{i}.jpg"}}]}})
        td.nhip()
        self.assertEqual((self.tt(td)["ke"], next(v["phan"] for v in td.anh_chup()["viec"] if v["ma"] == "G1.xem")), ("xong", .4))
        self.file("Project/Docs/scan/inventory.csv", dong(5))
        td.nhip()
        self.assertEqual((self.tt(td)["xem"], self.tt(td)["nhom"]), ("dang", "dang"))
        self.file("Project/Docs/scan/inventory.csv", dong(10))
        td.nhip()
        self.assertEqual((self.tt(td)["xem"], self.tt(td)["nhom"], self.tt(td)["bang"]), ("xong", "xong", "dang"))

    def test_bang_ghi_hai_lan_trung_gio(self):
        f = self.da / "Project/Docs/scan/inventory.csv"
        self.file("Project/Docs/scan/inventory.csv", "file,verdict\na.mp4,\n")
        gio, o = f.stat().st_mtime_ns, tiendo.Nhin(self.da, self.tu)
        self.assertEqual(o.bang()[0]["verdict"], "")
        self.file("Project/Docs/scan/inventory.csv", "file,verdict\na.mp4,chon\n")
        os.utime(f, ns=(gio, gio))  # hai lần ghi sát nhau, đồng hồ của ổ đĩa chưa kịp nhảy
        self.assertEqual(o.bang()[0]["verdict"], "chon")

    def test_mau_theo_so_canh(self):
        self.file("Project/Docs/a.cube")
        self.file("Project/Docs/plan_Edit_002.csv", "track,file,lut\nV1+A1,1.mp4,Graphics/a.cube\nV1,2.mp4,\nV2,t.mov,\nV1,3.mp4,\nV1,4.mp4,\n")
        td = self.td("G4")
        self.assertEqual([v["phan"] for v in td.anh_chup()["viec"]][:3], [1, 1, .25])

    def test_phan_tram_khong_giam_va_tat_app_mo_lai(self):
        ngau, td, truoc = random.Random(4), self.td("G3"), (0, 0)
        viec = [("Project/Docs/plan.csv",), ("Project/PR/E.xml",), ("may", "preview", "ghep"), ("may", "preview", "loi"), ("may", "preview", "xong"), ("may", "qc", "xong")]
        for v in viec:
            for _ in range(ngau.randrange(20, 200)):
                self.luc += 1
                td.nhip()
                a = td.anh_chup()
                self.assertGreaterEqual((a["phan"], a["tong"]), truoc)
                truoc = a["phan"], a["tong"]
            self.may(*v[1:]) if v[0] == "may" else self.file(v[0])
        td.nhip()
        td.dung(False)
        cu = td.anh_chup()
        self.luc += 5000  # tắt app cả tiếng
        a = self.td("G3").anh_chup()
        self.assertEqual([v["tt"] for v in a["viec"]], [v["tt"] for v in cu["viec"]])
        self.assertGreaterEqual((a["phan"], a["tong"]), (cu["phan"], cu["tong"]))
        self.assertFalse(a["tre"])

    def test_luot_sua(self):
        td = self.td("G3")
        td.dung(True)
        tong = td.anh_chup()["tong"]
        self.luc += 10
        a = self.td("G3", tu=self.luc, sua=True).anh_chup()
        self.assertTrue(a["sua"])
        self.assertEqual(a["tong"], tong)
        self.assertLess(a["phan"], .1)
        self.assertLess(a["con"][1], td._ve(False)["con"][1] + 2000)

    def test_ba_lan_thi_doan_sat(self):
        """Máy này mất 0,5 lần ước lượng gốc, dao động 10%: từ lần 4 lệch dưới 30%, và khoảng hẹp lại."""
        ngau, lech, rong = random.Random(1), [], []
        for lan in range(6):
            tu = self.luc = self.luc + 100
            td = self.td("G3", tu=tu, ai="claude opus")
            a, that = td.anh_chup()["con"], 0
            for v, dau in zip(tiendo.VIEC["G3"], ("Project/Docs/kho.md", "Project/Docs/plan.csv", "Project/PR/E.xml", None, None)):
                giay = (v.goc[0] + v.goc[1] * 60) * .5 * ngau.uniform(.9, 1.1)
                self.troi(td, giay)
                that += int(giay)
                self.file(dau) if dau else self.may("preview", "xong")
                td.nhip()
            td.dung(True)
            if lan >= 3:
                lech.append(abs(sum(a) / 2 - that) / that)
                rong.append(a[1] / a[0])
        self.assertLess(sum(lech) / len(lech), .3)
        self.assertLess(max(rong), 1.6)
        self.assertGreater(len(LichSu(self.da / "thoi-gian.json")._d), 3)

    def test_ca_phim_va_cac_buoc(self):
        t = {"giai_doan": "G2", "nhac": "goi_y"}
        self.assertEqual(tiendo.cac_buoc(t, "G3"), ["G2", "goi_y"])
        self.assertEqual(tiendo.cac_buoc({"giai_doan": "G4", "nhac": "da_chon"}, "G5"), ["G4", "G5"])
        a = self.td("G2", "goi_y").anh_chup()
        self.assertGreater(a["con_ca_phim"][0], a["con"][0])
        self.assertIsNone(self.td("G5").anh_chup()["con_ca_phim"])
        self.assertLess(a["tong"], self.td("G4").anh_chup()["tong"])

    def test_soat_phim_noi_tiep_mot_vong(self):
        """Dựng, soát, sửa là ba lượt AI nhưng người dùng thấy một vòng chạy liền."""
        t = {"giai_doan": "G3", "nhac": "da_chon"}
        self.assertEqual(tiendo.cac_buoc(t, "G3", True), ["G3", "soat", "sua"])
        b = ("G3", "soat", "sua")
        td = self.td(*b)
        self.troi(td, 100)
        self.may("xong", "xong")
        td.nhip()
        self.assertEqual([v["tt"] for v in td.anh_chup()["viec"] if v["buoc"] != "Dựng phim"], ["sap"] * 3)  # làm xong bản xem thử chưa phải là đã soát
        td.dung(False)
        a = td.anh_chup()
        td = self.td(*b, dang="soat")
        s = td.anh_chup()
        self.assertEqual({v["tt"] for v in s["viec"] if v["buoc"] == "Dựng phim"}, {"xong"})
        self.assertEqual([v["buoc"] for v in s["viec"] if v["tt"] == "dang"], ["Soát phim"])
        self.assertGreaterEqual(s["phan"], a["phan"])
        self.troi(td, 5)
        td.dung(False)
        td = self.td(*b, dang="sua")
        self.assertEqual([v["buoc"] for v in td.anh_chup()["viec"] if v["tt"] == "dang"], ["Sửa sau khi soát"])
        td.dung(True)
        self.assertEqual(td.anh_chup()["phan"], 1)

    def test_khong_co_loi_thi_khong_tinh_gio_sua(self):
        td = self.td("G3", "soat", "sua", dang="soat")
        self.troi(td, 30)
        td.dung(True, bo=("sua",))
        self.assertEqual(td.anh_chup()["phan"], 1)
        self.assertFalse([k for k in self.ls._d if k.startswith("sua.")])

    def test_ca_phim_co_tinh_phan_soat(self):
        co, khong = self.td("G1", ky=True).anh_chup(), self.td("G1").anh_chup()
        self.assertGreater(co["con_ca_phim"][0], khong["con_ca_phim"][0])
        self.assertIsNotNone(self.td("G4", "soat", "sua", ky=True).anh_chup()["con_ca_phim"])

    def test_file_hong(self):
        self.file(f"{APP}/tien-do.json", "{hong")
        self.file("thoi-gian.json", '{"a": 5}')
        self.file(f"{APP}/may/export.json", '{"viec": ')
        self.ls = LichSu(self.da / "thoi-gian.json")
        self.assertEqual(self.tt(self.td("G5"))["ghep"], "dang")

    def test_doc_do_dai(self):
        self.assertEqual([tiendo._so_giay(x) for x in ("60 giây", "3 phút", "1:30", "de_xuat", None, "2,5 phút", "60s")], [60, 180, 90, 90, 90, 150, 60])


if __name__ == "__main__":
    unittest.main()
