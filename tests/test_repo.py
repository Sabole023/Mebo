import tempfile
import unittest
from pathlib import Path

from cong_cu import kiem_repo


class KiemRepo(unittest.TestCase):
    def test_bat_thong_tin_rieng(self):
        with tempfile.TemporaryDirectory() as t:
            g = Path(t)
            for ten, chu in (("a.md", "liên hệ ai.do" + "@gmail.com"), ("b.py", "C:" + "\\Users\\an\\x"), ("c.txt", "sk-" + "ant-api03-abcdefghijklmnop"),
                             ("d.txt", "AIza" + "S" * 35), ("caidat.json", "{}"), ("ho-so-nguoi-dung.md", "x"), ("tot.md", "chữ thường")):
                (g / ten).write_text(chu, encoding="utf-8")
            loi = kiem_repo.kiem(g, [p.relative_to(g).as_posix() for p in g.iterdir()])
            self.assertEqual(sorted(x.split(":")[0] for x in loi), ["a.md", "b.py", "c.txt", "caidat.json", "d.txt", "ho-so-nguoi-dung.md"])

    def test_repo_nay_sach(self):
        g = Path(__file__).parent.parent
        self.assertEqual(kiem_repo.kiem(g, kiem_repo.se_dua_len(g)), [])


if __name__ == "__main__":
    unittest.main()
