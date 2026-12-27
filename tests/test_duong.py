import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mebo import caidat


class ThemDuong(unittest.TestCase):
    def chay(self, co_python: bool, may: str) -> list[str]:
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, {"PATH": r"C:\a;C:\b", "NHA_THU": r"C:\nha"}):
            if co_python:
                (Path(t) / "python").mkdir()
                (Path(t) / "python/python.exe").touch()
            caidat.them_duong(Path(t), may)
            return [x.replace(t, "MEBO") for x in os.environ["PATH"].split(";")]

    def test_python_kem_dung_dau(self):
        self.assertEqual(self.chay(True, "")[:3], [r"MEBO\python", r"MEBO\python\Scripts", r"C:\a"])

    def test_khong_co_python_kem_thi_giu_nguyen(self):
        self.assertEqual(self.chay(False, ""), [r"C:\a", r"C:\b"])

    def test_them_duong_moi_cua_windows_khong_lap(self):
        self.assertEqual(self.chay(False, r"c:\A\;%NHA_THU%\bin;;C:\moi"), [r"C:\a", r"C:\b", r"C:\nha\bin", r"C:\moi"])


if __name__ == "__main__":
    unittest.main()