import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from mebo import canh, soat

APP = "Project/Docs/app"
DAU = "track,file,in,out,start,fade,lut,gain,note,chu,kieu,giu\n"


def loi(giay, thay="Mặt bị cắt", muc="phai_sua", **k):
    return {"giay": giay, "thay": thay, "vi_sao": "khó nhìn", "sua": "thu nhỏ lại", "muc": muc, **k}


class Kiem(unittest.TestCase):
    def doc(self, ds, dai=60, giu=()):
        return soat.kiem("Đây ạ:\n```json\n" + json.dumps({"loi": ds}, ensure_ascii=False) + "\n```", dai, list(giu))

    def test_bo_loi_khong_co_giay_that(self):
        ds = self.doc([loi(12), loi(61), loi(-1), loi(None), loi("nhanh"), loi(True), loi("1:00", "Cuối"), loi(float("nan")), {"giay": 3}, "x", loi(5, "  ")])
        self.assertEqual([(x["giay"], x["thay"], x["id"]) for x in ds], [(12.0, "Mặt bị cắt", 1), (60.0, "Cuối", 2)])

    def test_toi_da_tam_loi_va_giu_loi_nang(self):
        ds = self.doc([loi(i, muc="nen_xem") for i in range(8)] + [loi(50), loi(40)])
        self.assertEqual(len(ds), 8)
        self.assertEqual([x["giay"] for x in ds if x["muc"] == "phai_sua"], [40, 50])
        self.assertEqual([x["giay"] for x in ds], sorted(x["giay"] for x in ds))

    def test_muc_la_thi_chi_nen_xem(self):
        self.assertEqual(self.doc([loi(1, muc="khẩn cấp")])[0]["muc"], "nen_xem")

    def test_cho_nguoi_dung_da_chinh_thi_khong_sua(self):
        ds = self.doc([loi(5), loi(9.9), loi(10), loi(20)], giu=[(5, 10), (20, 22)])
        self.assertEqual([x["muc"] for x in ds], ["nen_xem", "nen_xem", "phai_sua", "nen_xem"])

    def test_phim_khong_co_loi(self):
        self.assertEqual(self.doc([]), [])

    def test_tra_loi_hong(self):
        for x in ("", "Phim hay lắm", "{hong", '{"loi": 5}', "[1]", '{"khac": []}'):
            with self.assertRaises(soat.LoiSoat, msg=x):
                soat.kiem(x, 60, [])


