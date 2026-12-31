import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mebo import antigravity as agy
from mebo import bo_may, claude_code, token_dem, trangthai
from mebo.dieuphoi import DieuPhoi

GIA = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("agy_gia.py"))]
SKILL = Path(__file__).parent.parent / "quy-trinh/skills/dung-video"


class Lenh(unittest.TestCase):
    def setUp(self):  # máy chạy thử có cài agy thật cũng không được đụng tới
        self.enterContext(mock.patch.object(agy, "cac_model", return_value=[]))

    def test_khong_bo_may_nao_bo_qua_quyen(self):
        for cd in ({"bo_may": "claude", "claude": "x", "skill": "C:/s"}, {"bo_may": "antigravity", "agy": "x", "skill": "C:/s"}):
            l = " ".join(bo_may.chon(cd).lenh(cd, "p", Path("q.md"), None))
            for cam in ("dangerously", "bypass", "yolo", "full-access", "always-proceed"):
                self.assertNotIn(cam, l)

    def test_kiem_dang_nhap_gemini(self):
        cd = {"agy": sys.executable}
        for ma, han, dat in ((0, {}, True), (1, {}, False), (1, {"seven_day": {"utilization": .1}}, True)):
            with mock.patch.object(agy.subprocess, "run", return_value=mock.Mock(returncode=ma)) as chay, mock.patch.object(agy, "han_muc", return_value=han):
                kq = agy.kiem(cd)
            self.assertEqual(chay.call_args.args[0][1:], ["login", "--status"])
            self.assertEqual((kq[1]["dat"], kq[1]["viec"]), (dat, "dang_nhap"))
        with mock.patch.object(agy, "duong", return_value=None), mock.patch.object(agy.shutil, "which", return_value=None):
            self.assertEqual([(x["dat"], x["viec"]) for x in agy.kiem({})], [(False, "tai")])
            x = agy.kiem({})[0]  # trang cài mở thẳng phần CLI; lệnh là bản cho Windows
            self.assertEqual((x["link"], x["lenh"]), ("https://antigravity.google/docs/getting-started/?tab=cli", "irm https://antigravity.google/cli/install.ps1 | iex"))

    def test_tim_agy_vua_cai(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(agy.os.environ, {"LOCALAPPDATA": t, "PATH": ""}), mock.patch("mebo.caidat._duong_windows", return_value=t + "/rieng"):
            t = Path(t)
            app, cli, rieng = t / "Programs/antigravity/Antigravity.exe", t / "agy/bin/agy.exe", t / "rieng/agy.exe"
            for p in (app, cli, rieng):
                p.parent.mkdir(parents=True)
            self.assertEqual((agy.tim({})["co"], agy.tim({})["app"]), (None, False))
            app.write_bytes(b"x")
            self.assertEqual((agy.tim({"agy": str(app)})["co"], agy.tim({})["app"]), (None, True))  # app không phải CLI
            self.assertIn(str(cli), agy.tim({})["noi"])
            rieng.write_bytes(b"x")  # cài vào folder riêng: PATH mới của Windows có, Mebo đang mở thì chưa
            self.assertEqual(Path(agy.tim({})["co"]), rieng)
            rieng.unlink()
            cli.write_bytes(b"x")
            for cu in ("", str(t / "cu/agy.exe"), str(app)):  # đường dẫn cũ trong Cài đặt không được che mất bản vừa cài
                self.assertEqual(Path(agy.duong({"agy": cu})), cli)

    def test_bo_may_la(self):
        self.assertIs(bo_may.chon({"bo_may": "khong_co"}), claude_code)
        self.assertIs(bo_may.chon({}), claude_code)

    def test_model_do_nguoi_dung_dat(self):
        cd = {"agy": "x", "agy_nhe": "nhe", "agy_nang": "", "che_do": "tiet_kiem"}
        self.assertEqual((agy.model(cd, "G0", "G1"), agy.model(cd, "G3", "G3")), ("nhe", None))
        self.assertNotIn("--model", agy.lenh(cd, None, Path("q"), None))

    def test_mau_quyen_khong_cho_noi_lenh(self):
        """Trên Windows agy so khớp cả dòng lệnh, nên mẫu phải nhận tham số nhưng không nhận lệnh thứ hai."""
        mau = re.compile(agy.QUYEN[0].removeprefix("command(regex:").removesuffix(")"))
        for l in ("python", "python Project/Docs/vedit.py scan", 'python -c "print(\'a;b|c\')"', "python 'F:/a & b/x.py' --ten=1"):
            self.assertTrue(mau.fullmatch(l), l)
        for l in ("python -V; del x", "python -V | Out-File x", "python -V && del x", "python x > y", "python $(del x)", 'python "$(del x)"',
                  "python -V\ndel x", "pythonx", "python `del x"):
            self.assertFalse(mau.fullmatch(l), l)

    def test_quyen_cap_theo_tung_lan_chay(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(agy, "CAI_DAT", Path(t) / "settings.json"):
            l = agy.lenh({"agy": "x"}, None, Path("q"))
            self.assertEqual(json.loads(l[l.index("--settings") + 1]), {"permissions": {"allow": list(agy.QUYEN)}})
            self.assertFalse(agy.CAI_DAT.exists())  # không ghi gì vào máy người dùng
            agy.CAI_DAT.write_text(json.dumps({"model": "m", "permissions": {"allow": ["read_url(a.com)", agy.QUYEN[0]], "deny": ["command(git)"]}}), encoding="utf-8")
            l = agy.lenh({"agy": "x"}, None, Path("q"))
            d = json.loads(l[l.index("--settings") + 1])
            self.assertEqual(d, {"permissions": {"allow": ["read_url(a.com)", *agy.QUYEN], "deny": ["command(git)"]}})  # điều họ cấm vẫn cấm
            agy.CAI_DAT.write_text("{hong", encoding="utf-8")
            self.assertIn("--settings", agy.lenh({"agy": "x"}, None, Path("q")))
            self.assertNotIn("--settings", agy.lenh_nhe({"agy": "x"}))  # đọc nhanh không cần chạy lệnh nào

    HAN = {"command": {"data": {"groups": [
        {"name": "Claude Models", "buckets": [{"window": "weekly", "remaining_fraction": 0.1, "reset_time": "x"}]},
        {"name": "Gemini Models", "buckets": [{"window": "weekly", "remaining_fraction": 0.4714, "reset_time": "2027-01-03T07:26:59Z"},
                                              {"id": "gemini-5h", "window": "5-hour", "remaining_fraction": 0.9, "reset_time": "2026-12-28T12:00:00Z"}]}]}}}

    def test_doc_han_muc(self):
        d = agy.doc_han(self.HAN)
        self.assertEqual(d, {"seven_day": {"utilization": 0.5286, "resets_at": "2027-01-03T07:26:59Z"}, "five_hour": {"utilization": 0.1, "resets_at": "2026-12-28T12:00:00Z"}})
        for la in ({}, {"command": None}, {"command": {"data": {"groups": [{"name": "Gemini", "buckets": [{"window": "weekly", "remaining_fraction": "x"}]}]}}}, []):
            self.assertEqual(agy.doc_han(la), {}, la)

    def test_doan_loi(self):
        het, con = {"seven_day": {"utilization": 1.0}}, {"seven_day": {"utilization": 0.5}}
        self.assertEqual(agy.doan_loi("lỗi gì đó", het), "het_han_muc")
        self.assertEqual(agy.doan_loi("RESOURCE_EXHAUSTED: weekly limit reached", {}), "het_han_muc")
        self.assertEqual(agy.doan_loi("authentication required", {}), "chua_dang_nhap")
        self.assertEqual(agy.doan_loi("not signed in", con), "chua_dang_nhap")
        self.assertIsNone(agy.doan_loi("mạng đứt", con))

    def test_tu_chon_model(self):
        co = ["gemini-helium-high", "gemini-helium-medium", "gemini-4-hydrogen-high"]
        with mock.patch.object(agy, "cac_model", return_value=co):
            m = lambda tu, den, **k: agy.model({"agy": "x", **k}, tu, den)
            self.assertEqual((m("G0", "G1"), m("G2", "G3"), m("G4", "G4"), m("G5", "G5")), ("gemini-helium-medium", "gemini-helium-high", "gemini-helium-high", "gemini-helium-medium"))
            self.assertEqual(m("G1", "G1", che_do="chat_luong"), "gemini-helium-high")
            self.assertEqual((m("G1", "G1", agy_nhe="cua-toi"), agy.model_nhe({"agy": "x"})), ("cua-toi", "gemini-helium-medium"))
            self.assertEqual({m(g, g, che_do="nhe") for g in ("G0", "G3", "G4")}, {"gemini-helium-medium"})
            cl = {"agy": "x", "che_do": "chat_luong"}
            self.assertEqual(agy.model_nhe(cl), "gemini-helium-high")
            l = agy.lenh_soat(cl)
            self.assertEqual((l[l.index("--mode") + 1], l[l.index("--model") + 1]), ("plan", "gemini-helium-high"))
        with mock.patch.object(agy, "cac_model", return_value=["ten-moi"]):
            self.assertIsNone(agy.model({"agy": "x"}, "G3", "G3"))  # không có thì để agy tự chọn

    def test_ten_cong_cu(self):
        def buoc(ten, **ts):
            return agy.Dich()({"event": "step_update", "step_update": {"step_index": 1, "state": "DONE", "step_type": "tool", "tool_name": ten, "tool_info": {"parameters": ts}}})[0]["message"]["content"][0]
        self.assertEqual(buoc("read_file", Path="C:/a/x.md"), {"type": "tool_use", "name": "Read", "input": {"file_path": "C:/a/x.md"}})
        self.assertEqual(buoc("search_web", query="nhạc"), {"type": "tool_use", "name": "WebSearch", "input": {"query": "nhạc"}})
        self.assertEqual(buoc("write_to_file", TargetFile="a/plan.csv")["name"], "Write")
        self.assertEqual(buoc("cong_cu_la")["name"], "cong_cu_la")

    def test_ghi_file_trong_du_an_khong_can_hoi(self):
        l = agy.lenh({"agy": "x"}, None, Path("q"))
        self.assertEqual(l[l.index("--mode") + 1], "accept-edits")

    def test_tim_o_cho_cai_mac_dinh(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, LOCALAPPDATA=t), mock.patch.object(agy.shutil, "which", return_value=None):
            self.assertIsNone(agy.duong({}))
            p = Path(t) / "agy/bin/agy.exe"
            p.parent.mkdir(parents=True)
            p.write_bytes(b"")
            self.assertEqual(agy.duong({}), str(p))

    def test_buoc_bi_chan(self):
        d = agy.Dich()
        ra = d({"event": "step_update", "step_update": {"step_index": 2, "state": "ERROR", "step_type": "tool", "tool_name": "run_command",
                "tool_info": {"name": "run_command", "parameters": {"CommandLine": "del x"},
                              "error": {"type": "TOOL_ERROR", "message": "permission check failed for unsandboxed \"del x\": user denied permission"}}}})
        self.assertEqual(ra[0]["message"]["content"][0]["input"], {"command": "del x"})
        cuoi = d({"event": "result", "result": {"status": "SUCCESS", "response": ""}})[0]
        self.assertEqual(cuoi["permission_denials"], [{"tool_name": "run_command", "tool_input": {"CommandLine": "del x"}}])


class Vong(unittest.TestCase):
    def setUp(self):
        t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (t / "goc").mkdir()
        self.src = t / "a.mp4"
        self.src.write_bytes(b"goc")
        self.cd = {"goc": str(t / "goc"), "skill": str(SKILL), "thu_vien": "F:/_ThuVien", "agy": "x", "bo_may": "antigravity"}
        self.dp = self.tao_dp(self.cd)
        self.da = self.dp.tao({"ten": "Huế", "phan_mem": "Premiere", "muc_duyet": 6, "the_loai": "vlog", "noi_dang": "TikTok", "ty_le": "9:16",
                               "thoi_luong": "60s", "source": [str(self.src)], "da_sao_luu": True, "thuong_mai": False})

    def tao_dp(self, cd):
        return DieuPhoi(cd, lambda: None, tao_lenh=lambda cd, ss, qu, m: GIA + (["--conversation", ss] if ss else []))

    def chay(self, ham, *a, **k):
        ham(self.da, *a, **k)
        self.dp.cho()
        return trangthai.doc(self.da)

    def nhan(self):
        return [json.loads(x) for x in (self.da / "nhan.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_ban_gon(self):
        """Tiết kiệm token: hướng dẫn đã lọc nằm ngay trong lời giao, chỉ gửi ở đầu phiên."""
        self.chay(self.dp.chay)
        self.chay(self.dp.tra_loi, {}, "sửa", duyet=False)
        a, b = (x["nhan"] for x in self.nhan())
        self.assertTrue("# Kho tàng cho phim này" in a and "# Mục còn lại" in a and "Làm Giai đoạn 0" in a.split("# Việc được giao")[1])
        self.assertNotIn("Đọc trọn Project/Docs/quy-trinh", a)
        self.assertNotIn("# Kho tàng cho phim này", b)
        self.assertTrue((self.da / "Project/Docs/app/huong-dan-G0.md").exists())

    def test_kho_tang_rieng_thieu_muc_thi_doc_du(self):
        k = Path(self.enterContext(tempfile.TemporaryDirectory())) / "s"
        shutil.copytree(SKILL, k)
        (k / "kho-tang/4-cac-thay-khac.md").write_text("# Khác", encoding="utf-8")
        self.dp = self.tao_dp({**self.cd, "skill": str(k)})
        self.chay(self.dp.chay)
        self.assertIn("Đọc trọn Project/Docs/quy-trinh", self.nhan()[0]["nhan"])

    def test_mot_vong(self):
        self.dp = self.tao_dp({**self.cd, "che_do": "chat_luong"})
        t = self.chay(self.dp.chay)
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["session_id"], t["phien_may"]), ("cho_duyet", "G0", "hoi-thoai-1", "antigravity"))
        n = self.nhan()[0]["nhan"]
        self.assertTrue("Project/Docs/quy-trinh/SKILL.md" in n and "quy-uoc-app.md" in n and not n.startswith("/"))
        self.assertTrue((self.da / "Project/Docs/quy-trinh/kho-tang/1-tong-quan.md").exists())
        self.assertTrue((self.da / "Project/Docs/quy-trinh/quy-uoc-app.md").exists())
        self.assertEqual(list(self.dp.nhat_ky[self.da.name]), ["python Project/Docs/vedit.py scan", "Đang làm"])

    def test_token(self):
        self.chay(self.dp.chay)
        b = token_dem.bang(self.da)["tong"]
        self.assertEqual((b["moi"], b["doc_cache"], b["ra"], b["usd"]), (10302, 8113, 582, 0))

    def test_sua_thi_noi_lai_hoi_thoai(self):
        self.chay(self.dp.chay)
        self.chay(self.dp.tra_loi, {}, "sửa", duyet=False)
        n = self.nhan()[-1]
        self.assertTrue(n["resume"] and "quy-trinh/SKILL.md" not in n["nhan"])

    def test_doi_bo_may_thi_phien_moi(self):
        self.chay(self.dp.chay)
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "phien_may": "claude"})
        self.chay(self.dp.tra_loi, {}, "sửa", duyet=False)
        self.assertFalse(self.nhan()[-1]["resume"])

    def test_bi_chan_thi_lam_tiep_khong_can_lenh_do(self):
        with mock.patch.dict(os.environ, GIA="bi_chan"):
            t = self.chay(self.dp.chay)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G0"))
        n = self.nhan()
        self.assertEqual([x["resume"] for x in n], [False, True])
        self.assertIn("Get-ChildItem Project", n[1]["nhan"])
        self.assertEqual(token_dem.bang(self.da)["tong"]["ra"], 2 * 582)

    def test_bi_chan_mai_thi_dung_va_noi_ro(self):
        with mock.patch.dict(os.environ, GIA="bi_chan_mai"):
            t = self.chay(self.dp.chay)
        self.assertEqual((t["trang_thai"], len(self.nhan())), ("loi", 4))
        self.assertIn("Get-ChildItem Project", t["thong_bao"])

    def test_chua_dang_nhap_bao_dung_ten(self):
        with mock.patch.dict(os.environ, GIA="chua_dang_nhap"):
            t = self.chay(self.dp.chay)
        self.assertEqual(t["trang_thai"], "tam_dung")
        self.assertTrue("Antigravity CLI chưa đăng nhập" in t["thong_bao"] and "Claude" not in t["thong_bao"], t["thong_bao"])

    def test_het_han_muc_bao_gio_co_lai_va_giu_viec(self):
        self.dp._hoi_han = lambda: {"seven_day": {"utilization": 1.0, "resets_at": "2027-01-03T07:26:59Z"}}
        with mock.patch.dict(os.environ, GIA="loi_la"):
            t = self.chay(self.dp.chay)
        self.assertEqual(t["trang_thai"], "tam_dung")
        self.assertTrue("hạn mức gói Antigravity" in t["thong_bao"] and "Có lại lúc" in t["thong_bao"] and "3/1" in t["thong_bao"], t["thong_bao"])
        self.assertTrue(t["viec"])
        self.dp._hoi_han = lambda: {"seven_day": {"utilization": 0.0}}
        self.assertEqual(self.chay(self.dp.chay)["trang_thai"], "cho_duyet")

    def test_chat_khong_kem_duong_dan_file(self):
        """Gemini hay viết tên file thành link file:///, trong khung chat chỉ còn là chữ dài."""
        self.chay(self.dp.chay)
        with mock.patch.dict(os.environ, GIA="link_file"):
            self.chay(self.dp.hoi, "đổi gì rồi?")
        self.assertEqual(self.dp.hoi_dap(self.da)[-1]["chu"], "Đã sửa dan-y.md, xem https://a.example/x")

    def test_xong_luot_thi_hoi_lai_han_muc(self):
        self.dp._hoi_han = lambda: {"seven_day": {"utilization": 0.25}}
        self.chay(self.dp.chay)
        self.dp._luong_han.join(5)
        self.assertEqual(self.dp.han_muc, {"seven_day": {"utilization": 0.25}})

    def test_hoi_han_muc_loi_thi_van_chay(self):
        def hong():
            raise OSError("mất mạng")
        self.dp._hoi_han = hong
        self.assertEqual(self.chay(self.dp.chay)["trang_thai"], "cho_duyet")
        with mock.patch.dict(os.environ, GIA="loi_la"):
            self.assertIn("lỗi lạ", self.chay(self.dp.tra_loi, {}, "sửa", duyet=False)["thong_bao"])


if __name__ == "__main__":
    unittest.main()
