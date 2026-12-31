import ctypes
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from mebo import claude_code as cc

GIA = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("claude_gia.py"))]
CD = {"claude": "C:/x/claude.exe", "skill": "C:/s/dung-video", "thu_vien": "F:/_ThuVien"}


def con_song(pid, cho_ms=0):
    k = ctypes.windll.kernel32
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x00100000, False, pid)
    if not h:
        return False
    song = k.WaitForSingleObject(ctypes.c_void_p(h), cho_ms) == 258
    k.CloseHandle(ctypes.c_void_p(h))
    return song


class Lenh(unittest.TestCase):
    def test_khong_bo_qua_quyen(self):
        l = cc.lenh(CD, None, Path("q.md"))
        self.assertFalse([x for x in l if "dangerously" in x or "bypass" in x])
        self.assertIn("dontAsk", l)

    def test_khong_nap_ket_noi_cua_tai_khoan(self):
        self.assertIn("--strict-mcp-config", cc.lenh(CD, None, Path("q.md")))

    def test_chi_ghi_trong_du_an(self):
        q = cc.lenh(CD, None, Path("q.md"))
        q = q[q.index("--allowedTools") + 1].split(",")
        self.assertIn("Edit(./**)", q)
        self.assertNotIn("Edit", q)
        self.assertNotIn("Write", q)

    def test_model(self):
        l = cc.lenh(CD, None, Path("q.md"), "sonnet")
        self.assertEqual(l[l.index("--model") + 1], "sonnet")
        self.assertNotIn("--model", cc.lenh(CD, None, Path("q.md")))

    def test_model_theo_giai_doan(self):
        g = ["G0", "G1", "G2", "G3", "G4", "G5"]
        self.assertEqual([cc.model({"che_do": "tiet_kiem"}, x, x) for x in g], ["sonnet"] * 3 + ["opus"] * 2 + ["sonnet"])
        self.assertEqual({cc.model({"che_do": "chat_luong"}, x, x) for x in g}, {"opus"})
        self.assertEqual([cc.model({"che_do": "tiet_kiem"}, a, b) for a, b in (("G0", "G1"), ("G2", "G3"), ("G4", "G5"))],
                         ["sonnet", "opus", "opus"])

    def test_muc_nhe(self):
        cd = {"che_do": "nhe"}
        self.assertEqual({cc.model(cd, x, y) for x in ("G0", "G3", "G4") for y in ("G4", "G5")}, {"sonnet"})
        self.assertEqual((cc.model_nhe(cd), cc.muc(cd), cc.moi_truong(cd)), ("haiku", None, {}))

    def test_ten_goi_bo_het_phan_rieng_tu(self):
        d = lambda **k: cc._doc_goi(json.dumps({"loggedIn": True, "authMethod": "claude.ai", "email": "a@b.c", "orgName": "X", **k}).encode())
        self.assertEqual((d(subscriptionType="pro"), d(subscriptionType="Max"), d(authMethod="api_key"), d()), ("pro", "max", "api", ""))
        self.assertEqual((d(loggedIn=False, subscriptionType="pro"), d(subscriptionType="a@b.c"), cc._doc_goi(b"hong"), cc._doc_goi(b"[]")), ("", "", "", ""))

    def test_muc_suy_nghi(self):
        """Tiết kiệm chạy y như cũ; chất lượng nghĩ kỹ hơn; bản Claude Code cũ chưa có lựa chọn này thì chạy như thường."""
        cl, tk = {**CD, "che_do": "chat_luong"}, {**CD, "che_do": "tiet_kiem"}
        with mock.patch.object(cc, "co_muc", return_value=True):
            self.assertEqual((cc.muc(tk), cc.muc(cl)), (None, "high"))
            self.assertNotIn("--effort", cc.lenh(tk, None, Path("q.md"), "opus"))
            l = cc.lenh(cl, "abc", Path("q.md"), "opus", "high")
            self.assertEqual(l[l.index("--effort") + 1], "high")
            l = cc.lenh_nhe(cl)
            self.assertEqual((l[l.index("--model") + 1], l[l.index("--effort") + 1]), ("sonnet", "medium"))
            l = cc.lenh_nhe(tk)
            self.assertEqual((l[l.index("--model") + 1], "--effort" in l), ("haiku", False))
            l = cc.lenh_soat(cl)
            self.assertEqual((l[l.index("--model") + 1], l[l.index("--effort") + 1], l[l.index("--tools") + 1]), ("opus", "high", "Read"))
        with mock.patch.object(cc, "co_muc", return_value=False):
            self.assertIsNone(cc.muc(cl))
            self.assertNotIn("--effort", cc.lenh_soat(cl))

    def test_hoi_claude_code_co_muc_suy_nghi_khong(self):
        with tempfile.TemporaryDirectory() as t:
            for ten, chu, co in (("moi", "  --effort <level>  Effort", True), ("cu", "  --model <m>", False)):
                f = Path(t) / f"{ten}.cmd"
                f.write_text(f"@echo {chu.replace('<', '^<').replace('>', '^>')}\n", encoding="ascii")
                self.assertEqual(cc.co_muc({"claude": str(f)}), co, ten)
        with mock.patch.object(cc, "duong_claude", return_value=None):
            self.assertFalse(cc.co_muc({}))

    def test_khong_am_tham_doi_model(self):
        self.assertEqual(cc.moi_truong({"che_do": "chat_luong"}), {"CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK": "1"})
        self.assertEqual(cc.moi_truong({"che_do": "tiet_kiem"}), {})

    def test_quy_trinh_dong_goi_san(self):
        with tempfile.TemporaryDirectory() as t:
            g = Path(t) / "quy-trinh"
            (g / ".claude-plugin").mkdir(parents=True)
            (g / ".claude-plugin/plugin.json").write_text('{"name": "mebo"}', encoding="utf-8")
            cd = {**CD, "skill": str(g / "skills/dung-video")}
            nha = Path(t) / "nha"
            nha.mkdir()
            with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(nha)):
                l = cc.lenh(cd, None, Path("q.md"))
                self.assertEqual(cc.ten_skill(cd), "/mebo:dung-video")
                self.assertIn(str(g), l)
                self.assertEqual(l[l.index("--setting-sources") + 1], "project")
                for chu in ('{"permissions": {"deny": ["Bash"]}}', '{"hooks": {"Stop": []}}', "{hong"):
                    (nha / "settings.json").write_text(chu, encoding="utf-8")
                    self.assertNotIn("--setting-sources", cc.lenh(cd, None, Path("q.md")))
                (nha / "settings.json").write_text('{"theme": "dark"}', encoding="utf-8")
                self.assertIn("--setting-sources", cc.lenh(cd, None, Path("q.md")))

    def test_quy_trinh_rieng_cua_nguoi_dung(self):
        self.assertEqual(cc.ten_skill(CD), "/dung-video")
        self.assertNotIn("--setting-sources", cc.lenh(CD, None, Path("q.md")))

    def test_resume(self):
        l = cc.lenh(CD, "abc", Path("q.md"))
        self.assertEqual(l[l.index("--resume") + 1], "abc")
        self.assertNotIn("--resume", cc.lenh(CD, None, Path("q.md")))


