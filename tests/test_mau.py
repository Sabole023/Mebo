import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from mebo import mau

DO = "LUT_3D_SIZE 2\n" + "".join(f"{r} 0 0\n" for b in (0, 1) for g in (0, 1) for r in (0, 1))
LAM = "LUT_3D_SIZE 2\n" + "".join(f"0 0 {b}\n" for b in (0, 1) for g in (0, 1) for r in (0, 1))


class MauTest(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory(ignore_cleanup_errors=True))) / "001_dự án"
        (self.da / "Project/Docs/app").mkdir(parents=True)
        self.f = self.da / "Video raw/cảnh 1.mp4"
        self.f.parent.mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=white:s=320x180:r=30:d=3", "-pix_fmt", "yuv420p", str(self.f)], check=True)
        self.lan = 0
        self.m = mau.Mau(self.doi)

    def doi(self):
        self.lan += 1

    def plan(self, *dong, ten="plan.csv"):
        (self.da / "Project/Docs" / ten).write_text("track,file,in,out,start,lut,note\n" + "".join(x + "\n" for x in dong), encoding="utf-8")

    def cho(self, plan="plan.csv"):
        het = time.time() + 20
        while (d := self.m.xem(self.da, plan))["dang_lam"] and time.time() < het:
            time.sleep(.05)
        return d["canh"]

    def diem(self, p):
        o = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.da / p), "-vf", "scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return [x > 128 for x in o]

    def test_truoc_va_sau(self):
        (self.da / "Project/Docs/a.cube").write_text(DO, encoding="ascii")
        self.plan('V1+A1,../../Video raw/cảnh 1.mp4,0,2,,a.cube,SC01 Mo', 'V2,x.mov,0,1,0,,', 'V1,../../Video raw/cảnh 1.mp4,2,3,,,SC02 Cua', 'V1,../../Video raw/thieu.mp4,0,1,,,')
        truoc = self.f.stat()
        self.assertTrue(self.m.xem(self.da, "plan.csv")["dang_lam"])
        a, b, c = self.cho()
        self.assertEqual([a["ten"], a["da_chinh"], a["dau"], a["giua"]], ["Mo", True, 0, 1])
        self.assertEqual((self.diem(a["truoc"]), self.diem(a["sau"])), ([True] * 3, [True, False, False]))
        self.assertEqual((b["da_chinh"], b["sau"], b["dau"]), (False, None, 2))
        self.assertIsNone(c["truoc"])
        self.assertGreater(self.lan, 0)
        (self.da / "Project/Docs/a.cube").write_text(LAM, encoding="ascii")  # sửa màu mà giữ tên file
        self.assertEqual(self.diem(self.cho()[0]["sau"]), [False, False, True])
        self.assertEqual((self.f.stat().st_size, self.f.stat().st_mtime_ns), (truoc.st_size, truoc.st_mtime_ns))

    def test_file_hong_khong_thu_mai(self):
        self.f.write_bytes(b"hong")
        self.plan('V1,../../Video raw/cảnh 1.mp4,0,2,,,')
        self.assertIsNone(self.cho()[0]["truoc"])
        self.assertFalse(self.m.xem(self.da, "plan.csv")["dang_lam"])

    def test_plan_moi_nhat(self):
        self.assertIsNone(mau.plan_moi(self.da))
        self.plan(ten="plan.csv")
        time.sleep(.02)
        self.plan(ten="plan0.csv")
        self.plan(ten="plan-tho.csv")
        self.assertEqual(mau.plan_moi(self.da), "plan0.csv")

    def test_bo_qua_plan_nhap(self):
        """AI thật hay viết plan vài cảnh để thử màu; lấy nhầm thì dải cảnh nhảy lung tung."""
        ca = [f"V1+A1,../../Video raw/C{i}.mp4,0,2,,," for i in range(8)]
        self.plan(*ca)
        time.sleep(.02)
        self.plan(*[ca[2].replace(",,,", f",,thu_{x}.cube,") for x in "abcde"], ten="plan-thu-mau.csv")
        self.assertEqual(mau.plan_moi(self.da), "plan.csv")
        time.sleep(.02)
        self.plan(*[x.replace("Video raw/C", "Converted/C").replace(".mp4", ".mov") for x in ca[:7]], ten="plan_Edit_003.csv")  # bỏ một cảnh, đã chuyển đổi: vẫn là phim
        self.assertEqual(mau.plan_moi(self.da), "plan_Edit_003.csv")


if __name__ == "__main__":
    unittest.main()
