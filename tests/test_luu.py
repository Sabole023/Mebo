import json
import os
import threading
from pathlib import Path
from unittest import mock

from mebo import caidat, luu, trangthai
from tests.test_api import Nen


def anh_chup(d: Path) -> dict:
    return {p.relative_to(d).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns) for p in d.rglob("*") if p.is_file()}


class NenLuu(Nen):
    def setUp(self):
        super().setUp()
        self.ten = self.tao()
        self.da = (self.goc / self.ten).resolve()
        self.docs = self.da / "Project/Docs"
        (self.da / "Video raw/B roll/C01.mp4").write_bytes(b"canh" * 5000)
        (self.da / "Export/Final/v01.mp4").write_bytes(b"phim" * 9000)
        (self.docs / "plan.csv").write_text("track,file\nV1,cu.mov\n", encoding="utf-8")
        self.dat(giai_doan="G3", trang_thai="cho_duyet", session_id="p1", phien_giai_doan="G3")

    def dat(self, **k):
        trangthai.ghi(self.da, {**trangthai.doc(self.da), **k})

    def goi(self, ham, **k):
        r = self.api.goi(ham, k)
        self.assertTrue(r["ok"], r)
        return r["du_lieu"]

    def loi(self, ham, **k):
        r = self.api.goi(ham, k)
        self.assertFalse(r["ok"], r)
        return r["loi"]


class Moc(NenLuu):
    def test_luu_roi_quay_lai(self):
        self.goi("luu", ten=self.ten, ghi="Bản khách thích")
        (self.docs / "plan.csv").write_text("track,file\nV1,moi.mov\n", encoding="utf-8")
        (self.docs / "sau.md").write_text("viết sau mốc", encoding="utf-8")
        self.dat(giai_doan="G4")
        m = self.goi("cac_moc", ten=self.ten)
        self.assertEqual([(x["ghi"], x["giai_doan"]) for x in m], [("Bản khách thích", "G3")])
        self.goi("ve_moc", ten=self.ten, id=m[0]["id"])
        self.assertIn("cu.mov", (self.docs / "plan.csv").read_text(encoding="utf-8"))
        t = trangthai.doc(self.da)
        self.assertEqual((t["giai_doan"], t["session_id"], t["phien_giai_doan"]), ("G3", None, None))
        self.assertTrue((self.docs / "sau.md").exists())  # không xóa gì
        m = self.goi("cac_moc", ten=self.ten)
        self.assertEqual((len(m), m[0]["giai_doan"]), (2, "G4"))  # chỗ vừa rời đi cũng quay lại được

    def test_khong_giu_do_tam_cua_may(self):
        for x in ("doan/a.mp4", "may/export.json", "mau/a.jpg"):
            (self.docs / "app" / x).parent.mkdir(exist_ok=True)
            (self.docs / "app" / x).write_bytes(b"tam")
        self.goi("luu", ten=self.ten)
        self.assertEqual(list((self.docs / "app/moc").rglob("export.json")), [])
        moi = self.goc / self.goi("chep", ten=self.ten)
        self.assertEqual([x for x in ("doan", "may", "mau") if (moi / "Project/Docs/app" / x).exists()], [])
        self.assertTrue((moi / "Project/Docs/plan.csv").exists())

    def test_moc_khong_chep_video(self):
        self.goi("luu", ten=self.ten)
        moc = [p for p in (self.docs / "app/moc").rglob("*") if p.is_file()]
        self.assertTrue(any(p.name == "plan.csv" for p in moc))
        self.assertFalse([p for p in moc if p.suffix == ".mp4"])
        self.goi("luu", ten=self.ten)
        self.assertFalse([p for p in (self.docs / "app/moc").rglob("moc") if p.is_dir()])  # mốc không lồng mốc

    def test_khong_quay_ve_truoc_khi_di_chuyen_source(self):
        self.goi("luu", ten=self.ten)
        (self.docs / "nhat-ky-nhap.csv").write_text("tu,den\na,b\n", encoding="utf-8-sig")
        truoc = anh_chup(self.da)
        self.assertIn("source", self.loi("ve_moc", ten=self.ten, id=self.goi("cac_moc", ten=self.ten)[0]["id"]))
        self.assertEqual(anh_chup(self.da), truoc)

    def test_id_la(self):
        for x in ("..", "../..", "", "C:/", "khong-co"):
            self.loi("ve_moc", ten=self.ten, id=x)


