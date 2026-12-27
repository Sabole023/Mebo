import re
import unittest
from collections import defaultdict
from pathlib import Path

UI = Path(__file__).parent.parent / "ui"


class TenChung(unittest.TestCase):
    def test_khong_hai_file_cung_dat_mot_ten(self):
        """Các file js dùng chung một không gian tên: trùng tên thì file nạp sau lặng lẽ đè file trước."""
        o = defaultdict(list)
        for f in UI.glob("*.js"):
            for m in re.finditer(r"^(?:async )?(?:function|const|let) (\w+)", f.read_text(encoding="utf-8"), re.M):
                o[m[1]].append(f.name)
        self.assertEqual({k: v for k, v in o.items() if len(v) > 1}, {})