class ChayLuot(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory())) / "001_Huế (thử) 1"
        self.da.mkdir()
        self.sk = []

    def chay(self, gia, nhan="Làm cổng G0"):
        with mock.patch.dict(os.environ, GIA=gia):
            l = cc.Luot(GIA, self.da, nhan, self.sk.append)
            l.bat_dau()
        return l

    def test_loi_nhan_toi_nguyen_ven(self):
        nhan = 'Dòng 1 "ngoặc" & %PATH%\nDòng 2: cổng G0, Đại Nội'
        self.chay("ok", nhan).cho()
        self.assertEqual(json.loads((self.da / "nhan.jsonl").read_text(encoding="utf-8"))["nhan"], nhan)

    def test_ket_qua_tot(self):
        k = self.chay("ok").cho()
        self.assertEqual((k.loi, k.session_id, k.van_ban), (None, "phien-1", "Xong"))
        self.assertEqual(k.han_muc["five_hour"]["utilization"], 0.41)

    def test_dong_khong_phai_json(self):
        self.assertIsNone(self.chay("rac").cho().loi)

    def test_het_han_muc(self):
        k = self.chay("het_han_muc").cho()
        self.assertEqual((k.loi, k.session_id), ("het_han_muc", "phien-1"))

    def test_chua_dang_nhap(self):
        self.assertEqual(self.chay("chua_dang_nhap").cho().loi, "chua_dang_nhap")

    def test_chuong_trinh_khong_ton_tai(self):
        l = cc.Luot([str(self.da / "khong-co.exe")], self.da, "x", self.sk.append)
        l.bat_dau()
        self.assertEqual(l.cho().loi, "khong_mo_duoc")

    def test_dung_ca_tien_trinh_con(self):
        l = self.chay("ngu")
        f = self.da / "pid_con.txt"
        het = time.time() + 10
        while not (f.exists() and f.read_text()) and time.time() < het:
            time.sleep(0.05)
        pid = int(f.read_text())
        self.assertTrue(con_song(pid))
        t = time.time()
        l.dung()
        self.assertEqual(l.cho().loi, "bi_dung")
        self.assertLess(time.time() - t, 5)
        self.assertFalse(con_song(pid, 2000))  # Windows tắt tiến trình không tức thì

    def test_khong_de_lai_tien_trinh_mo_coi(self):
        t = time.time()
        k = self.chay("mo_coi").cho()
        self.assertIsNone(k.loi)
        self.assertLess(time.time() - t, 8)
        self.assertFalse(con_song(int((self.da / "pid_con.txt").read_text()), 2000))

    def test_mo_ta_su_kien(self):
        self.chay("ok").cho()
        self.assertEqual([x for x in map(cc.mo_ta, self.sk) if x], ["Đọc brief.md"] * 2)


if __name__ == "__main__":
    unittest.main()
