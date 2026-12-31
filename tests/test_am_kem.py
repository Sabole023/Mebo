"""Âm thanh đi kèm: đủ file, mở được, không im lặng và không vỡ tiếng."""
import json
import re
import subprocess
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "mebo/kem/am-thanh"


class AmKem(unittest.TestCase):
    def test_du_file_va_nghe_duoc(self):
        ds = json.loads((D / "danh-sach.json").read_text("utf-8"))
        self.assertGreaterEqual(len(ds), 40)
        self.assertEqual({p.stem for p in D.glob("*.ogg")}, set(ds))
        self.assertEqual(len({t for t, _, _ in ds.values()}), len(ds), "trùng tên")

        def dinh(ma):
            r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(D / f"{ma}.ogg"), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
            return ma, float(re.search(r"max_volume: (\S+)", r)[1])
        with ThreadPoolExecutor(6) as ex:
            for ma, v in ex.map(dinh, ds):
                self.assertTrue(-6 < v <= 0, f"{ma}: {v} dB")


if __name__ == "__main__":
    unittest.main()
