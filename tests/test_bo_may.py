import json
import os
import re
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
    def test_khong_bo_may_nao_bo_qua_quyen(self):
        for cd in ({"bo_may": "claude", "claude": "x", "skill": "C:/s"}, {"bo_may": "antigravity", "agy": "x", "skill": "C:/s"}):
            l = " ".join(bo_may.chon(cd).lenh(cd, "p", Path("q.md"), None))
            for cam in ("dangerously", "bypass", "yolo", "full-access", "always-proceed"):
                self.assertNotIn(cam, l)

    def test_bo_may_la(self):
        self.assertIs(bo_may.chon({"bo_may": "khong_co"}), claude_code)
        self.assertIs(bo_may.chon({}), claude_code)

    def test_model_do_nguoi_dung_dat(self):
        cd = {"agy": "x", "agy_nhe": "nhe", "agy_nang": "", "che_do": "tiet_kiem"}
        self.assertEqual((agy.model(cd, "G0", "G1"), agy.model(cd, "G3", "G3")), ("nhe", None))
        self.assertNotIn("--model", agy.lenh(cd, None, Path("q"), None))

    def test_quyen_con_thieu(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "settings.json"
            self.assertEqual(agy.quyen_thieu(f), list(agy.QUYEN))
            f.write_text(json.dumps({"permissions": {"allow": list(agy.QUYEN[:2])}}), encoding="utf-8")
            self.assertEqual(agy.quyen_thieu(f), [agy.QUYEN[2]])
            f.write_text("{hong", encoding="utf-8")
            self.assertEqual(agy.quyen_thieu(f), list(agy.QUYEN))


    def test_mau_quyen_khong_cho_noi_lenh(self):
        """Trên Windows agy so khớp cả dòng lệnh, nên mẫu phải nhận tham số nhưng không nhận lệnh thứ hai."""
        mau = re.compile(agy.QUYEN[0].removeprefix("command(regex:").removesuffix(")"))
        for l in ("python", "python Project/Docs/vedit.py scan", 'python -c "print(\'a;b|c\')"', "python 'F:/a & b/x.py' --ten=1"):
            self.assertTrue(mau.fullmatch(l), l)
        for l in ("python -V; del x", "python -V | Out-File x", "python -V && del x", "python x > y", "python $(del x)", 'python "$(del x)"',
                  "python -V\ndel x", "pythonx", "python `del x"):
            self.assertFalse(mau.fullmatch(l), l)

    def test_readme_dua_dung_quyen(self):
        doc = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
        self.assertEqual(json.loads(re.search(r"```json\n(.*?)```", doc, re.S)[1])["permissions"]["allow"], list(agy.QUYEN))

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

    def test_mot_vong(self):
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
        self.assertTrue("Antigravity" in t["thong_bao"] and "not signed in" in t["thong_bao"] and "Claude" not in t["thong_bao"])


if __name__ == "__main__":
    unittest.main()
