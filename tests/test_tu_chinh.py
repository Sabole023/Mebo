"""Tự chỉnh từ đầu tới cuối qua cổng gọi hàm, tạo phim thật bằng vedit.py."""
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from mebo import bandung as B, canh, trangthai, xuat
from tests import test_bandung as M
from tests.test_api import Nen


class TuChinh(Nen):
    @classmethod
    def setUpClass(cls):
        M.BanDung.setUpClass.__func__(cls)

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    phim = staticmethod(M.BanDung.phim)

    def setUp(self):
        super().setUp()
        self.ten = self.tao()
        self.da = self.goc / self.ten
        for x in ("Video raw", "Export/Preview", canh.DOCS):
            shutil.copytree(self.mau / x, self.da / x, dirs_exist_ok=True)
        self.buoc("G3")

    def buoc(self, g, tt="cho_duyet"):
        kq = {"giai_doan": g, "tom_tat": "x", "cau_hoi": [], "file": [], "can_xem": [], "thieu_file": []}
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": g, "trang_thai": tt, "ket_qua": kq, "session_id": "x"})

    def goi(self, ham, loi=False, **ts):
        r = self.api.goi(ham, {"ten": self.ten, **ts})
        self.assertEqual(r["ok"], not loi, r)
        return r["loi"] if loi else r["du_lieu"]

    def test_nhap_con_nguyen_va_khong_lan_sang_ban_khac(self):
        v = "Export/Preview/Edit_001.mp4"
        d = self.goi("mo_dung", video=v)
        self.assertEqual((len(d["ban"]["clip"]), d["lich"], d["vi"], d["phim"]["bo"], d["muc"]), (6, [], 0, "mebo", "tu_dong"))
        d["ban"]["clip"].pop()
        self.goi("luu_dung", nhap={"ban": d["ban"], "lich": [{"ten": "Xóa"}], "vi": 1})
        lai = self.goi("mo_dung", video=v)
        self.assertEqual((len(lai["ban"]["clip"]), lai["vi"]), (5, 1))
        shutil.copy(self.da / v, self.da / "Export/Preview/Edit_002.mp4")
        shutil.copy(self.da / canh.DOCS / "plan.csv", self.da / canh.DOCS / "plan_Edit_002.csv")
        self.assertEqual(self.goi("mo_dung", video="Export/Preview/Edit_002.mp4")["nhap_cu"], v)
        self.assertEqual(len(self.goi("mo_dung", video="Export/Preview/Edit_002.mp4", moi=True)["ban"]["clip"]), 6)
        self.goi("bo_dung")
        self.assertEqual(len(self.goi("mo_dung", video=v)["ban"]["clip"]), 6)

    def test_tao_phim_moi(self):
        ban = self.goi("mo_dung", video="Export/Preview/Edit_001.mp4")["ban"]
        ban["clip"] = [{**c, "giu": True} for c in ban["clip"] if c["noi"] != 1]
        ban["clip"] = [{**c, "dau": c["dau"] - 75, "fade": 0} if c["noi"] else c for c in ban["clip"]]
        self.goi("luu_dung", nhap={"ban": ban})
        v = self.goi("xong_dung", ban=ban)
        self.assertEqual(v, "Export/Preview/Edit_002.mp4")
        self.assertAlmostEqual(B.soi(self.da / v)["giay"], 3.5, delta=.04)
        self.assertEqual((self.da / canh.DOCS / "plan.csv").read_bytes(), (self.da / canh.DOCS / "plan_Edit_002.csv").read_bytes())
        self.assertIsNone(B.doc_nhap(self.da))
        self.assertEqual(len(self.goi("mo_dung", video="Export/Preview/Edit_001.mp4")["ban"]["clip"]), 6)  # bản cũ vẫn mở lại được
        t = trangthai.doc(self.da)
        self.assertEqual((t["giai_doan"], t["trang_thai"]), ("G3", "cho_duyet"))
        self.assertEqual(self.goi("du_an")["mat_chinh"], [])
        with mock.patch.object(self.api.dp, "_mo") as mo:
            self.api.dp.tra_loi(self.da, {}, "thêm chữ", duyet=False)
        self.assertIn("plan_Edit_002.csv", mo.call_args.args[2])

    def test_hong_thi_ban_cu_con_nguyen(self):
        ban = self.goi("mo_dung", video="Export/Preview/Edit_001.mp4")["ban"]
        cu = (self.da / canh.DOCS / "plan.csv").read_bytes()
        self.goi("luu_dung", nhap={"ban": ban})
        with mock.patch.object(xuat, "_chay", side_effect=xuat.LoiXuat("hỏng")):
            self.assertIn("hỏng", self.goi("xong_dung", loi=True, ban=ban))
        self.assertEqual(((self.da / canh.DOCS / "plan.csv").read_bytes(), [p.name for p in (self.da / canh.DOCS).glob("plan_*")]), (cu, []))
        self.assertIsNotNone(B.doc_nhap(self.da))
        self.buoc("G3", "dang_chay")
        self.assertIn("AI", self.goi("xong_dung", loi=True, ban=ban))

    def test_da_xong_thi_van_o_buoc_xuat(self):  # sửa tay không gọi AI, người dùng xuất lại bản mới
        ban = self.goi("mo_dung", video="Export/Preview/Edit_001.mp4")["ban"]
        self.buoc("G5", "xong")
        self.goi("xong_dung", ban=ban)
        t = trangthai.doc(self.da)
        self.assertEqual((t["giai_doan"], t["trang_thai"]), ("G5", "xong"))

    def test_phim_tat_va_lut(self):
        self.goi_cd = self.api.goi("dat_phim", {"phim": {"bo": "capcut", "rieng": {"cat": "Ctrl+K"}}})
        self.assertTrue(self.goi_cd["ok"])
        self.assertFalse(self.api.goi("dat_phim", {"phim": {"bo": "la", "rieng": {}}})["ok"])
        self.assertEqual(self.goi("mo_dung", video="Export/Preview/Edit_001.mp4")["phim"]["rieng"], {"cat": "Ctrl+K"})
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.cube"
            f.write_text("TITLE \"x\"\nLUT_3D_SIZE 2\n" + "\n".join("0.1 0.2 0.3" for _ in range(8)))
            self.assertEqual(B.doc_lut(self.da, str(f))["so"][:3], [.1, .2, .3])
        self.assertIsNone(B.doc_lut(self.da, "khong-co.cube"))

    def test_nghe_phu_de(self):
        import subprocess
        that, lenh = subprocess.run, []

        def gia(cmd, **k):
            if "tieng_noi.py" not in "".join(map(str, cmd)):
                return that(cmd, **k)
            lenh.append(cmd)
            i = cmd.index("srt")
            thu = that([*cmd[:i], "srt", "khong-co.csv", "ra.srt"], **k)  # tham số phải đúng kiểu mà script thật nhận
            self.assertNotRegex(thu.stderr, "unrecognized|required")
            self.assertEqual({r["track"] for r in canh._doc(Path(cmd[i + 1]))}, {"A1"})
            Path(cmd[i + 2]).write_text("1\n00:00:01,000 --> 00:00:02,500\nXin chào\n", encoding="utf-8")
            return subprocess.CompletedProcess(cmd, 0, "", "")

        ban = self.goi("mo_dung", video="Export/Preview/Edit_001.mp4")["ban"]
        with mock.patch.object(self.api.dp, "cong_cu", return_value={"whisper": False}):
            self.assertIn("faster-whisper", self.goi("nghe_phu_de", loi=True, ban=ban))
        with mock.patch.object(self.api.dp, "cong_cu", return_value={"whisper": True}), mock.patch("subprocess.run", gia):
            ds = self.goi("nghe_phu_de", ban=ban)
        self.assertEqual([x[:3] for x in ds], [[1.0, 2.5, "Xin chào"]])
        self.assertEqual(len(lenh), 1)
        self.assertEqual([f.name for f in (self.da / canh.DOCS).rglob("*dang-nghe*")], [])
