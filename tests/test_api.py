import http.client
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote, urlsplit

from mebo import caidat, mayphat, trangthai
from mebo.api import Api
from tests.test_claude_code import con_song

GOC_APP = Path(__file__).parent.parent
GIA = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("claude_gia.py"))]


class Nen(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.goc = self.t / "goc"
        self.goc.mkdir()
        self.src = self.t / "Cảnh 1.mp4"
        self.src.write_bytes(b"goc")
        (self.t / "caidat.json").write_text(json.dumps({"goc": str(self.goc)}), encoding="utf-8")
        self.api = Api(self.t / "caidat.json", tao_lenh=lambda cd, ss, q, m: GIA)
        self.b = {"ten": "Huế", "phan_mem": "Premiere", "muc_duyet": 6, "the_loai": "vlog", "noi_dang": "TikTok",
                  "ty_le": "9:16", "thoi_luong": "60s", "source": [str(self.src)], "da_sao_luu": True, "thuong_mai": False}

    def tao(self):
        r = self.api.goi("tao", {"b": self.b})
        self.assertTrue(r["ok"], r)
        return r["du_lieu"]


MAY = {"nhan": 20, "ram": 32, "card": "intel", "yeu": False, "o": [{"o": "C:/", "trong": 5, "tong": 9}, {"o": "Q:/", "trong": 900, "tong": 999}]}


class TestThietLap(Nen):
    def lay(self, **k):
        with mock.patch("mebo.may.do", return_value=MAY):
            r = self.api.goi("do_may", k)
        self.assertTrue(r["ok"], r)
        return r["du_lieu"]

    def test_do_may_khong_doi_gi(self):
        truoc = (self.t / "caidat.json").read_text(encoding="utf-8"), dict(self.api.cd)
        d = self.lay()
        self.assertEqual((d["may"]["card"], d["de_xuat"]["che_do"], d["goi"]), ("intel", "tiet_kiem", ""))
        self.assertEqual(((self.t / "caidat.json").read_text(encoding="utf-8"), self.api.cd), truoc)

    def test_dang_co_du_an_thi_giu_folder(self):
        self.api.cd["goc"] = self.goc.as_posix()
        o = self.goc.drive + "/"
        with mock.patch.dict(MAY, o=[{"o": o, "trong": 5, "tong": 9}, {"o": "Q:/", "trong": 900, "tong": 999}]):
            self.assertEqual(self.lay()["de_xuat"]["goc"], "Q:/Mebo")
            self.tao()
            d = self.lay()
            self.assertEqual((d["de_xuat"]["goc"], d["o"]["trong"]), (self.goc.as_posix(), 5))

    def test_nhan_thiet_lap(self):
        moi = self.t / "noi moi/Mebo"
        v = {"che_do": "nhe", "muc_xem": "nhe", "goc": str(moi), "goi_gemini": "mien_phi", "whisper": "cpu"}
        for sai in ({"che_do": "x"}, {"muc_xem": "x"}, {"goi_gemini": "x"}):
            self.assertFalse(self.api.goi("nhan_thiet_lap", {"v": {**v, **sai}})["ok"])
        self.assertFalse(self.api.cd["da_thiet_lap"])
        self.assertTrue(self.api.goi("nhan_thiet_lap", {"v": v})["ok"])
        cd = json.loads((self.t / "caidat.json").read_text(encoding="utf-8"))
        self.assertEqual((cd["che_do"], cd["muc_xem"], cd["goi_gemini"], cd["goc"], cd["da_thiet_lap"]), ("nhe", "nhe", "mien_phi", moi.as_posix(), True))
        self.assertTrue(moi.is_dir())

    def test_khong_tao_duoc_folder_thi_giu_nguyen(self):
        chan = self.t / "la-file"
        chan.write_text("x")
        r = self.api.goi("nhan_thiet_lap", {"v": {"che_do": "nhe", "muc_xem": "nhe", "goc": str(chan / "Mebo")}})
        self.assertIn("Không tạo được folder", r["loi"])
        self.assertEqual(self.api.cd["che_do"], "tiet_kiem")

    def test_mo_app_la_biet_goi(self):
        co = threading.Event()
        with mock.patch("mebo.claude_code.hoi_goi", side_effect=lambda cd: co.set() or "pro"):
            api = Api(self.t / "caidat.json")
            self.assertTrue(co.wait(5))
        self.assertFalse(api.dp._gia)

    def test_de_sau_thi_khong_hoi_nua(self):
        self.api.goi("bo_thiet_lap", {})
        self.assertTrue(json.loads((self.t / "caidat.json").read_text(encoding="utf-8"))["da_thiet_lap"])
        self.assertEqual(self.api.cd["che_do"], "tiet_kiem")


class TestCaiDat(Nen):
    @mock.patch("mebo.antigravity._hoi", return_value="")
    def test_doi_bo_may(self, _):
        cd = {"skill": str(GOC_APP / "quy-trinh/skills/dung-video"), "thu_vien": str(self.t)}
        self.assertFalse(self.api.goi("luu_cai_dat", {"cd": {**cd, "bo_may": "la"}})["ok"])
        self.assertTrue(self.api.goi("luu_cai_dat", {"cd": {**cd, "bo_may": "antigravity"}})["ok"])
        self.assertEqual(self.api.dp.bm.__name__, "mebo.antigravity")
        ten = [x["ten"] for x in self.api.goi("kiem_tra_may", {})["du_lieu"]]
        self.assertTrue("Antigravity CLI" in ten and "Claude Code" not in ten)

    @mock.patch("mebo.antigravity._hoi", return_value="")
    def test_chon_ai_co_tac_dung_ngay(self, _):
        self.assertFalse(self.api.goi("dat_ai", {"v": "la"})["ok"])
        self.assertTrue(self.api.goi("dat_ai", {"v": "antigravity"})["ok"])
        ten = [x["ten"] for x in self.api.goi("kiem_tra_may", {})["du_lieu"]]
        self.assertTrue("Antigravity CLI" in ten and "Claude Code" not in ten)
        self.assertEqual(json.loads((self.t / "caidat.json").read_text(encoding="utf-8"))["bo_may"], "antigravity")

    @mock.patch("mebo.antigravity._hoi", return_value="")
    def test_ai_dang_chay_thi_khong_doi_ai(self, _):
        self.api.dp.dang_chay = self.t
        r = self.api.goi("dat_ai", {"v": "antigravity"})
        self.api.dp.dang_chay = None
        self.assertFalse(r["ok"])
        self.assertEqual(self.api.cd["bo_may"], "claude")

    @mock.patch("mebo.antigravity._hoi", return_value="")
    def test_dang_nhap_gemini(self, _):
        self.api.goi("dat_ai", {"v": "antigravity"})
        with mock.patch("mebo.antigravity.duong", return_value=None):
            self.assertIn("Chưa cài", self.api.goi("dang_nhap_ai", {})["loi"])
        with mock.patch("mebo.antigravity.duong", return_value="C:/a b/agy.exe"), mock.patch("mebo.api.subprocess.Popen") as mo:
            mo.return_value.poll.return_value = None
            for _i in range(2):  # bấm hai lần không mở hai cửa sổ
                self.assertTrue(self.api.goi("dang_nhap_ai", {})["ok"])
            self.assertEqual(mo.call_count, 1)
            self.assertEqual(mo.call_args.args[0], ["C:/a b/agy.exe", "login"])
            self.assertEqual(mo.call_args.kwargs["creationflags"], subprocess.CREATE_NEW_CONSOLE)


    def test_dang_nhap_claude(self):
        with mock.patch("mebo.claude_code.duong_claude", return_value="C:/a b/claude.exe"), mock.patch("mebo.api.subprocess.Popen") as mo:
            self.assertTrue(self.api.goi("dang_nhap_ai", {})["ok"])
        self.assertEqual(mo.call_args.args[0], ["C:/a b/claude.exe"])
        self.assertEqual(mo.call_args.kwargs["cwd"], Path.home())  # không mở Claude Code trong folder của app

    @mock.patch("mebo.antigravity._hoi", return_value="")
    def test_dang_xuat(self, _):
        for ai, ham, lenh in (("claude", "mebo.claude_code.duong_claude", ["C:/a b/x.exe", "auth", "logout"]), ("antigravity", "mebo.antigravity.duong", ["C:/a b/x.exe", "logout"])):
            self.api.goi("dat_ai", {"v": ai})
            mo_dun = ham.rsplit(".", 1)[0]
            with mock.patch(ham, return_value=None):
                self.assertIn("Chưa cài", self.api.goi("dang_xuat_ai", {})["loi"])
            for con, ma, chu in ((False, 0, None), (False, 1, None), (True, 0, "API key"), (True, 1, "chưa đăng xuất được")):
                self.api.dp.han_muc, self.api._dn_ai = {"a": {"utilization": .5}}, mock.Mock()
                with mock.patch(ham, return_value="C:/a b/x.exe"), mock.patch("mebo.api.subprocess.run") as chay, \
                        mock.patch(f"{mo_dun}.kiem", return_value=[{"dat": True, "viec": "tai"}, {"dat": con, "viec": "dang_nhap"}]):
                    chay.return_value.returncode = ma
                    r = self.api.goi("dang_xuat_ai", {})
                self.assertEqual((chay.call_args.args[0], chay.call_args.kwargs["cwd"]), (lenh, Path.home()))
                self.assertEqual(r["ok"], not con, (ai, con, ma))
                if chu:
                    self.assertIn(chu.lower(), r["loi"].lower())
                else:
                    self.assertEqual((self.api.dp.han_muc, self.api._dn_ai), ({}, None))  # đăng nhập lại phải mở được cửa sổ mới

    def test_ai_dang_chay_thi_khong_dang_xuat(self):
        with mock.patch("mebo.claude_code.duong_claude", return_value="x"), mock.patch("mebo.api.subprocess.run") as chay:
            self.api.dp.dang_chay = self.t
            r = self.api.goi("dang_xuat_ai", {})
            self.api.dp.dang_chay = None
        self.assertFalse(r["ok"] or chay.called)

    def test_dang_xuat_bi_treo(self):
        with mock.patch("mebo.claude_code.duong_claude", return_value="x"), mock.patch("mebo.api.subprocess.run", side_effect=subprocess.TimeoutExpired("x", 1)):
            self.assertIn("Không đăng xuất được", self.api.goi("dang_xuat_ai", {})["loi"])

    def test_kiem_ai(self):
        self.api.dp._gia = False
        for kiem, mong in (([{"ten": "Claude Code", "dat": False, "viec": "tai", "link": "L", "lenh": "C"}], {"san": False, "viec": "tai", "link": "L", "lenh": "C"}),
                           ([{"ten": "Claude Code", "dat": True, "viec": "tai"}, {"ten": "Đăng nhập", "dat": False, "viec": "dang_nhap"}], {"san": False, "viec": "dang_nhap", "link": "", "lenh": ""}),
                           ([{"ten": "Claude Code", "dat": True, "viec": "tai"}, {"ten": "Đăng nhập", "dat": True, "viec": "dang_nhap"}], {"san": True, "viec": "", "link": "", "lenh": ""})):
            with mock.patch("mebo.claude_code.kiem", return_value=kiem), mock.patch.object(self.api.dp, "xem_han"):
                self.assertEqual(self.api.goi("kiem_ai", {})["du_lieu"], mong)

    def test_tim_va_chi_cho_ai(self):
        self.api.goi("dat_ai", {"v": "antigravity"})
        with mock.patch("mebo.antigravity.tim", return_value={"co": None, "app": True, "noi": ["A"]}):
            self.assertEqual(self.api.goi("tim_ai", {})["du_lieu"], {"co": None, "app": True, "noi": ["A"]})
        with tempfile.TemporaryDirectory() as t:
            sai, dung = Path(t) / "Antigravity.exe", Path(t) / "agy.exe"
            sai.write_bytes(b"x")
            dung.write_bytes(b"x")
            self.assertIn("agy.exe", self.api.goi("chi_cho_ai", {"duong": str(sai)})["loi"])
            self.assertFalse(self.api.goi("chi_cho_ai", {"duong": str(Path(t) / "mat/agy.exe")})["ok"])
            self.assertTrue(self.api.goi("chi_cho_ai", {"duong": str(dung)})["ok"])
            self.assertEqual(self.api.cd["agy"], str(dung))

    def test_claude_co_viec_can_lam(self):
        from mebo import claude_code
        with mock.patch("mebo.claude_code.duong_claude", return_value=None):
            x = claude_code.kiem({})
        self.assertEqual((x[0]["viec"], x[0]["link"].split("/")[2]), ("tai", "code.claude.com"))
        self.assertEqual(x[0]["lenh"], "irm https://claude.ai/install.ps1 | iex")
        with mock.patch("mebo.claude_code.duong_claude", return_value=sys.executable), mock.patch("mebo.claude_code.subprocess.run", side_effect=subprocess.TimeoutExpired("x", 1)):
            x = claude_code.kiem({})
        self.assertEqual([(y["viec"], y["dat"]) for y in x], [("tai", True), ("dang_nhap", False)])


class TestKichBan(Nen):
    def test_tao_tu_kich_ban_khong_source(self):
        goi = lambda ham, **k: self.api.goi(ham, k)
        r = goi("tao_nhap", b={"ten": "Chưa quay", "source": [], "kb": {"kieu": "co", "chu": "Cảnh 1. Cầu."}})
        self.assertTrue(r["ok"], r)
        self.assertTrue(goi("doc_nhanh", ten=r["du_lieu"])["ok"])
        self.api.dn.cho()
        d = goi("du_an", ten=r["du_lieu"])["du_lieu"]
        self.assertEqual((d["ho_so"]["tt"], d["ho_so"]["so"], d["canh"]), ("xong", "chua", []))
        self.assertIn("Còn phải chọn", goi("xac_nhan", ten=r["du_lieu"])["loi"])
        self.assertEqual(len(goi("danh_sach")["du_lieu"]), 1)

    def test_tu_nhap_toi_du_an(self):
        goi = lambda ham, **k: self.api.goi(ham, k)
        self.assertEqual(goi("nhap")["du_lieu"], {"phan_mem": "DaVinci Resolve", "muc_duyet": 6})
        goi("luu_nhap", b={"ten": "Đang viết"})
        self.assertEqual(goi("nhap")["du_lieu"], {"ten": "Đang viết"})
        self.assertIn("thiếu", goi("tao_nhap", b={"ten": "A"})["loi"])
        ten = goi("tao_nhap", b={"ten": "Huế", "source": [str(self.src)], "phan_mem": "Premiere", "muc_duyet": 3})["du_lieu"]
        self.assertEqual(goi("nhap")["du_lieu"], {"phan_mem": "Premiere", "muc_duyet": 3})
        d = goi("du_an", ten=ten)["du_lieu"]
        self.assertEqual((d["trang_thai"], d["ho_so"]["tt"], d["ho_so"]["sua_duoc"], d["phim"], d["muc_duyet"]), ("nhap", "chua", True, None, 3))
        self.assertIn("thuong_mai", d["ho_so"]["thieu"])
        con = goi("sua_ho_so", ten=ten, doi={**self.b, "kb": {"kieu": "khong"}, "font": "Arial", "may_quay": "khong_ro", "phu_de": "khong", "khoang_lang": "vua", "nhac": "de_xuat"})
        self.assertEqual(con["du_lieu"], [])
        self.assertTrue(goi("xac_nhan", ten=ten)["ok"])
        self.api.dp.cho()
        self.assertEqual(goi("du_an", ten=ten)["du_lieu"]["giai_doan"], "G1")
        self.assertIn("đã xác nhận", goi("doc_nhanh", ten=ten)["loi"])

    def test_font_chi_dua_file_da_liet_ke(self):
        f = self.api.goi("cac_font", {})["du_lieu"][0]
        self.assertNotIn("tep", f)
        self.assertTrue(self.api.tep_font(f["ma"]).is_file())
        self.assertIsNone(self.api.tep_font("caidat.json"))


class TestKho(Nen):
    def test_nho_cach_xem(self):
        k = {"v": {"xep": "giay", "nguoc": True, "xem": "lon"}, "a": {"xep": "kieu", "nguoc": False, "xem": "ds"}}
        self.assertTrue(self.api.goi("dat_xem_kho", {"kho": k})["ok"])
        self.assertEqual(Api(self.t / "caidat.json").cd["kho"], {"ban": 2, **k})
        cu = {**k, "v": {"xep": "ten", "nguoc": False, "xem": "ds"}}  # máy cài từ bản trước: mặc định cũ thành xếp theo kịch bản, tự chọn thì giữ
        self.assertEqual([caidat.kho_hop_le(x)["v"]["xep"] for x in (cu, {"ban": 2, **cu}, k)], ["canh", "ten", "giay"])
        for sai in ({"v": {**k["v"], "xep": "la"}, "a": k["a"]}, {"v": k["v"]}, [], {"v": 1, "a": 2}):
            self.assertFalse(self.api.goi("dat_xem_kho", {"kho": sai})["ok"], sai)

    def test_ma_canh(self):
        ten = self.tao()
        f = self.goc / ten / "Project/Docs/scan/inventory.csv"
        f.parent.mkdir(exist_ok=True)
        f.write_text(f"file,verdict\n{self.src},chon\n", encoding="utf-8")
        d = self.api.goi("du_an", {"ten": ten})["du_lieu"]
        i = d["canh"][0]["id"]
        self.assertEqual((d["doi_ma"], d["canh_kb"], d["canh"][0]["ma_day"]), (True, [], ""))
        self.assertTrue(self.api.goi("dat_ma", {"ten": ten, "ids": [i], "ma": "a 5"})["ok"])
        self.assertTrue(self.api.goi("chon", {"ten": ten, "doi": {i: {"roll": "b"}}})["ok"])
        d = self.api.goi("du_an", {"ten": ten})["du_lieu"]
        self.assertEqual((d["canh"][0]["ma_day"], d["canh"][0]["roll"], d["canh_kb"]), ("A5", "b", [{"ma": "A5", "ten": "", "phu": False}]))
        for sai in ({"ids": [i], "ma": "///"}, {"ids": ["la"], "ma": "A1"}, {"ids": [], "ma": "A1"}):
            self.assertFalse(self.api.goi("dat_ma", {"ten": ten, **sai})["ok"], sai)
        (self.goc / ten / "Project/Docs/nhat-ky-nhap.csv").write_text("tu,den\na,b\n", encoding="utf-8")  # source đã vào dự án
        self.assertFalse(self.api.goi("dat_ma", {"ten": ten, "ids": [i], "ma": "A6"})["ok"])
        self.assertFalse(self.api.goi("chon", {"ten": ten, "doi": {i: {"roll": "a"}}})["ok"])

    def test_chon_trong_du_an(self):
        ten = self.tao()
        f = self.goc / ten / "Project/Docs/scan/inventory.csv"
        f.parent.mkdir(exist_ok=True)
        f.write_text(f"file,verdict\n{self.src},chon\n", encoding="utf-8")
        d = self.api.goi("du_an", {"ten": ten})["du_lieu"]
        self.assertTrue(d["doi_kho"])
        i = d["canh"][0]["id"]
        self.assertTrue(self.api.goi("chon", {"ten": ten, "doi": {i: {"chon": False}}})["ok"])
        self.assertIs(self.api.goi("du_an", {"ten": ten})["du_lieu"]["canh"][0]["chon"], False)
        trangthai.ghi(self.goc / ten, {**trangthai.doc(self.goc / ten), "giai_doan": "G4"})
        self.assertFalse(self.api.goi("chon", {"ten": ten, "doi": {i: {"chon": True}}})["ok"])


class TestBoCuc(Nen):
    def test_doi_ngay_ca_khi_dang_chay(self):
        self.assertEqual(self.api.goi("cau_hinh", {})["du_lieu"]["cd"]["bo_cuc"], "rap_phim")
        goc = self.api.cd["goc"]
        with self.api.dp._mot_minh():
            self.assertTrue(self.api.goi("dat_bo_cuc", {"v": "ban_dung"})["ok"])
        self.assertFalse(self.api.goi("dat_bo_cuc", {"v": "la"})["ok"])
        d = json.loads((self.t / "caidat.json").read_text(encoding="utf-8"))
        self.assertEqual((d["bo_cuc"], d["goc"]), ("ban_dung", goc))
        self.assertEqual(self.api.dp.cd["bo_cuc"], "ban_dung")

    def test_luu_cai_dat_giu_bo_cuc(self):
        self.api.goi("dat_bo_cuc", {"v": "ban_dung"})
        cd = {"skill": str(GOC_APP / "quy-trinh/skills/dung-video"), "thu_vien": str(self.t)}
        self.assertTrue(self.api.goi("luu_cai_dat", {"cd": cd})["ok"])
        self.assertEqual(self.api.cd["bo_cuc"], "ban_dung")

    def test_ban_cuoi(self):
        cd = {"skill": str(GOC_APP / "quy-trinh/skills/dung-video"), "thu_vien": str(self.t)}
        self.assertEqual(self.api.cd["ban_cuoi"], "nhanh")
        self.assertFalse(self.api.goi("luu_cai_dat", {"cd": {**cd, "ban_cuoi": "la"}})["ok"])
        self.assertTrue(self.api.goi("luu_cai_dat", {"cd": {**cd, "ban_cuoi": "ky"}})["ok"])
        self.assertEqual(self.api.dp.cd["ban_cuoi"], "ky")

    def test_tien_do_va_mau_goi_duoc(self):
        ten = self.tao()
        self.assertEqual(self.api.goi("tien_do", {"ten": ten}), {"ok": True, "du_lieu": None})
        self.assertEqual(self.api.goi("mau_canh", {"ten": ten}), {"ok": True, "du_lieu": {"canh": [], "dang_lam": False}})
        self.assertFalse(self.api.goi("mau_canh", {"ten": ten, "video": "../../x.mp4"})["ok"])

    def test_song_goi_duoc(self):
        self.assertEqual(self.api.goi("song", {"ten": self.tao()}), {"ok": True, "du_lieu": {}})


class TestXuatPhim(Nen):
    def setUp(self):
        super().setUp()
        self.ten = self.tao()
        da = self.goc / self.ten
        (da / "Project/Docs/plan_Edit_001.csv").write_text("track,file,in,out,lut,giu\nV1,../../C1.mp4,0,1,a.cube,\nV1,../../C2.mp4,0,1,,x\n", encoding="utf-8")
        (da / "Project/Docs/a.cube").write_text("LUT_3D_SIZE 2\n" + "".join(f"{r} {g} {b}\n" for b in (0, 1) for g in (0, 1) for r in (0, 1)), encoding="utf-8")
        for p in ("C1.mp4", "C2.mp4", "Export/Preview/Edit_001.mp4"):
            (da / p).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=320x180:r=30:d={2 if 'Edit' in p else 1}", "-pix_fmt", "yuv420p", str(da / p)], check=True)
        trangthai.ghi(da, {**trangthai.doc(da), "giai_doan": "G5", "trang_thai": "xong", "nhac": "da_chon"})
        self.da, self.k = da, {"ten": self.ten, "video": "Export/Preview/Edit_001.mp4"}
        self.addCleanup(self.api.hang.tat)

    def g(self, ham, **k):
        r = self.api.goi(ham, k)
        self.assertTrue(r["ok"], r)
        return r["du_lieu"]

    def test_mo_tinh_xuat_xem(self):
        d = self.g("xuat_mo", **self.k)
        self.assertEqual((d["ten"], d["ts"]["nen"], d["phim"]["thieu"]), ("Huế", "auto", []))
        self.assertGreater(self.g("xuat_tinh", **self.k, ts=d["ts"])["mb"], 0)
        self.g("xuat_them", **self.k, ts={**d["ts"], "canh": 720, "nen": "khong"}, ten_file="Huế_v01")
        self.assertFalse(self.api.goi("xoa_du_an", {"ten": self.ten})["ok"])
        het = time.time() + 60
        while self.api.hang.ban() and time.time() < het:
            time.sleep(.05)
        x = self.api.cho_doi(-1)["xuat"][0]
        self.assertEqual((x["tt"], x["loi"], x["du_an"]), ("xong", "", self.ten))
        self.g("xuat_don")
        self.assertEqual(self.api.cho_doi(-1)["xuat"], [])
        with mock.patch("os.startfile", create=True) as mo:
            self.g("xuat_xem", ten=self.ten, file=x["file"], mo=True)
        mo.assert_called_once()
        self.assertFalse(self.api.goi("xuat_xem", {"ten": self.ten, "file": str(self.src), "mo": True})["ok"])

    @unittest.skipUnless(sys.platform == "win32", "tên rút gọn 8.3 chỉ có trên Windows")
    def test_ten_rut_gon(self):
        """Folder đưa vào bằng tên rút gọn vẫn ra đường dẫn ngắn như trong plan."""
        import ctypes
        from mebo.api import _tu_docs
        dai = Path(self.da) / "Sound/Thu muc ten rat dai"
        dai.mkdir(parents=True)
        b = ctypes.create_unicode_buffer(600)
        if not ctypes.windll.kernel32.GetShortPathNameW(str(dai), b, 600) or "~" not in Path(b.value).name:
            self.skipTest("ổ này tắt tên rút gọn")
        self.assertEqual(_tu_docs(Path(b.value).parent.parent, dai / "a.wav"), "../../Sound/Thu muc ten rat dai/a.wav")
        self.assertEqual(_tu_docs(self.da, Path(b.value) / "a.wav"), "../../Sound/Thu muc ten rat dai/a.wav")

    def test_bai_trong_du_an(self):
        f = self.da / "Sound/Music/bài.wav"
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=d=2", str(f)], check=True)
        d = self.g("tep_nhac", ten=self.ten, file="Sound/Music/bài.wav", fps=[30, 1])
        self.assertEqual((d["tep"], round(d["tt"]["giay"])), ("../../Sound/Music/bài.wav", 2))
        for sai in ("C1.mp4", "Sound/Music/khong.wav", "../x.wav"):
            self.assertFalse(self.api.goi("tep_nhac", {"ten": self.ten, "file": sai, "fps": [30, 1]})["ok"], sai)

    def test_ban_nhap_chua_tao_phim(self):
        self.assertIsNone(self.g("du_an", ten=self.ten)["nhap"])
        m = self.g("mo_dung", **self.k)
        self.g("luu_dung", ten=self.ten, nhap={"ban": m["ban"], "lich": [{}], "vi": 1})
        self.assertEqual(self.g("du_an", ten=self.ten)["nhap"], self.k["video"])

    def test_nen_ky_cua_ban_truoc(self):
        self.api.cd["ban_cuoi"] = "ky"
        self.assertEqual(self.g("xuat_mo", **self.k)["ts"]["nen"], "khong")

    def test_mau_rieng(self):
        self.g("xuat_luu_mau", ten_mau=" Khách  A ", ts={"canh": 1440, "tu": 1, "den": 2})
        m = self.g("xuat_mo", **self.k)["mau"][-1]
        self.assertEqual((m["ten"], m["ts"]["canh"], m["ts"]["den"]), ("Khách A", 1440, 0))
        self.g("xuat_bo_mau", ten_mau="Khách A")
        self.assertFalse(any(m.get("rieng") for m in self.g("xuat_mo", **self.k)["mau"]))
        self.assertFalse(self.api.goi("xuat_luu_mau", {"ten_mau": " ", "ts": {}})["ok"])

    def test_clip_them_sau_khi_lam_mau(self):
        self.assertEqual(self.g("du_an", ten=self.ten)["chua_mau"], ["C2"])
        with mock.patch.object(self.api.dp, "_giao_moi") as gui:
            self.g("gui_ghi_chu", ten=self.ten, them="Chỉnh màu C2")
        self.assertEqual(gui.call_args.args[1]["giai_doan"], "G4")
        self.assertIn("Chỉnh màu C2", gui.call_args.args[2])


class TestPhienBan(Nen):
    def test_bao_ban_moi_mot_lan_va_ghi_o_may_nay(self):
        (self.t / "ban-da-xem.txt").write_text("0.0.1", encoding="utf-8")
        t = self.api.goi("tin_ban", {})["du_lieu"]
        self.assertEqual((t["phien"], t["tu"]), ((GOC_APP / "PHIEN-BAN").read_text(encoding="utf-8").strip(), "0.0.1"))
        self.assertTrue(self.api.goi("da_xem_ban", {})["ok"])
        self.assertEqual((self.t / "ban-da-xem.txt").read_text(encoding="utf-8"), t["phien"])
        self.assertIsNone(self.api.goi("tin_ban", {})["du_lieu"])

    def test_ban_nao_cung_ghi_co_gi_moi(self):
        self.assertIn(f"\n## {self.api.phien}\n- ", (GOC_APP / "CO-GI-MOI.md").read_text(encoding="utf-8"))

    def test_dang_ban_thi_khong_cap_nhat(self):
        with self.api.dp._mot_minh(), mock.patch("mebo.capnhat.cap_nhat") as c:
            self.assertFalse(self.api.goi("cap_nhat", {})["ok"])
        c.assert_not_called()

    def test_chi_mo_link_web(self):
        with mock.patch("webbrowser.open") as mo:
            for x in ("file:///C:/a.exe", "javascript:1", "https://", "https://a" + "@b.vn", "C:\\a.exe", "https://a.vn/ b"):
                self.assertFalse(self.api.goi("mo_link", {"url": x})["ok"], x)
            mo.assert_not_called()
            self.assertTrue(self.api.goi("mo_link", {"url": "https://mixkit.co/a?b=1"})["ok"])
        mo.assert_called_once_with("https://mixkit.co/a?b=1")


class TestNhac(Nen):
    def test_them_nhac(self):
        f = self.t / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=2", str(f)], check=True)
        ten = self.tao()
        self.assertEqual(self.api.goi("them_nhac", {"ten": ten, "files": [str(f)]})["du_lieu"], {"xong": ["a.wav"], "loi": []})
        d = self.api.goi("du_an", {"ten": ten})["du_lieu"]["nhac"]
        self.assertEqual((d["buoc"], [x["file"] for x in d["file"]]), (None, ["Sound/Music/a.wav"]))
        self.b = {**self.b, "ten": "Bán hàng", "thuong_mai": True}
        ten = self.tao()
        self.assertIn("quyền", self.api.goi("them_nhac", {"ten": ten, "files": [str(f)]})["loi"])
        self.assertTrue(self.api.goi("them_nhac", {"ten": ten, "files": [str(f)], "xac_nhan": True})["ok"])

    def test_sai_buoc_thi_tu_choi(self):
        ten = self.tao()
        for ham, ts in (("dung_nhac", {"files": []}), ("goi_y_lai", {}), ("chua_hop", {}), ("chon_phuong_an", {"id": "a"}), ("khong_nhac", {}), ("lam_lai_nhac", {})):
            r = self.api.goi(ham, {"ten": ten, **ts})
            self.assertFalse(r["ok"])
            self.assertNotIn("ngoài dự kiến", r["loi"])


class TestCuaSo(Nen):
    def test_toan_man_hinh_theo_video(self):
        self.assertTrue(self.api.goi("toan_man_hinh", {"bat": True})["ok"])  # chưa có cửa sổ thì bỏ qua
        self.api.cua_so = w = mock.Mock()
        for bat, lan in ((True, 1), (True, 1), (False, 2), (False, 2)):  # gọi lặp không được làm đảo ngược
            self.api.goi("toan_man_hinh", {"bat": bat})
            self.assertEqual(w.toggle_fullscreen.call_count, lan)


class TestApi(Nen):
    def test_loi_la_cau_tieng_viet(self):
        r = self.api.goi("tao", {"b": {}})
        self.assertFalse(r["ok"])
        self.assertIn("Brief còn thiếu", r["loi"])

    def test_ham_khong_cho_phep(self):
        for h in ("goi", "__init__", "_du_an", "khong_co"):
            self.assertFalse(self.api.goi(h, {})["ok"])

    def test_tham_so_sai(self):
        self.assertFalse(self.api.goi("danh_sach", {"la": 1})["ok"])

    def test_ten_du_an_la_bi_tu_choi(self):
        (self.t / "x").mkdir()
        for ten in ("../x", "", ".", "001_KhongCo_271226"):
            self.assertFalse(self.api.goi("du_an", {"ten": ten})["ok"])

    def test_danh_sach_biet_du_an_nao_vua_lam(self):
        import os
        f = self.goc / self.tao() / trangthai.APP / "trang-thai.json"
        os.utime(f, (1000, 1000))
        self.assertEqual(self.api.goi("danh_sach", {})["du_lieu"][0]["luc"], 1000)

    def test_du_an_vua_tao(self):
        d = self.api.goi("du_an", {"ten": self.tao()})["du_lieu"]
        self.assertEqual((d["trang_thai"], d["giai_doan"], d["video"], d["brief"]["ten"]), ("moi", "G0", [], "Huế"))

    def test_du_lieu_cho_giao_dien(self):
        ten = self.tao()
        x = self.api.goi("danh_sach", {})["du_lieu"][0]
        self.assertEqual((x["ten"], x["ten_goi"], x["anh"]), (ten, "Huế", None))
        d = self.api.goi("du_an", {"ten": ten})["du_lieu"]
        self.assertEqual((d["canh"], d["dai"], d["dang_hoi"]), ([], {"ban": {}, "plan": {}}, False))
        da = self.goc / ten
        trangthai.ghi(da, {**trangthai.doc(da), "trang_thai": "dang_chay", "truoc": "cho_duyet"})
        d = self.api.goi("du_an", {"ten": ten})["du_lieu"]
        self.assertEqual((d["trang_thai"], d["dang_hoi"]), ("cho_duyet", True))

    def test_ket_qua_soat_chi_hien_khi_da_xong(self):
        ten = self.tao()
        self.api.dp.cho()
        da = self.goc / ten
        for buoc, co in (("soat", False), ("sua", False), ("xong", True)):
            trangthai.ghi(da, {**trangthai.doc(da), "soat": {"buoc": buoc, "chua": "", "loi": []}})
            self.assertEqual(self.api.goi("du_an", {"ten": ten})["du_lieu"]["soat"] is not None, co, buoc)

    def test_doc_chu_chi_trong_du_an(self):
        ten = self.tao()
        self.assertIn("Brief: Huế", self.api.goi("doc_chu", {"ten": ten, "duong_dan": "Project/Docs/brief.md"})["du_lieu"])
        (self.t / "mat.txt").write_text("x")
        for x in ("../../mat.txt", str(self.t / "mat.txt"), "Project/Docs/vedit.py"):
            self.assertFalse(self.api.goi("doc_chu", {"ten": ten, "duong_dan": x})["ok"], x)

    def test_cho_doi_bao_ngay_khi_co_thay_doi(self):
        v = self.api.goi("cho_doi", {"v": -1})["du_lieu"]["v"]
        self.api._doi()
        t = time.time()
        self.assertNotEqual(self.api.goi("cho_doi", {"v": v})["du_lieu"]["v"], v)
        self.assertLess(time.time() - t, 1)

    def test_doi_goc_khi_dang_chay_bi_tu_choi(self):
        ten = self.tao()
        with mock.patch.dict(os.environ, GIA="ngu"):
            self.api.goi("chay", {"ten": ten})
        self.assertFalse(self.api.goi("luu_cai_dat", {"cd": {"goc": str(self.t)}})["ok"])
        self.api.goi("tam_dung", {"ten": ten})
        self.api.dp.cho()

    def test_luu_cai_dat_folder_khong_co(self):
        r = self.api.goi("luu_cai_dat", {"cd": {"goc": str(self.t / "khong")}})
        self.assertFalse(r["ok"])
        self.assertEqual(self.api.cd["goc"], str(self.goc))


class TestMayPhat(Nen):
    def setUp(self):
        super().setUp()
        self.ten = self.tao()
        self.mp4 = self.goc / self.ten / "Export/Preview/bản 1.mp4"
        self.mp4.write_bytes(bytes(range(256)) * 4)
        self.url, dong = mayphat.mo(self.api, GOC_APP / "ui")
        self.addCleanup(dong)
        u = urlsplit(self.url)
        self.cong, self.ma = u.port, u.path.split("/")[1]
        self.assertEqual(u.hostname, "127.0.0.1")

    def goi(self, duong, cach="GET", than=None, **h):
        c = http.client.HTTPConnection("127.0.0.1", self.cong, timeout=5)
        self.addCleanup(c.close)
        c.request(cach, duong, than, h)
        r = c.getresponse()
        return r, r.read()

    def video(self, ma=None, duoi="Export/Preview/bản 1.mp4"):
        return f"/{ma or self.ma}/du-an/{self.ten}/{quote(duoi)}"

    def test_range(self):
        r, b = self.goi(self.video(), Range="bytes=0-99")
        self.assertEqual((r.status, len(b), r.headers["Content-Range"]), (206, 100, "bytes 0-99/1024"))
        r, b = self.goi(self.video(), Range="bytes=1000-")
        self.assertEqual((r.status, b), (206, self.mp4.read_bytes()[1000:]))
        r, b = self.goi(self.video(), Range="bytes=-10")
        self.assertEqual(b, self.mp4.read_bytes()[-10:])
        self.assertEqual(self.goi(self.video(), Range="bytes=5000-")[0].status, 416)

    def test_ca_file(self):
        r, b = self.goi(self.video())
        self.assertEqual((r.status, len(b), r.headers["Accept-Ranges"]), (200, 1024, "bytes"))

    def test_thieu_ma(self):
        self.assertEqual(self.goi(self.video(ma="sai"))[0].status, 403)

    def test_ra_ngoai_du_an(self):
        (self.goc / "x.mp4").write_bytes(b"x")
        for d in ("..%2fx.mp4", "../x.mp4", "..%5cx.mp4"):
            self.assertIn(self.goi(f"/{self.ma}/du-an/{self.ten}/{d}")[0].status, (403, 404))

    def test_duoi_la(self):
        self.assertEqual(self.goi(self.video(duoi="Project/Docs/vedit.py"))[0].status, 403)

    def test_host_la(self):
        self.assertEqual(self.goi(self.video(), Host="evil.example")[0].status, 403)

    def test_goi_ham(self):
        r, b = self.goi(f"/{self.ma}/api/danh_sach", "POST", b"{}", **{"X-Mebo": "1", "Content-Type": "application/json"})
        self.assertEqual(json.loads(b)["du_lieu"][0]["ten"], self.ten)

    def test_goi_ham_thieu_dau_hieu(self):
        self.assertEqual(self.goi(f"/{self.ma}/api/danh_sach", "POST", b"{}")[0].status, 403)

    def test_co_font(self):
        r = self.goi(f"/{self.ma}/ui/font/BeVietnamPro-Regular.ttf")[0]
        self.assertEqual((r.status, r.headers["Content-Type"]), (200, "font/ttf"))

    def test_trang_co_chinh_sach_noi_dung(self):
        r, b = self.goi(f"/{self.ma}/ui/index.html")
        self.assertEqual(r.status, 200)
        self.assertIn("default-src 'none'", r.headers["Content-Security-Policy"])


class TatDotNgot(Nen):
    def test_claude_tat_theo_app(self):
        da = self.t / "da"
        da.mkdir()
        ma = ("import os,sys,time\nfrom pathlib import Path\nfrom mebo.claude_code import Luot\n"
              f"l=Luot({GIA!r},{str(da)!r},'x',lambda d:None);l.bat_dau()\nf=Path({str(da / 'pid_con.txt')!r})\n"
              "t=time.time()+10\nwhile not(f.exists() and f.read_text()) and time.time()<t: time.sleep(.05)\nos._exit(1)")
        subprocess.run([sys.executable, "-c", ma], cwd=GOC_APP, env={**os.environ, "GIA": "ngu"}, timeout=20)
        pid = int((da / "pid_con.txt").read_text())
        het = time.time() + 3
        while con_song(pid) and time.time() < het:
            time.sleep(0.05)
        self.assertFalse(con_song(pid))



class XuatProject(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.api = Api(self.t / "cd.json")
        self.api.folder = lambda ten: self.t if ten == "a" else None
        (self.t / "Export/Preview").mkdir(parents=True)
        (self.t / "Export/Preview/x.mp4").write_bytes(b"x")

    def test_xuat_bao_tien_do_roi_mo_duoc_folder(self):
        thay = []

        def gia(da, video, pm, dich, ten, bao, huy):
            bao(.5, "chep"); thay.append(self.api.dang_chep); bao(1, "xuat"); thay.append(self.api.dang_chep)
            self.assertEqual((da, video, pm, dich), (self.t, "Export/Preview/x.mp4", "CapCut", None))
            return self.t / "ra"
        with mock.patch("mebo.xuat.xuat", gia):
            r = self.api.goi("xuat", {"ten": "a", "video": "Export/Preview/x.mp4", "phan_mem": "CapCut"})
        self.assertEqual(r, {"ok": True, "du_lieu": "ra"})
        self.assertEqual([(x["phan"], x["viec"]) for x in thay], [(.5, "chep"), (1, "xuat")])
        self.assertIsNone(self.api.dang_chep)
        with mock.patch("subprocess.Popen") as p:
            self.assertTrue(self.api.goi("mo_xuat", {})["ok"])
        self.assertIn(str(self.t / "ra"), p.call_args[0][0])

    def test_loi_va_duong_dan_la(self):
        self.assertIn("kế hoạch", self.api.goi("do_xuat", {"ten": "a", "video": "Export/Preview/x.mp4"})["loi"])
        self.assertFalse(self.api.goi("xuat", {"ten": "a", "video": "../x.mp4", "phan_mem": "CapCut"})["ok"])
        self.assertFalse(self.api.goi("mo_xuat", {})["ok"])


if __name__ == "__main__":
    unittest.main()
