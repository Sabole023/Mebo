import unittest
from pathlib import Path

from bo_cai import dong_goi
from cong_cu.kiem_repo import se_dua_len

GOC = Path(__file__).parent.parent


class DongGoi(unittest.TestCase):
    def test_du_phan_chay_khong_kem_phan_phat_trien(self):
        ds = dong_goi.chon(se_dua_len(GOC))
        for x in ("mebo.pyw", "PHIEN-BAN", "LICENSE", "quy-uoc-app.md", "ui/mebo.ico", "ui/font/OFL.txt", "mebo/api.py", "quy-trinh/skills/dung-video/scripts/vedit.py"):
            self.assertIn(x, ds)
        self.assertEqual([x for x in ds if "test" in x.lower() or x.startswith((".", "bo_cai", "cong_cu"))], [])
        self.assertFalse({"caidat.json", "NHAT-KY.md", "ho-so-nguoi-dung.md"} & {Path(x).name for x in ds})


if __name__ == "__main__":
    unittest.main()