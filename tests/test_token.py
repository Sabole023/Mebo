import tempfile
import unittest
from pathlib import Path

from mebo import token_dem as td


def tin(id, **u):
    return {"type": "assistant", "message": {"id": id, "usage": u}}


class Dem(unittest.TestCase):
    def test_mot_tin_nhieu_su_kien_chi_tinh_mot_lan(self):
        d = td.Dem()
        for ra in (3, 9, 9):
            d.nhan(tin("m1", cache_creation_input_tokens=10, output_tokens=ra))
        t = d.tong()
        self.assertEqual((t["goi"], t["ghi_cache"], t["ra"]), (1, 10, 9))

    def test_bi_ngat_van_cong_token(self):
        d = td.Dem()
        d.nhan(tin("m1", cache_creation_input_tokens=60952))
        t = d.tong()
        self.assertEqual((t["ghi_cache"], t["usd_phien"], t["chua_tron"]), (60952, None, True))

    def test_co_ket_qua_thi_dung_so_cua_ket_qua(self):
        d = td.Dem()
        d.nhan(tin("m1", output_tokens=1))
        d.nhan({"type": "result", "total_cost_usd": 0.7, "usage": {"output_tokens": 6946}})
        t = d.tong()
        self.assertEqual((t["ra"], t["usd_phien"], t["chua_tron"]), (6946, 0.7, False))

    def test_su_kien_la(self):
        d = td.Dem()
        for x in ({}, {"type": "assistant"}, {"type": "assistant", "message": {"id": "a", "usage": None}}, {"type": "result", "usage": None}):
            d.nhan(x)
        self.assertEqual(d.tong()["ra"], 0)


    def test_hang_tu_doi_model(self):
        d = td.Dem()
        d.model = "opus"
        d.nhan({"type": "assistant", "message": {"id": "a", "model": "claude-opus-5-6"}})
        d.nhan({"type": "assistant", "message": {"id": "b", "model": "<synthetic>"}})
        d.nhan({"type": "assistant", "parent_tool_use_id": "t1", "message": {"id": "c", "model": "claude-haiku-5-5"}})
        self.assertIsNone(d.doi_model())
        d.nhan({"type": "assistant", "message": {"id": "d", "model": "claude-sonnet-5-6"}})
        self.assertEqual(d.doi_model(), "claude-sonnet-5-6")
        d.model = None  # để hãng tự chọn thì không có gì để so
        self.assertIsNone(d.doi_model())


class Bang(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def ghi(self, gd, phien, usd):
        td.ghi(self.da, gd, phien, "opus", {"goi": 1, "moi": 0, "ghi_cache": 1, "doc_cache": 0, "ra": 0, "usd_phien": usd, "chua_tron": usd is None})

    def test_usd_cong_don_khong_tinh_hai_lan(self):
        self.ghi("G0", "a", 0.70)
        self.ghi("G0", "a", None)
        self.ghi("G1", "a", 1.48)
        self.ghi("G2", "b", 0.50)
        b = td.bang(self.da)
        self.assertAlmostEqual(b["tong"]["usd"], 1.98)
        self.assertAlmostEqual(b["theo_giai_doan"]["G1"]["usd"], 0.78)
        self.assertTrue(b["theo_giai_doan"]["G0"]["chua_tron"])

    def test_phien_noi_lai_dem_tu_dau(self):
        self.ghi("G0", "a", 0.70)
        self.ghi("G0", "a", 0.10)
        self.assertAlmostEqual(td.bang(self.da)["tong"]["usd"], 0.80)

    def test_token_json_hong_khong_lam_hong_du_an(self):
        f = self.da / "Project/Docs/app/token.json"
        f.parent.mkdir(parents=True)
        for hong in ("{", "[1]", '{"a":1}'):
            f.write_text(hong, encoding="utf-8")
            self.assertEqual(td.bang(self.da)["tong"]["goi"], 0)
        self.ghi("G0", "a", 0.1)
        self.assertEqual(td.bang(self.da)["tong"]["goi"], 1)


if __name__ == "__main__":
    unittest.main()
