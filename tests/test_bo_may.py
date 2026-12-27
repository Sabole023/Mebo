import json
import os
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
            f.write_text(json.dumps({"permissions": {"allow": ["command(python)", "command(ffmpeg)"]}}), encoding="utf-8")
            self.assertEqual(agy.quyen_thieu(f), ["command(ffprobe)"])
            f.write_text("{hong", encoding="utf-8")
            self.assertEqual(agy.quyen_thieu(f), list(agy.QUYEN))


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
        self.assertEqual((b["moi"], b["doc_cache"], b["ra"], b["usd"]), (2189, 8113, 582, 0))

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

    def test_chua_dang_nhap_bao_dung_ten(self):
        with mock.patch.dict(os.environ, GIA="chua_dang_nhap"):
            t = self.chay(self.dp.chay)
        self.assertEqual(t["trang_thai"], "tam_dung")
        self.assertTrue("Antigravity" in t["thong_bao"] and "not signed in" in t["thong_bao"] and "Claude" not in t["thong_bao"])


if __name__ == "__main__":
    unittest.main()
