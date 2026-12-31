"""Kho dùng chung: đồ đi kèm, ngăn Của tôi, chép vào dự án."""
import tempfile
import unittest
from pathlib import Path

from mebo import bandung, kho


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
        self.assertEqual((a.parent, a.read_bytes()), (self.d / "phim/Sound/Soundfx", ds[0]["tep"].read_bytes()))
        self.assertEqual(kho.vao_du_an(self.d / "phim", ds[0]), a)

    def test_gif_dong_thanh_clip_nen_trong(self):
        from PIL import Image
        for ten, n in (("chay", 5), ("dung", 1)):
            ds = [Image.new("RGBA", (120, 80), (20 * i, 0, 0, 255 if i % 2 else 0)) for i in range(n)]
            self.r.mkdir(exist_ok=True)
            ds[0].save(self.r / f"{ten}.gif", save_all=True, append_images=ds[1:], duration=100, disposal=2)
        x = {x["ten"]: kho.vao_du_an(self.d / "phim", x) for x in kho.tat_ca(self.r) if x["rieng"]}
        self.assertEqual({k: v.suffix for k, v in x.items()}, {"chay": ".mov", "dung": ".gif"})
        tt = bandung.soi(x["chay"])
        self.assertTrue(tt["trong"])
        self.assertAlmostEqual(tt["giay"], 10, delta=.1)

    def test_danh_sach_cho_ai_chi_vao_file_co_that(self):
        kho.them(self.r, [str(self.d / "tải về")])
        kho.cho_ai(self.d / "phim", self.r)
        docs = self.d / "phim/Project/Docs"
        self.assertTrue(bandung.soi(docs / "kho/sticker/chu-ha.png")["trong"], "PNG bảng màu phải giữ nền trong")
        dong = [x.split(" | ") for x in (docs / "kho/danh-sach.txt").read_text("utf-8").splitlines()[1:]]
        self.assertGreater(len(dong), 90)
        self.assertEqual([x[1] for x in dong[:2]], ["Hết hồn", "mèo"])
        self.assertTrue(all((docs / x[0]).is_file() for x in dong))


if __name__ == "__main__":
    unittest.main()
