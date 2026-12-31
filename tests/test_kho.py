"""Kho dùng chung: đồ đi kèm, ngăn Của tôi, chép vào dự án."""
import tempfile
import unittest
from pathlib import Path

from mebo import kho


class Kho(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.r, s = self.d / "cua-toi", self.d / "tải về/con"
        s.mkdir(parents=True)
        (s / "Hết hồn.mp3").write_bytes(b"am")
        (s.parent / "mèo.PNG").write_bytes(b"hinh")
        (s.parent / "virus.exe").write_bytes(b"x")

    def test_them_ca_folder_bo_file_la_va_khong_trung(self):
        self.assertEqual(kho.them(self.r, [str(self.d / "tải về")]), {"moi": 2, "bo": 0})
        self.assertEqual(kho.them(self.r, [str(self.d / "tải về"), str(self.d / "tải về/virus.exe"), str(self.d / "mất.mp3")]), {"moi": 0, "bo": 2})
        (self.d / "tải về/con/Hết hồn.mp3").write_bytes(b"am khac")  # cùng tên, khác tiếng
        self.assertEqual(kho.them(self.r, [str(self.d / "tải về/con/Hết hồn.mp3")])["moi"], 1)
        ds = [x for x in kho.tat_ca(self.r) if x["rieng"]]
        self.assertEqual([(x["ten"], x["loai"]) for x in ds], [("Hết hồn (2)", "am"), ("Hết hồn", "am"), ("mèo", "hinh")])

    def test_do_di_kem_va_chep_vao_du_an(self):
        ds = kho.tat_ca(self.d / "chua-co")
        self.assertGreaterEqual(sum(x["loai"] == "am" for x in ds), 40)
        self.assertEqual(len({x["ma"] for x in ds}), len(ds))
        a = kho.vao_du_an(self.d / "phim", ds[0])
        self.assertEqual((a.parent, a.read_bytes()), (self.d / "phim/Sound/SFX", ds[0]["tep"].read_bytes()))
        self.assertEqual(kho.vao_du_an(self.d / "phim", ds[0]), a)


if __name__ == "__main__":
    unittest.main()