class DuAn(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve() / "001_Hue_271226"
        for x in (APP, "Export/Preview", "Project/DR", "Video raw"):
            (self.da / x).mkdir(parents=True)
        self.docs = self.da / "Project/Docs"

    def file(self, ten, chu="x"):
        p = self.da / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(chu, encoding="utf-8")
        return p

    def test_ket_sua(self):
        ds = [{**loi(1), "id": 1}, {**loi(2), "id": 2}, {**loi(3), "id": 3}, {**loi(4, muc="nen_xem"), "id": 4}]
        self.file(f"{APP}/soat/da-sua.json", json.dumps([{"id": 1, "sua": True}, {"id": 2, "sua": False, "ly_do": "cố ý"}, "x", {"id": "9"}]))
        self.assertEqual([(x["tt"], x.get("ly_do")) for x in soat.ket_sua(self.da, ds, True)], [("da_sua", None), ("giu", "cố ý"), ("chua_sua", None), ("nen_xem", None)])
        self.assertEqual([x["tt"] for x in soat.ket_sua(self.da, ds, False)], ["chua_sua", "giu", "chua_sua", "nen_xem"])  # nói đã sửa mà không có bản mới
        self.file(f"{APP}/soat/da-sua.json", "{hong")
        self.assertEqual({x["tt"] for x in soat.ket_sua(self.da, ds, True)}, {"chua_sua", "nen_xem"})

    def test_tra_lai_ban_dau(self):
        self.file("Project/Docs/plan.csv", "bản 1"), self.file(f"{APP}/tiep-noi.md", "ghi 1"), self.file("Export/Preview/Edit_001.mp4"), self.file("Project/DR/E1.fcpxml", "t1")
        soat.cat_giu(self.da)
        self.file("Project/Docs/plan.csv", "dở"), self.file("Project/Docs/plan_Edit_002.csv"), self.file(f"{APP}/tiep-noi.md", "dở"), self.file("Export/Preview/Edit_002.mp4"), self.file("Project/DR/E2.fcpxml"), self.file("Project/DR/E1.fcpxml", "dở")
        soat.tra_lai(self.da)
        self.assertEqual([(self.da / x).read_text("utf-8") for x in ("Project/Docs/plan.csv", f"{APP}/tiep-noi.md", "Project/DR/E1.fcpxml")], ["bản 1", "ghi 1", "t1"])
        self.assertEqual([p.name for p in (self.da / "Export/Preview").iterdir()], ["Edit_001.mp4"])
        self.assertFalse((self.docs / "plan_Edit_002.csv").exists() or (self.da / "Project/DR/E2.fcpxml").exists())
        self.assertTrue(list((self.da / APP / "soat").rglob("Edit_002.mp4")))  # không xóa, chỉ cất đi

    def test_du_lieu_cho_nguoi_soat(self):
        """Chạy FFmpeg thật: ảnh nằm trong folder riêng, lời giao đủ bảng cảnh, và không lộ lời giải thích của AI dựng."""
        ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
        for i in (1, 2):
            ff("-f", "lavfi", "-i", "testsrc2=s=270x480:r=30:d=3", "-f", "lavfi", "-i", "sine=f=400:r=48000:d=3", "-pix_fmt", "yuv420p", self.da / f"Video raw/C{i}.mp4")
        ff("-i", self.da / "Video raw/C1.mp4", "-t", 3, self.da / "Export/Preview/Edit_001.mp4")
        self.file("Project/Docs/plan.csv", DAU + "V1+A1,../../Video raw/C1.mp4,0,2,,,,,SC01_Cau,,,\nV1+A1,../../Video raw/C2.mp4,1,2,,,,,SC02_ChoSang,,,x\nV2,,0,1,0.5,,,,,Chào Huế,,\n")
        self.file("Project/Docs/plan_Edit_001.csv", (self.docs / "plan.csv").read_text("utf-8"))
        self.file("Project/Docs/brief.md", "# Brief: Huế\n- Kiểu video: Vlog, hài\n"), self.file(f"{APP}/che-do.txt", "chat_luong")
        self.file(f"{APP}/canh-phim.json", json.dumps({"canh": [{"id": "SC01", "ten": "Cầu", "giay": 2, "y": "mở phim"}], "bo": [{"id": "SC09", "ten": "Đêm"}]}))
        self.file(f"{APP}/cho-duyet.json", json.dumps({"tom_tat": "AI dựng khoe hay"})), self.file("Project/Docs/chon-loc.md", "lý do bí mật")
        self.file("Project/Docs/tieng-noi/C1.loi.json", json.dumps({"file": str(self.da / "Video raw/C1.mp4"), "cau": [{"tu": .5, "den": 1.5, "chu": "Đến rồi nè"}, {"tu": 2.5, "den": 2.9, "chu": "ngoài cảnh"}]}))
        self.file("Export/Preview/Edit_001.board07.jpg")
        os.utime(self.da / "Export/Preview/Edit_001.board07.jpg", (1, 1))  # trang thừa của lần đo trước
        d = soat.chuan_bi(self.da, {"the_loai": "Vlog, Hài"}, "G3", lambda: False)
        self.assertEqual((d["video"], d["giu"], round(d["dai"])), ("Export/Preview/Edit_001.mp4", [(2.0, 3.0)], 3))
        anh = sorted(p.name for p in d["thu"].iterdir())
        self.assertEqual(anh, ["hinh-01.jpg"])
        n = d["nhan"]
        self.assertIn("0:02.00", n)  # hai clip giống hệt nhau: chỗ cắt lấy từ plan chứ không đoán theo hình
        for x in ("SOÁT PHIM", "hinh-01.jpg", "Cho Sang", "Chào Huế", "Đến rồi nè", "SC01", "mở phim", "Kiểu video: Vlog, hài", "LUFS", "Hài", "Đêm", "trang 1:"):
            self.assertIn(x, n)
        for x in ("khoe hay", "bí mật", "ngoài cảnh", str(self.da), "mau-01"):
            self.assertNotIn(x, n)
        d = soat.chuan_bi(self.da, {"the_loai": "Vlog"}, "G4", lambda: False)
        self.assertEqual(sorted(p.name for p in d["thu"].iterdir()), ["hinh-01.jpg", "mau-01.jpg"])
        self.assertNotIn("- Hài", d["nhan"])
        with self.assertRaises(soat.LoiSoat):
            soat.chuan_bi(self.da, {}, "G3", lambda: True)
        (self.da / "Video raw/C2.mp4").unlink()  # source đang rút ra thì vẫn soát được bằng bản xem thử
        self.assertEqual([p.name for p in soat.chuan_bi(self.da, {}, "G3", lambda: False)["thu"].iterdir()], ["hinh-01.jpg"])

    def test_khong_co_phim_thi_khong_soat(self):
        with self.assertRaises(soat.LoiSoat):
            soat.chuan_bi(self.da, {}, "G3", lambda: False)


if __name__ == "__main__":
    unittest.main()
