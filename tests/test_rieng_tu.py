"""Dữ liệu của mỗi máy ở yên trên máy đó: Mebo chỉ ra mạng để hỏi và tải bản mới, tải phần bổ sung người dùng bấm, thử link nghe nhạc, và đọc link hiệu ứng người dùng dán."""
import re
import unittest
from pathlib import Path
from unittest import mock

from mebo import capnhat

GOC = Path(__file__).parent.parent


class RiengTu(unittest.TestCase):
    def test_chi_bon_module_ra_mang(self):
        mang = r"^\s*(?:import|from)\s+(?:urllib\.request|http\.client|socket|ssl|ftplib|smtplib|requests|httpx|aiohttp|websocket)"
        co = {p.name for p in [*(GOC / "mebo").glob("*.py"), GOC / "mebo.pyw"] if re.search(mang, p.read_text(encoding="utf-8"), re.M)}
        self.assertEqual(co, {"bo_sung.py", "capnhat.py", "nhac.py", "hocfx.py"})  # hocfx.py chỉ đọc link công khai người dùng dán, xem tests/test_hocfx.py; bo_sung.py chỉ tải khi bấm, xem tests/test_bo_sung.py; nhac.py chỉ thử link nghe nhạc, xem tests/test_nhac.py

    def test_trang_khong_goi_ra_ngoai(self):
        for f in ("app.js", "nhac.js", "index.html", "app.css"):
            self.assertNotRegex((GOC / "ui" / f).read_text(encoding="utf-8").replace("http://www.w3.org/2000/svg", ""), r"https?://\w")
        self.assertIn("connect-src 'self'", (GOC / "mebo/mayphat.py").read_text(encoding="utf-8"))

    def test_hoi_ban_moi_khong_gui_gi_kem(self):
        with mock.patch("urllib.request.urlopen") as mo:
            mo.return_value.__enter__.return_value.read.return_value = b""
            mo.return_value.__enter__.return_value.geturl.return_value = "https://github.com/Sabole023/Mebo/releases/tag/v0.0.1"
            capnhat._tai("https://github.com/Sabole023/Mebo/releases/latest")
        self.assertEqual(mo.call_args.args, ("https://github.com/Sabole023/Mebo/releases/latest",))
        self.assertEqual(set(mo.call_args.kwargs), {"timeout"})

    def test_cap_nhat_khong_dung_toi_file_rieng(self):
        self.assertLessEqual({"caidat.json", "nhap.json", "ban-da-xem.txt", "thoi-gian.json", "han-muc.json", "ho-so-nguoi-dung.md", "NHAT-KY.md"}, capnhat.RIENG)


if __name__ == "__main__":
    unittest.main()