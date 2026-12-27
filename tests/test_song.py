import csv
import math
import struct
import tempfile
import subprocess
import unittest
import wave
from pathlib import Path
from unittest import mock

from mebo import song


class Song(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.da, self.tv = self.t / "da", self.t / "tv"
        (self.da / "Project/Docs/app").mkdir(parents=True)
        self.tv.mkdir()

    def wav(self, p, to=.9):
        """1 giây im rồi 1 giây to."""
        with wave.open(str(p), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
            w.writeframes(b"".join(struct.pack("<h", int(32767 * to * math.sin(i * .5)) if i >= 8000 else 0) for i in range(16000)))

    def plan(self, *dong):
        with open(self.da / "Project/Docs/plan.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["track", "file", "in", "out", "start", "note"])
            w.writerows([["V1", "x.mov", 0, 2, "", ""], *dong])

    def test_hinh_song_dung_va_chi_doc_mot_lan(self):
        f = self.tv / "a.wav"
        self.wav(f)
        self.plan(["A2", str(f), 0, 2, 0, ""], ["A2", str(f), 1, 2, 5, ""])
        ds = song.doc(self.da, self.tv)["A2"]
        self.assertEqual((len(ds[0]), len(ds[1])), (40, 20))
        self.assertLess(max(ds[0][:19]), 5)
        self.assertGreater(min(ds[0][21:]), 80)
        with mock.patch("mebo.song._dinh") as d:
            self.assertEqual(song.doc(self.da, self.tv)["A2"], ds)
        d.assert_not_called()
        self.wav(f, .3)
        self.assertLess(max(song.doc(self.da, self.tv)["A2"][0]), 40)

    def test_khong_doc_duoc_thi_de_trong(self):
        (self.t / "ngoai.wav").write_bytes(b"x")
        self.wav(self.t / "ngoai.wav")
        (self.tv / "hong.wav").write_bytes(b"rac")
        self.plan(["A1", str(self.t / "ngoai.wav"), 0, 2, 0, ""], ["A1", str(self.tv / "hong.wav"), 0, 2, 2, ""], ["A1", "mat.wav", 0, 2, 4, ""],
                  ["A1", "../../../ngoai.wav", 0, 2, 6, ""], ["A1", "a\0.wav", 0, 2, 8, ""])
        self.assertEqual(song.doc(self.da, self.tv), {"A1": [None] * 5})

    def test_chua_co_plan(self):
        self.assertEqual(song.doc(self.da, self.tv), {})

    def test_cung_thu_tu_voi_canh(self):
        from mebo import canh
        self.plan(["V2+A3", "a.mov", 0, 1, 0, ""], ["A3", "b.wav", 0, 0, 0, "bỏ dòng này"], ["A3", "c.wav", 0, 1, 4, ""])
        self.assertEqual({k: len(v) for k, v in song.doc(self.da, self.tv).items()}, {k: len(v) for k, v in canh.dai(self.da)["lop"].items() if k[0] == "A"})


class DoanSaiDoDai(unittest.TestCase):
    def test_so_giay_vo_ly_khong_lam_day_bo_nho(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=1", str(f)], check=True)
            self.assertLessEqual(len(song._dinh(f, 0, 200_000)), 20 * 4 * 3600)


if __name__ == "__main__":
    unittest.main()