class Chep(NenLuu):
    def test_ban_copy_o_canh_ban_goc(self):
        truoc = anh_chup(self.da)
        moi = self.goi("chep", ten=self.ten)
        self.assertEqual(moi, "002" + self.ten[3:])
        self.assertEqual(anh_chup(self.da), truoc)
        d = self.goc / moi
        self.assertEqual((d / "Export/Final/v01.mp4").read_bytes(), b"phim" * 9000)
        self.assertEqual((d / "Export/Final/v01.mp4").stat().st_mtime_ns, truoc["Export/Final/v01.mp4"][1])
        t = trangthai.doc(d)
        self.assertEqual((t["giai_doan"], t["trang_thai"], t["session_id"]), ("G3", "cho_duyet", None))
        self.assertEqual(self.goi("du_an", ten=moi)["brief"]["ten"], "Huế (bản copy)")
        self.assertEqual([p.name for p in self.goc.iterdir() if "dang-chep" in p.name], [])

    def test_sua_moi_kieu_duong_dan(self):
        g, w = self.da, str(self.da)
        ke = Path(w + "9")  # dự án khác có tên bắt đầu giống hệt
        uri = g.as_uri()
        pr = "file://localhost/" + uri[8] + "%3a" + uri[10:]
        cu = [w + "\\Video raw\\a.mov", g.as_posix() + "/b.mov", json.dumps(w + "\\c.mov")[1:-1], uri + "/Video%20raw/d.mov", pr + "/e.mov", w.lower() + "\\f.mov", str(ke) + "\\g.mov"]
        (g / "Project/PR/t.xml").write_bytes("\r\n".join(cu).encode() + b"\xff")
        dich = self.t / "Ổ mới (2)"
        dich.mkdir()
        moi = self.goi("chep", ten=self.ten, dich=str(dich))
        m = (dich / moi).resolve()
        ra = (m / "Project/PR/t.xml").read_bytes()
        self.assertTrue(ra.endswith(b"\xff"))
        dong = ra[:-1].decode().split("\r\n")
        u = m.as_uri()
        self.assertEqual(dong, [str(m) + "\\Video raw\\a.mov", m.as_posix() + "/b.mov", json.dumps(str(m), ensure_ascii=False)[1:-1] + "\\\\c.mov", u + "/Video%20raw/d.mov",
                                "file://localhost/" + u[8] + "%3a" + u[10:] + "/e.mov", str(m) + "\\f.mov", str(ke) + "\\g.mov"])

    def test_luu_vao_noi_khac_van_mo_duoc(self):
        dich = self.t / "noi khac"
        dich.mkdir()
        moi = self.goi("chep", ten=self.ten, dich=str(dich))
        self.assertEqual(self.api.folder(moi), dich.resolve() / moi)
        self.assertEqual(caidat.doc(self.t / "caidat.json")["ngoai"], [str(dich.resolve() / moi)])
        ds = {d["ten"]: d for d in self.goi("danh_sach")}
        self.assertEqual(set(ds), {self.ten, moi})
        self.assertEqual((ds[self.ten]["noi"], ds[moi]["noi"]), (None, str(dich.resolve())))
        self.assertEqual(self.goi("chep", ten=self.ten)[:3], "003")  # số không trùng với dự án ở nơi khác
        cd = {"skill": self.api.cd["skill"], "thu_vien": str(self.t), "ngoai": "[]"}
        self.goi("luu_cai_dat", cd=cd)
        self.assertEqual(self.api.folder(moi), dich.resolve() / moi)

    def test_do_truoc_khi_chep(self):
        d = self.goi("do_chep", ten=self.ten)
        self.assertGreater(d["dung_luong"], 56000)
        self.assertTrue(d["du_cho"])
        self.assertEqual(d["source_ngoai"], 1)  # source khai trong brief chưa nằm trong dự án

    def test_noi_khong_hop_le(self):
        self.assertIn("trong chính", self.loi("chep", ten=self.ten, dich=str(self.da / "Export")))
        self.loi("chep", ten=self.ten, dich=str(self.t / "khong co"))

    def test_het_cho_thi_khong_chep(self):
        with mock.patch("shutil.disk_usage", return_value=mock.Mock(free=10)):
            self.assertIn("không đủ chỗ", self.loi("chep", ten=self.ten))
        self.assertEqual([p.name for p in self.goc.iterdir()], [self.ten])

    def test_chep_sai_thi_bao_va_don(self):
        that = luu._bam
        with mock.patch("mebo.luu._bam", lambda p, *a: "sai" if p.name == "v01.mp4" else that(p, *a)):
            self.assertIn("không khớp", self.loi("chep", ten=self.ten))
        self.assertEqual([p.name for p in self.goc.iterdir()], [self.ten])

    def test_huy_giua_chung(self):
        with mock.patch.object(self.api, "_bao_chep", lambda x: self.api.huy_chep()):
            self.assertIn("Đã hủy", self.loi("chep", ten=self.ten))
        self.assertEqual([p.name for p in self.goc.iterdir()], [self.ten])
        self.goi("chep", ten=self.ten)

    def test_ai_dang_chay_thi_khoa(self):
        with self.api.dp._mot_minh():
            for ham in ("luu", "chep"):
                self.assertIn("Đang làm việc", self.loi(ham, ten=self.ten))

    def test_dang_chep_thi_ai_khong_chay(self):
        vao, ra, kq = threading.Event(), threading.Event(), {}
        with mock.patch.object(self.api, "_bao_chep", lambda x: (vao.set(), ra.wait(5))):
            l = threading.Thread(target=lambda: kq.update(self.api.goi("chep", {"ten": self.ten})))
            l.start()
            self.assertTrue(vao.wait(5))
            self.dat(trang_thai="tam_dung")
            self.assertIn("Đang làm việc", self.loi("chay", ten=self.ten))
            self.assertIsNotNone(self.goi("cho_doi", v=-1)["chep"])
            ra.set()
            l.join()
        self.assertTrue(kq["ok"], kq)
        self.assertIsNone(self.goi("cho_doi", v=-1)["chep"])
