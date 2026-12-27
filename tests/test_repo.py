import json
import re
import tempfile
import unittest
from pathlib import Path

from cong_cu import kiem_repo
from mebo import trangthai


class KiemRepo(unittest.TestCase):
    def test_bat_thong_tin_rieng(self):
        with tempfile.TemporaryDirectory() as t:
            g = Path(t)
            for ten, chu in (("a.md", "liên hệ ai.do" + "@gmail.com"), ("b.py", "C:" + "\\Users\\an\\x"), ("c.txt", "sk-" + "ant-api03-abcdefghijklmnop"),
                             ("d.txt", "AIza" + "S" * 35), ("caidat.json", "{}"), ("ho-so-nguoi-dung.md", "x"), ("tot.md", "chữ thường")):
                (g / ten).write_text(chu, encoding="utf-8")
            loi = kiem_repo.kiem(g, [p.relative_to(g).as_posix() for p in g.iterdir()])
            self.assertEqual(sorted(x.split(":")[0] for x in loi), ["a.md", "b.py", "c.txt", "caidat.json", "d.txt", "ho-so-nguoi-dung.md"])

    def test_vi_du_cau_hoi_trong_quy_uoc_doc_duoc(self):
        goc = Path(__file__).parent.parent
        d = json.loads(re.search(r"```json\n(.*?)```", (goc / "quy-uoc-app.md").read_text(encoding="utf-8"), re.S)[1])
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "Project/Docs/app/cho-duyet.json"
            f.parent.mkdir(parents=True)
            f.write_text(json.dumps(d), encoding="utf-8")
            c = trangthai.doc_cho_duyet(Path(t), 0)["cau_hoi"][0]
        self.assertLessEqual(len(c["hoi"].split()), 8)
        self.assertTrue(all(len(x.split()) <= 4 for x in c["lua_chon"]) and all(0 < len(x.split()) <= 7 for x in c["phu"]))
        self.assertIn({"giay": 12.5}, c["hinh"])

    def test_repo_nay_sach(self):
        g = Path(__file__).parent.parent
        self.assertEqual(kiem_repo.kiem(g, kiem_repo.se_dua_len(g)), [])


if __name__ == "__main__":
    unittest.main()
