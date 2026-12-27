"""Bảng giai đoạn trong SKILL.md, danh sách bắt buộc của kiem_kho_tang.py và folder kho-tang phải khớp nhau."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GOC = Path(__file__).parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import kiem_kho_tang as k


class Khop(unittest.TestCase):
    def setUp(self):
        self.skill = (GOC / "SKILL.md").read_text(encoding="utf-8")

    def test_bang_giai_doan(self):
        bang = {g: tuple(map(int, re.findall(r"\d", so))) for so, g in re.findall(r"^\| \d\. [^|]+\|[^|]+\| ([\d, ]+) \| (G\d) \|", self.skill, re.M)}
        self.assertEqual(bang, k.CAN)

    def test_du_file(self):
        co = sorted(f.name for f in (GOC / "kho-tang").glob("[0-9]-*.md"))
        self.assertEqual(co, re.findall(r"^\| \d \| `([^`]+)`", self.skill, re.M))
        self.assertEqual({int(x[0]) for x in co}, set().union(*k.CAN.values()))

    def test_quy_trinh_dung_nhac_du_file(self):
        dau = (GOC / "quy-trinh/3-dung.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(tuple(map(int, re.findall(r"kho-tang/(\d)-", dau))), k.CAN["G3"])

    def test_thieu_file_8_thi_chua_qua_cong(self):
        muc = {1: "Nhịp cắt và cách nối", 3: "Lọc clip", 4: "Biết lúc nào nên cắt", 5: "Món đồ mở ra ký ức", 6: "Âm thanh", 8: "Bỏ đoạn máy đang tìm khung"}
        dong = {n: f"| G3 | {n} | {m} | Shot 1 đến 9, từ 0:00 đến 0:21 |" for n, m in muc.items()}
        with tempfile.TemporaryDirectory() as t:
            so = Path(t) / "so.md"
            for bo, ma in ((8, 1), (None, 0)):
                so.write_text("\n".join(d for n, d in dong.items() if n != bo), encoding="utf-8")
                r = subprocess.run([sys.executable, str(GOC / "scripts/kiem_kho_tang.py"), "G3", str(so), str(GOC / "kho-tang")], capture_output=True)
                self.assertEqual(r.returncode, ma, r.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()