"""Phần vẽ hình tự mở lại khi trình duyệt ẩn mất card hình hoặc tắt giữa chừng."""
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "quy-trinh/skills/dung-video/scripts"))
import vehinh

W, H, N = 64, 36, 12
MAT = ("await gui; day(ra);", "await gui; if (i === 3) g.getExtension('WEBGL_lose_context').loseContext(); day(ra);")


class TuMoLai(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def ve(self, may, ten, mau="red"):
        doc = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s={W}x{H}:r=30,drawbox=c={mau}:w=20:h=20:t=fill", "-frames:v", str(N), "-pix_fmt", "rgba", "-f", "rawvideo", "-"]
        ra = self.d / f"{ten}.raw"
        may.ve(doc, W * H * 4, ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-f", "rawvideo", str(ra)], N, 30,
               loai="lop", W=W, H=H, w=W, h=H, fx="den_trang")
        return ra.read_bytes()

    def may(self, hong_may_lan=0):
        """hong_may_lan: bao nhiêu lần mở đầu tiên sẽ mất card hình ở khung thứ tư."""
        that, lan = vehinh.May.mo, []
        dung = vehinh.TRANG
        self.assertIn(MAT[0], dung)

        def mo(m):
            lan.append(1)
            vehinh.TRANG = dung.replace(*MAT) if len(lan) <= hong_may_lan else dung
            that(m)
        for v in (mock.patch.object(vehinh.May, "mo", mo), mock.patch.object(vehinh, "TRANG", dung)):
            v.start(), self.addCleanup(v.stop)
        m = vehinh.May()
        self.addCleanup(m.dong)
        return m, lan

    def test_mat_card_hinh_thi_mo_lai_va_ve_du(self):
        m, lan = self.may(1)
        with ThreadPoolExecutor(3) as ex:
            ra = list(ex.map(lambda x: self.ve(m, *x), (("a", "red"), ("b", "blue"), ("c", "green"))))
        self.assertEqual(len(lan), 2)
        self.assertEqual([len(x) for x in ra], [W * H * 4 * N] * 3)
        self.assertEqual(ra, [self.ve(m, "a2", "red"), self.ve(m, "b2", "blue"), self.ve(m, "c2", "green")])  # không khung nào đen hay lẫn đoạn
        self.assertEqual(len(lan), 2)

    def test_trinh_duyet_tat_giua_chung(self):
        m, lan = self.may()
        dung = self.ve(m, "a")
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(m.p.pid)], capture_output=True)
        self.assertEqual(self.ve(m, "b"), dung)
        self.assertEqual(len(lan), 2)

    def test_hong_mai_thi_bao_loi(self):
        m, lan = self.may(99)
        with self.assertRaises(SystemExit) as e:
            self.ve(m, "a")
        self.assertIn("khong ve duoc hinh", str(e.exception))
        self.assertEqual(len(lan), 3)


if __name__ == "__main__":
    unittest.main()
