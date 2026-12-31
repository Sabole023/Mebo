"""Bảng giai đoạn trong SKILL.md, danh sách bắt buộc của kiem_kho_tang.py và folder kho-tang phải khớp nhau."""
import re
import shutil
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
        bang = {g: tuple(map(int, re.findall(r"\d+", so))) for so, g in re.findall(r"^\| \d\. [^|]+\|[^|]+\| ([\d, ]+) \| (G\d) \|", self.skill, re.M)}
        self.assertEqual(bang, k.CAN)

    def test_du_file(self):
        co = sorted((f.name for f in (GOC / "kho-tang").glob("[0-9]*-*.md")), key=lambda x: int(x.split("-")[0]))
        self.assertEqual(co, re.findall(r"^\| \d+ \| `([^`]+)`", self.skill, re.M))
        self.assertEqual({int(x.split("-")[0]) for x in co}, set().union(*k.CAN.values(), *k.HAI.values(), *k.RECAP.values()))

    def test_quy_trinh_dung_nhac_du_file(self):
        dau = (GOC / "quy-trinh/3-dung.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(tuple(map(int, re.findall(r"kho-tang/(\d+)-", dau))), k.CAN["G3"] + k.HAI["G3"] + k.RECAP["G3"])

    def test_thieu_file_8_thi_chua_qua_cong(self):
        muc = {1: "Nhịp cắt và cách nối", 3: "Lọc clip", 4: "Biết lúc nào nên cắt", 5: "Món đồ mở ra ký ức", 6: "Âm thanh", 8: "Bỏ đoạn máy đang tìm khung", 10: "Bảng ý sang cú máy"}
        dong = {n: f"| G3 | {n} | {m} | Shot 1 đến 9, từ 0:00 đến 0:21 |" for n, m in muc.items()}
        with tempfile.TemporaryDirectory() as t:
            so = Path(t) / "so.md"
            for bo, ma in ((8, 1), (None, 0)):
                so.write_text("\n".join(d for n, d in dong.items() if n != bo), encoding="utf-8")
                r = subprocess.run([sys.executable, str(GOC / "scripts/kiem_kho_tang.py"), "G3", str(so), str(GOC / "kho-tang")], capture_output=True)
                self.assertEqual(r.returncode, ma, r.stdout.decode("utf-8"))


    def test_phim_hai_can_file_9(self):
        """Chỉ khi thể loại trong brief có Hài; kho tàng riêng chưa có file 9, 10 thì không đòi."""
        dong = "".join(f"| G2 | {n} | {m} | Shot 1 đến 9, từ 0:00 đến 0:21 |\n" for n, m in ((1, "Góc máy đáng quay"), (4, "Biến một cảnh"), (10, "Bảng ý sang cú máy")))
        with tempfile.TemporaryDirectory() as t:
            so, brief = Path(t) / "so.md", Path(t) / "brief.md"
            so.write_text(dong, encoding="utf-8")
            chay = lambda kho=GOC / "kho-tang": subprocess.run([sys.executable, str(GOC / "scripts/kiem_kho_tang.py"), "G2", str(so), str(kho)], capture_output=True).returncode
            for the, ma in (("Vlog", 0), ("Vlog, Recap", 1), ("Tổng kết năm", 1), ("Vlog + Hài", 1), ("Hài", 1), ("Phim hài hước", 1)):
                brief.write_text(f"## Video\n- Thể loại: {the}\n- Ghi chú: hài\n", encoding="utf-8")
                self.assertEqual(chay(), ma, the)
            so.write_text(dong + "| G2 | 9 | Đánh dấu miếng hài | Miếng 1 ở 0:12, gài bằng cảnh 3 |\n", encoding="utf-8")
            self.assertEqual(chay(), 0)
            shutil.copytree(GOC / "kho-tang", Path(t) / "k", ignore=shutil.ignore_patterns("9-*", "1[01]-*"))
            so.write_text("".join(dong.splitlines(True)[:2]), encoding="utf-8")
            self.assertEqual(chay(Path(t) / "k"), 0)


if __name__ == "__main__":
    unittest.main()
