"""Tải phần bổ sung với máy chủ giả: không bộ test nào ở đây ra mạng."""
import hashlib
import io
import json
import re
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path
from unittest import mock

from mebo import bo_sung
from mebo.bo_sung import BoSung, LoiBoSung


class TraLoi(io.BytesIO):
    status = 200


class Tai(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        z = io.BytesIO()
        with zipfile.ZipFile(z, "w") as w:
            w.writestr("faster_whisper/__init__.py", "")
            w.writestr("../../thoat.txt", "x")
        self.file = {"exe": b"A" * 700_000, "whl": z.getvalue(), "model": b"M" * 500_000}

        def f(ten, k):
            return {"ten": ten, "url": f"https://vi-du/{k}", "sha256": hashlib.sha256(self.file[k]).hexdigest(), "co": len(self.file[k])}
        self.dm = {"auto_editor": {"ban": "1", "file": [f("auto-editor.exe", "exe")]}, "whisper": {"ban": "1", "lib": [f("a-1-py3-none-any.whl", "whl")], "cuda": [], "turbo": [f("model.bin", "model")], "small": []}}
        self.goi, self.kieu = [], "ok"
        self.enterContext(mock.patch.object(bo_sung.shutil, "which", return_value=None))

    def bo(self):
        (self.d / "dm.json").write_text(json.dumps(self.dm), encoding="utf-8")
        return BoSung(self.d, danh_muc=self.d / "dm.json", mo=self.mo, nha=self.d / "nha", nghi=0)

    def mo(self, url, tu):
        self.goi.append(tu)
        b = self.file[url.rsplit("/", 1)[1]]
        if self.kieu == "mat_mang":
            raise urllib.error.URLError("x")
        if self.kieu == "404":
            raise urllib.error.HTTPError(url, 404, "", {}, io.BytesIO())
        r = TraLoi(b[tu:])
        r.status = 206 if tu else 200
        if self.kieu == "dut" and len(self.goi) == 1:
            r = TraLoi(b[:300_000])
        if self.kieu == "khong_noi" and tu:
            r = TraLoi(b)
        return r

    def tai(self, b, ten="auto_editor", kieu="chuan"):
        b.tai(ten, kieu)
        b.cho()
        return b.loi.get(ten)

    def test_tai_xong_thi_dung_duoc_va_go_duoc(self):
        b = self.bo()
        self.assertIsNone(b.auto_editor())
        self.assertIsNone(self.tai(b))
        self.assertEqual(Path(b.auto_editor()).read_bytes(), self.file["exe"])
        self.assertEqual([p.name for p in b.goc.iterdir()], ["auto_editor"])
        self.assertTrue(b.trang_thai()["auto_editor"]["go_duoc"])
        b.go("auto_editor")
        self.assertIsNone(b.auto_editor())
        with self.assertRaises(LoiBoSung):
            b.go("auto_editor")

    def test_dut_mang_thi_tai_tiep(self):
        for kieu in ("dut", "khong_noi"):
            with self.subTest(kieu):
                self.kieu, self.goi = kieu, []
                b = self.bo()
                if kieu == "khong_noi":
                    b.go("auto_editor")
                    (b.goc / "dang-tai").mkdir()
                    (b.goc / "dang-tai" / self.dm["auto_editor"]["file"][0]["sha256"]).write_bytes(b"A" * 1000)
                self.assertIsNone(self.tai(b))
                self.assertEqual(self.goi[-1], 300_000 if kieu == "dut" else 1000)
                self.assertEqual(Path(b.auto_editor()).read_bytes(), self.file["exe"])

    def test_mat_mang_va_mat_file(self):
        b = self.bo()
        self.kieu = "mat_mang"
        self.assertIn("tải tiếp", self.tai(b))
        self.kieu = "404"
        self.assertIn("404", self.tai(b))
        self.kieu = "ok"
        self.assertIsNone(self.tai(b))

    def test_sai_ma_thi_xoa(self):
        self.dm["auto_editor"]["file"][0]["sha256"] = "0" * 64
        b = self.bo()
        self.assertIn("không khớp", self.tai(b))
        self.assertIsNone(b.auto_editor())
        self.assertEqual(list((b.goc / "dang-tai").iterdir()), [])

    def test_lon_hon_ban_da_kiem(self):
        self.dm["auto_editor"]["file"][0]["co"] = 1000
        self.assertIn("lớn hơn", self.tai(self.bo()))

    def test_het_cho(self):
        with mock.patch.object(bo_sung.shutil, "disk_usage", return_value=mock.Mock(free=1000)):
            self.assertIn("GB trống", self.tai(self.bo()))
        self.assertEqual(self.goi, [])

    def test_huy(self):
        b = self.bo()
        goc = self.mo

        def mo(url, tu):
            b.huy()
            return goc(url, tu)
        b._mo = mo
        self.assertIn("Đã dừng", self.tai(b))
        self.assertIsNone(b.dang)

    def test_whisper(self):
        b = self.bo()
        with mock.patch.object(bo_sung, "co_nvidia", return_value=False):
            self.assertIsNone(self.tai(b, "whisper", "cpu"))
            w = b.whisper()
        self.assertEqual((w["thiet_bi"], w["ten"], w["nguon"], w["dll"]), ("cpu", "turbo", "mebo", []))
        self.assertTrue((Path(w["lib"]) / "faster_whisper/__init__.py").is_file() and (Path(w["model"]) / "model.bin").is_file())
        self.assertFalse((self.d / "thoat.txt").exists() or (b.goc / "thoat.txt").exists())  # gói xấu không ghi ra ngoài được

    def test_goi_khong_chay_duoc_thi_khong_cai(self):
        z = io.BytesIO()
        with zipfile.ZipFile(z, "w") as w:
            w.writestr("faster_whisper/__init__.py", "import khong_co_that")
        self.file["whl"] = z.getvalue()
        self.dm["whisper"]["lib"][0].update(sha256=hashlib.sha256(z.getvalue()).hexdigest(), co=len(z.getvalue()))
        b = self.bo()
        self.assertIn("khong_co_that", self.tai(b, "whisper", "cpu"))
        self.assertIsNone(b.whisper())

    def test_dung_lai_ban_co_san(self):
        n = self.d / "nha"
        for f in (".venvs/faster-whisper/Scripts/python.exe", ".venvs/faster-whisper/Lib/site-packages/faster_whisper/a.py", ".venvs/faster-whisper/Lib/site-packages/nvidia/cublas/bin/a.dll",
                  ".cache/huggingface/hub/models--Systran--faster-whisper-large-v3/snapshots/abc/model.bin"):
            (n / f).parent.mkdir(parents=True, exist_ok=True)
            (n / f).touch()
        with mock.patch.dict("os.environ"), mock.patch.object(bo_sung, "co_nvidia", return_value=True):
            bo_sung.os.environ.pop("HF_HOME", None)
            t = self.bo().trang_thai()["whisper"]
        self.assertEqual((t["co"], t["ten"], t["card"], t["go_duoc"]), (True, "large-v3", True, False))

    def test_khong_co_phan_la(self):
        for a in (("khac", "chuan"), ("whisper", "chuan")):
            with self.assertRaises(LoiBoSung):
                self.bo().tai(*a)


class DanhMuc(unittest.TestCase):
    def test_chi_ba_trang_da_noi(self):
        d = json.loads(bo_sung.DANH_MUC.read_text("utf-8"))
        ds = [*d["auto_editor"]["file"], *(f for k in ("lib", "cuda", "turbo", "small") for f in d["whisper"][k])]
        self.assertGreater(len(ds), 30)
        for f in ds:
            self.assertRegex(f["url"], r"^https://(github\.com/WyattBlue/auto-editor/|files\.pythonhosted\.org/|huggingface\.co/[\w./-]+/resolve/[0-9a-f]{40}/)")
            self.assertTrue(re.fullmatch(r"[0-9a-f]{64}", f["sha256"]) and f["co"] > 0)


if __name__ == "__main__":
    unittest.main()
