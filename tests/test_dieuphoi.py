import csv
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from mebo import ghichu, luu, nhac, phanloai, tiendo, token_dem, trangthai
from mebo.dieuphoi import DangBan, DieuPhoi, LoiDieuPhoi
from mebo.tep import ghi_json

GIA = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("claude_gia.py"))]


class Vong(unittest.TestCase):
    def setUp(self):
        self.t = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.goc = self.t / "goc"
        self.goc.mkdir()
        self.src = self.t / "Cảnh 1.mp4"
        self.src.write_bytes(b"goc")
        cd = {"goc": str(self.goc), "skill": str(Path(__file__).parent.parent / "quy-trinh/skills/dung-video"),
              "thu_vien": "F:/_ThuVien", "claude": "x", "python": "python", "ffmpeg": "ffmpeg"}
        self.dp = DieuPhoi(cd, lambda: None, tao_lenh=lambda cd, ss, qu, m: GIA + ["--model", m] + (["--resume", ss] if ss else []))
        self.b = {"ten": "Chuyến đi Huế", "phan_mem": "Premiere", "muc_duyet": 6, "the_loai": "vlog",
                  "noi_dang": "TikTok", "ty_le": "9:16", "thoi_luong": "60s", "source": [str(self.src)],
                  "da_sao_luu": True, "thuong_mai": False}
        self.gia("ok")
        self.da = self.dp.tao(self.b)

    def gia(self, che_do, **them):
        p = mock.patch.dict(os.environ, GIA=che_do, **them)
        p.start()
        self.addCleanup(p.stop)

    def chay(self):
        self.dp.chay(self.da)
        self.dp.cho()
        return trangthai.doc(self.da)

    def nhan(self):
        return [json.loads(x) for x in (self.da / "nhan.jsonl").read_text(encoding="utf-8").splitlines()]

    def den_g1(self):
        self.chay()
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        with open(self.da / "Project/Docs/bang.csv", "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["file", "loai", "the"], [self.src, "A roll", ""]])

    def test_tao_du_cac_file_can(self):
        d = self.da / "Project/Docs"
        self.assertTrue(all((d / x).exists() for x in ("brief.md", "vedit.py", "nhac.py", "kiem_kho_tang.py")))
        self.assertRegex(self.da.name, r"^001_ChuyenDiHue_\d{6}$")

    def test_tao_thieu_brief(self):
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tao({**self.b, "ten": ""})
        self.assertEqual(len(list(self.goc.iterdir())), 1)

    def test_tron_vong(self):
        t = self.chay()
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["ket_qua"]["tom_tat"]), ("cho_duyet", "G0", "Xong G0"))
        self.dp.tra_loi(self.da, {"q1": "B"}, "nhanh hơn")
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G1"))
        n = self.nhan()
        self.assertTrue(n[0]["nhan"].startswith("/mebo:dung-video ") and not n[0]["resume"])
        self.assertTrue(not n[1]["resume"] and "Chọn? → B" in n[1]["nhan"] and "nhanh hơn" in n[1]["nhan"])

    def doi(self, dieu_kien):
        het = time.time() + 10
        while not dieu_kien() and time.time() < het:
            time.sleep(0.05)
        self.assertTrue(dieu_kien())

    def chat_luong(self, **k):
        """Đổi sang Chất lượng cao nhất với AI giả."""
        self.dp = DieuPhoi({**self.dp.cd, "che_do": "chat_luong", **k}, lambda: None,
                           tao_lenh=lambda cd, ss, qu, m, muc=None: GIA + ["--model", m] + (["--effort", muc] if muc else []) + (["--resume", ss] if ss else []))
        p = mock.patch("mebo.claude_code.co_muc", return_value=True)
        p.start()
        self.addCleanup(p.stop)

    def test_muc_suy_nghi_giu_nguyen_trong_mot_phien(self):
        self.chat_luong()
        self.chay()
        self.dp.cd["che_do"] = "tiet_kiem"  # đổi giữa phiên thì phiên đang mở vẫn như cũ, phiên sau mới theo
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertEqual([(x["model"], x.get("effort")) for x in self.nhan()], [("opus", "high"), ("opus", "high"), ("sonnet", None)])

    def so(self):
        return self.dp._sh._d

    def test_ghi_han_muc_khi_toi_cong(self):
        self.chay()
        (k, v), = self.so().items()
        self.assertTrue(k.startswith("claude|") and k.endswith("|tiet_kiem|G0"), k)
        self.assertIsNone(trangthai.doc(self.da)["do_han"])
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)  # làm lại theo ý người dùng thì không tính vào số đo
        self.dp.cho()
        self.assertEqual(self.so(), {k: v})

    def test_ngat_giua_chung_thi_khong_lay_phan_tram(self):
        with mock.patch.object(self.dp._sh, "ghi") as ghi:
            self.gia("ngu_sau_tin")
            self.dp.chay(self.da)
            self.doi(lambda: trangthai.doc(self.da)["session_id"] == "phien-1")
            self.dp.tam_dung(self.da)
            self.dp.cho()
            ghi.assert_not_called()
            self.gia("ok")
            self.chay()
            self.assertEqual(ghi.call_args.args[2], {})

    def test_uoc_buoc_sap_lam(self):
        self.dp.cd["muc_duyet"] = 6
        with mock.patch.object(self.dp._sh, "doan", side_effect=lambda k, c: (k, c)):
            t = trangthai.doc(self.da)
            self.assertEqual(self.dp.uoc(self.da, t)["cac"], ["G0"])
            self.assertEqual(self.dp.uoc(self.da, {**t, "trang_thai": "nhap"})["cac"], ["G1"])
            t = self.chay()
            u = self.dp.uoc(self.da, t)
            self.assertEqual((u["cac"], u["so"][1]), (["G1"], 1))
            self.assertEqual(self.dp.uoc(self.da, {**t, "giai_doan": "G2", "muc_duyet": 3})["cac"], ["goi_y"])
            self.assertEqual(self.dp.uoc(self.da, {**t, "giai_doan": "G3", "nhac": "nghe"})["cac"], ["G3"])
            self.assertIsNone(self.dp.uoc(self.da, {**t, "giai_doan": "G5"}))
            self.assertIsNone(self.dp.uoc(self.da, {**t, "trang_thai": "dang_chay"}))

    def test_bao_khi_hang_doi_model(self):
        self.gia("doi_model")
        self.assertIn("từ Sonnet sang Haiku", self.chay()["thong_bao"])

    def test_ai_nhan_lua_chon_cua_nguoi_dung(self):
        self.den_g1()
        (self.da / "Project/Docs/scan").mkdir(exist_ok=True)
        f = self.da / "Project/Docs/scan/inventory.csv"
        f.write_text(f"file,verdict,reason\n{self.src},chon,\n", encoding="utf-8")
        i = phanloai.kho(self.da)[0]["id"]
        phanloai.chon(self.da, {i: {"chon": False}})
        self.dp.hoi(self.da, "mấy giờ?")
        self.dp.cho()
        self.assertNotIn("Người dùng đã tự chọn", self.nhan()[-1]["nhan"])
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        self.assertIn("Cảnh 1.mp4", self.nhan()[-1]["nhan"])
        self.assertIn("loai,Người dùng bỏ", f.read_text(encoding="utf-8-sig"))

    def test_bang_quet_dang_mo_thi_bao_ngay(self):
        self.den_g1()
        with mock.patch("mebo.phanloai.ap", side_effect=PermissionError("x")), self.assertRaisesRegex(LoiDieuPhoi, "inventory.csv"):
            self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "cho_duyet")
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()

    def test_luu_phien_ngay_khi_co(self):
        self.gia("ngu_sau_tin")
        self.dp.chay(self.da)
        self.doi(lambda: trangthai.doc(self.da)["session_id"] == "phien-1")
        self.assertTrue(trangthai.doc(self.da)["viec"]["da_gui"])
        self.dp.tam_dung(self.da)
        self.dp.cho()
        b = token_dem.bang(self.da)["tong"]
        self.assertEqual((b["ghi_cache"], b["usd"], b["chua_tron"]), (60952, 0, True))
        # app tắt đột ngột rồi mở lại: nối đúng phiên cũ
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "trang_thai": "dang_chay"})
        trangthai.khoi_phuc(self.goc)
        self.gia("ok")
        self.chay()
        self.assertTrue(self.nhan()[-1]["resume"])
        self.assertIn("đừng làm lại phần đã xong", self.nhan()[-1]["nhan"])

    def test_tien_do_trong_luot(self):
        self.gia("ngu_sau_tin")
        self.assertIsNone(self.dp.tien_do(self.da))
        self.dp.chay(self.da)
        self.doi(lambda: (self.dp.tien_do(self.da) or {}).get("phan", 0) > 0)
        a = self.dp.tien_do(self.da)
        self.assertEqual([v["ten"] for v in a["viec"]], ["Đọc brief", "Viết kế hoạch"])
        self.dp.tam_dung(self.da)
        self.dp.cho()
        self.assertIsNone(self.dp.tien_do(self.da))
        tu = trangthai.doc(self.da)["viec"]["tu"]
        self.gia("ok")
        self.chay()  # chạy tiếp sau khi ngắt vẫn là lượt cũ
        d = tiendo.doc(self.da)
        self.assertEqual((d["tu"], d["phan"], d["xong"]), (tu, 1, ["G0.doc", "G0.ke"]))
        self.dp.tra_loi(self.da, {}, "sửa lại", duyet=False)
        self.dp.cho()
        self.assertTrue(trangthai.doc(self.da)["trang_thai"] == "cho_duyet" and tiendo.doc(self.da)["tu"] > tu)

    def test_dem_hong_khong_lam_hong_luot(self):
        for loi in (RuntimeError("hỏng ngay từ đầu"), [None, *[RuntimeError("hỏng giữa chừng")] * 50]):
            with mock.patch("mebo.tiendo.TienDo.nhip", side_effect=loi), mock.patch("traceback.print_exc"):
                self.dp.chay(self.da) if trangthai.doc(self.da)["trang_thai"] == "moi" else self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
                self.dp.cho()
            self.assertEqual(trangthai.doc(self.da)["trang_thai"], "cho_duyet")

    def test_cai_dat_ban_cuoi_toi_vedit(self):
        self.dp.cd["ban_cuoi"] = "ky"
        self.chay()
        self.assertEqual((self.da / "Project/Docs/app/ban-cuoi.txt").read_text(encoding="utf-8"), "ky")

    def test_quet_san(self):
        import subprocess
        src = self.t / "quay"
        src.mkdir()
        for x in ("a", "b"):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=160x90:r=30:d=1", str(src / f"{x}.mp4")], check=True)
        self.dp.quet_san(self.da, [str(src), str(self.src)])
        self.dp._quet[self.da][0].wait(60)
        with open(self.da / "Project/Docs/scan/inventory.csv", encoding="utf-8-sig") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 3)
        self.dp._thoi_quet(self.da)
        self.assertEqual(self.dp._quet, {})

    def test_dung_quet_truoc_khi_di_chuyen(self):
        import subprocess
        from mebo import nhom
        self.den_g1()
        p, khac = [subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]) for _ in range(2)]
        self.dp._quet = {self.da: (p, nhom.ganh(p)), self.da.with_name("002_khac"): (khac, nhom.ganh(khac))}
        self.dp.duyet_source(self.da)
        self.assertIsNotNone(p.wait(5))
        self.assertIsNone(khac.poll())  # dự án khác vẫn quét tiếp
        self.dp._thoi_quet(self.da.with_name("002_khac"))
        self.assertIsNotNone(khac.wait(5))

    def test_chot_phim_thi_xoa_doan_tam(self):
        kho = self.da / "Project/Docs/app/doan"
        kho.mkdir(parents=True)
        (kho / "a.mp4").write_bytes(b"x")
        (self.da / "Export/Final").mkdir(parents=True, exist_ok=True)
        (self.da / "Export/Final/v01.mp4").write_bytes(b"x")
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G5", "trang_thai": "cho_duyet", "nhac": "da_chon", "ket_qua": {"cau_hoi": []}})
        self.dp.tra_loi(self.da, {})
        self.assertEqual((trangthai.doc(self.da)["trang_thai"], kho.exists(), (self.da / "Export/Final/v01.mp4").exists()), ("xong", False, True))

    def test_mat_phien_thi_mo_phien_moi(self):
        self.chay()
        self.gia("mat_phien")
        self.dp.tra_loi(self.da, {}, "đổi cách mở", duyet=False)
        self.dp.cho()
        n = self.nhan()
        self.assertEqual([x["resume"] for x in n[-2:]], [True, False])
        self.assertTrue(n[-1]["nhan"].startswith("/") and "đổi cách mở" in n[-1]["nhan"])
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "cho_duyet")

    def test_qua_cong_thi_phien_moi(self):
        self.chay()
        (self.da / "Project/Docs/app/tiep-noi.md").write_text("x", encoding="utf-8")
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertFalse(n["resume"])
        self.assertTrue(n["nhan"].startswith("/") and "tiep-noi.md" in n["nhan"] and "đã duyệt cổng G0" in n["nhan"])

    def test_cau_bo_trong_thi_nhac_lai_de_xuat(self):
        self.chay()
        self.dp.tra_loi(self.da, {})
        self.dp.cho()
        self.assertIn("Chọn? → chưa trả lời, dùng đề xuất của bạn: A", self.nhan()[-1]["nhan"])

    def test_bao_truoc_dung_luong_trong(self):
        self.chay()
        self.assertRegex(self.nhan()[0]["nhan"], r"Ổ dự án còn trống \d+ GB")

    def test_thieu_tiep_noi_van_chay(self):
        self.chay()
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertIn("đọc brief.md, chon-loc.md, dan-y.md nếu có", self.nhan()[-1]["nhan"])

    def test_yeu_cau_sua_thi_giu_phien(self):
        self.chay()
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertTrue(n["resume"] and not n["nhan"].startswith("/"))

    def test_nghi_lau_phien_lon_thi_mo_phien_moi(self):
        """Nghỉ quá một giờ là bộ nhớ đệm hết hạn: nối tiếp sẽ phải trả tiền nạp lại cả hội thoại."""
        self.chay()
        (self.da / "Project/Docs/app/tiep-noi.md").write_text("x", encoding="utf-8")
        cu = {"phien_luc": time.time() - 4000, "phien_dai": 186_000}
        for sua, noi in (({}, False), ({"phien_luc": time.time() - 600}, True), ({"phien_dai": 50_000}, True)):
            trangthai.ghi(self.da, {**trangthai.doc(self.da), **cu, **sua})
            self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
            self.dp.cho()
            n = self.nhan()[-1]
            self.assertEqual(n["resume"], noi, sua)
            self.assertEqual("tiep-noi.md" in n["nhan"], not noi)
            self.assertGreater(trangthai.doc(self.da)["phien_luc"], time.time() - 60)
        trangthai.ghi(self.da, {**trangthai.doc(self.da), **cu})
        self.dp.hoi(self.da, "Sao vậy?")  # tin nhắn thì vẫn nối, để không quên cuộc trò chuyện
        self.dp.cho()
        self.assertTrue(self.nhan()[-1]["resume"])

    def test_nghi_lau_ma_dang_do_thi_noi_lai(self):
        self.chay()
        (self.da / "Project/Docs/app/tiep-noi.md").write_text("x", encoding="utf-8")
        t = trangthai.doc(self.da)
        trangthai.ghi(self.da, {**t, "trang_thai": "tam_dung", "phien_luc": time.time() - 9000, "phien_dai": 186_000, "viec": {"nhan": "làm tiếp", "ghi_chu": [], "duyet_cuoi": False, "da_gui": True}})
        self.chay()
        self.assertTrue(self.nhan()[-1]["resume"])

    def test_ba_chot_sua_o_g1_giu_phien(self):
        self.da = self.dp.tao({**self.b, "ten": "E", "muc_duyet": 3})
        self.chay()
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        self.assertTrue(self.nhan()[-1]["resume"])

    def test_du_an_tao_truoc_ban_nay(self):
        self.chay()
        t = trangthai.doc(self.da)
        del t["phien_giai_doan"], t["phien_model"]
        trangthai.ghi(self.da, t)
        self.dp.tra_loi(self.da, {"q1": "B"})
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertTrue(not n["resume"] and "Chọn? → B" in n["nhan"])

    def test_hoi_khi_khong_con_phien(self):
        self.chay()
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "phien_giai_doan": None})
        self.dp.hoi(self.da, "Sao vậy?")
        self.dp.cho()
        n = self.nhan()[-1]
        self.assertTrue(not n["resume"] and not n["nhan"].startswith("/") and "brief.md" in n["nhan"])
        self.assertIsNone(trangthai.doc(self.da)["phien_giai_doan"])

    def test_token_theo_giai_doan(self):
        self.chay()
        self.dp.tra_loi(self.da, {}, "sửa", duyet=False)
        self.dp.cho()
        self.dp.hoi(self.da, "Sao?")
        self.dp.cho()
        b = token_dem.bang(self.da)
        self.assertEqual((b["theo_giai_doan"]["G0"]["ghi_cache"], b["theo_giai_doan"]["hoi"]["goi"]), (200, 1))
        self.assertAlmostEqual(b["theo_giai_doan"]["G0"]["usd"], 1.48)

    def test_yeu_cau_sua_thi_lam_lai_giai_doan(self):
        self.chay()
        self.dp.tra_loi(self.da, {}, "đổi cách mở", duyet=False)
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["giai_doan"], "G0")

    def test_mot_du_an_mot_luc(self):
        b = self.dp.tao({**self.b, "ten": "B"})
        self.gia("ngu")
        self.dp.chay(self.da)
        with self.assertRaises(DangBan):
            self.dp.chay(b)
        self.dp.tam_dung(self.da)
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "tam_dung")

    def test_dung_ma_khong_co_ket_qua(self):
        self.gia("khong_ket_qua")
        t = self.chay()
        self.assertEqual(t["trang_thai"], "loi")
        self.assertIn("Claude dừng mà chưa gửi kết quả", t["thong_bao"])

    def test_ket_qua_cu_khong_duoc_dung_lai(self):
        self.chay()
        self.gia("khong_ket_qua")
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "loi")

    def test_het_han_muc_giu_phien_va_cau_tra_loi(self):
        self.chay()
        self.gia("het_han_muc")
        self.dp.tra_loi(self.da, {"q1": "B"}, "nhớ câu này")
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["session_id"]), ("tam_dung", "phien-1"))
        self.gia("ok")
        t = self.chay()
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G1"))
        self.assertTrue(self.nhan()[-1]["resume"] and "nhớ câu này" in self.nhan()[-1]["nhan"])

    def test_source_doi_thi_dung(self):
        self.gia("sua_source", GIA_SOURCE=str(self.src))
        t = self.chay()
        self.assertEqual(t["trang_thai"], "loi")
        self.assertIn("Cảnh 1.mp4", t["thong_bao"])

    def test_g1_chua_di_chuyen_thi_khong_qua(self):
        self.den_g1()
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tra_loi(self.da, {"q1": "A"})
        self.assertTrue(self.src.exists())

    def test_chi_di_chuyen_o_g1(self):
        self.chay()
        with self.assertRaises(LoiDieuPhoi):
            self.dp.duyet_source(self.da)

    def test_di_chuyen_roi_qua_g2(self):
        self.den_g1()
        self.dp.duyet_source(self.da)
        self.assertFalse(self.src.exists())
        self.dp.tra_loi(self.da, {"q1": "A"})
        self.dp.cho()
        self.assertEqual(trangthai.doc(self.da)["giai_doan"], "G2")

    def test_chua_sao_luu_can_xac_nhan(self):
        self.b["da_sao_luu"] = False
        self.da = self.dp.tao({**self.b, "ten": "C"})
        self.den_g1()
        with self.assertRaises(LoiDieuPhoi):
            self.dp.duyet_source(self.da)
        self.assertTrue(self.src.exists())
        self.dp.duyet_source(self.da, xac_nhan_chua_sao_luu=True)
        self.assertFalse(self.src.exists())

    def test_ba_chot_xin_dung_o_g1(self):
        self.da = self.dp.tao({**self.b, "ten": "D", "muc_duyet": 3})
        self.assertEqual(self.chay()["giai_doan"], "G1")
        self.assertIn("nhanh 3 chốt", self.nhan()[0]["nhan"])

    def test_duyet_g5_can_ban_cuoi(self):
        self.gia("khong_hoi")
        t = trangthai.doc(self.da)
        trangthai.ghi(self.da, {**t, "giai_doan": "G5", "trang_thai": "cho_duyet", "ket_qua": {"cau_hoi": []}})
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tra_loi(self.da, {})
        (self.da / "Export/Final/a.mp4").write_bytes(b"x")
        self.dp.tra_loi(self.da, {})
        self.assertEqual(trangthai.doc(self.da)["trang_thai"], "xong")

    def test_claude_khong_tu_danh_dau_xong(self):
        (self.da / "Export/Final/a.mp4").write_bytes(b"x")
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G4", "nhac": "da_chon"})
        self.gia("xong")
        self.assertEqual(self.chay()["trang_thai"], "cho_duyet")

    def test_duyet_mau_la_het_viec_cua_ai(self):
        self.gia("khong_hoi")
        trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G4", "nhac": "da_chon"})
        self.chay()
        n = len(self.nhan())
        self.assertIsNone(self.dp.uoc(self.da, trangthai.doc(self.da)))
        self.dp.tra_loi(self.da, {})
        t = trangthai.doc(self.da)
        self.assertEqual((t["giai_doan"], t["trang_thai"], len(self.nhan())), ("G5", "xong", n))

    def test_mau_con_cau_hoi(self):
        hoi = [{"id": "q1", "hoi": "Màu thế nào?", "lua_chon": ["Giữ", "Ấm hơn"], "de_xuat": 0}]
        goc = {**trangthai.doc(self.da), "giai_doan": "G4", "nhac": "da_chon", "trang_thai": "cho_duyet", "ket_qua": {"cau_hoi": hoi}}
        trangthai.ghi(self.da, goc)
        self.dp.tra_loi(self.da, {"q1": "Giữ"})
        self.assertEqual((trangthai.doc(self.da)["giai_doan"], (self.da / "nhan.jsonl").exists()), ("G5", False))
        trangthai.ghi(self.da, goc)
        self.dp.tra_loi(self.da, {"q1": "Ấm hơn"})  # chọn khác thì AI làm lại màu rồi mới chờ duyệt tiếp
        self.dp.cho()
        self.assertEqual((trangthai.doc(self.da)["giai_doan"], len(self.nhan())), ("G4", 1))
        self.assertIn("Ấm hơn", self.nhan()[0]["nhan"])

    def test_du_an_cu_dang_do_o_buoc_xuat(self):
        (self.da / "Export/Final/a.mp4").write_bytes(b"x")
        for tt in ("tam_dung", "loi", "moi"):
            trangthai.ghi(self.da, {**trangthai.doc(self.da), "giai_doan": "G5", "trang_thai": tt, "viec": {"nhan": "xuất đi", "ghi_chu": []}})
            self.dp.chay(self.da)
            t = trangthai.doc(self.da)
            self.assertEqual((t["trang_thai"], t["viec"], (self.da / "nhan.jsonl").exists(), (self.da / "Export/Final/a.mp4").exists()), ("xong", None, False, True))

    def test_tra_loi_khi_claude_bao_loi(self):
        self.gia("bao_loi")
        self.assertEqual(self.chay()["trang_thai"], "loi")
        with self.assertRaises(LoiDieuPhoi):
            self.dp.tra_loi(self.da, {})
        self.gia("ok")
        self.dp.tra_loi(self.da, {}, "source ở chỗ khác", duyet=False)
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"]), ("cho_duyet", "G0"))

    def test_hoi_khong_doi_giai_doan(self):
        self.chay()
        self.dp.hoi(self.da, "Sao chọn mẫu này?")
        self.dp.cho()
        t = trangthai.doc(self.da)
        self.assertEqual((t["trang_thai"], t["giai_doan"], t["ket_qua"]["tom_tat"]), ("cho_duyet", "G0", "Xong G0"))
        self.assertEqual([x["ai"] for x in self.dp.hoi_dap(self.da)], ["ban", "claude"])

    def test_ghi_chu_kem_tra_loi(self):
        self.chay()
        ghichu.them(self.da, "Export/Preview/a.mp4", 1, "đổi cảnh")
        self.dp.gui_ghi_chu(self.da, {"q1": "B"}, " nhanh hơn ")
        self.dp.cho()
        nhan = self.nhan()[-1]["nhan"]
        for chu in ("đổi cảnh", "Chọn? → B", "Lời nhắn thêm: nhanh hơn"):
            self.assertIn(chu, nhan)

    def test_ghi_chu(self):
        self.chay()
        ghichu.them(self.da, "Export/Preview/a.mp4", 42.5, "đổi cảnh")
        self.gia("het_han_muc")
        self.dp.gui_ghi_chu(self.da)
        self.dp.cho()
        self.assertEqual(len(ghichu.chua_gui(self.da)), 1)
        self.gia("ok")
        self.chay()
        self.assertEqual(ghichu.chua_gui(self.da), [])
        self.assertIn("00:00:42.500", self.nhan()[-1]["nhan"])


class Nhac(Vong):
    def dat(self, da=None, **k):
        trangthai.ghi(da or self.da, {**trangthai.doc(da or self.da), "trang_thai": "cho_duyet", "ket_qua": {"cau_hoi": []}, **k})

    def lam(self, ham, *a):
        getattr(self.dp, ham)(self.da, *a)
        self.dp.cho()
        t = trangthai.doc(self.da)
        return t["trang_thai"], t["giai_doan"], t["nhac"]

    def bo_nhac(self, ten="x.mp3"):
        (self.da / "Sound/Music").mkdir(parents=True, exist_ok=True)
        (self.da / "Sound/Music" / ten).write_bytes(ten.encode())

    def tu_dau(self, muc):
        self.da = self.dp.tao({**self.b, "ten": f"M{muc}", "muc_duyet": muc})
        self.dat(giai_doan="G1" if muc == 3 else "G2")
        with mock.patch("mebo.source.da_di_chuyen", return_value=True):
            return self.lam("tra_loi", {})

    def test_ca_hai_muc_deu_dung_hai_lan(self):
        for muc in (6, 3):
            self.assertEqual(self.tu_dau(muc), ("cho_duyet", "G3", "goi_y"))
            with self.assertRaises(LoiDieuPhoi):
                self.dp.tra_loi(self.da, {})
            self.assertEqual(trangthai.doc(self.da)["nhac"], "goi_y")
            with self.assertRaises(LoiDieuPhoi):
                self.dp.dung_nhac(self.da, ["Sound/Music/x.mp3"])
            self.bo_nhac()
            self.assertEqual(self.lam("dung_nhac", ["Sound/Music/x.mp3"]), ("cho_duyet", "G3", "nghe"))
            with self.assertRaises(LoiDieuPhoi):
                self.dp.chon_phuong_an(self.da, "z")
            self.assertEqual(self.lam("chon_phuong_an", "b"), ("cho_duyet", "G3", "da_chon"))
            self.assertFalse(self.nhan()[-1]["resume"])  # kết quả tìm nhạc không theo sang bước dựng
            n = [x["nhan"] for x in self.nhan()]
            self.assertTrue("BƯỚC NHẠC: goi_y" in n[-3] and "BƯỚC NHẠC: nghe" in n[-2] and "Êm b" in n[-1] and "BƯỚC NHẠC" not in n[-1])
            self.assertEqual("Giai đoạn 2" in n[-3], muc == 3)
            self.assertEqual(self.lam("tra_loi", {})[2], "da_chon")

    def test_co_san_nhac_thi_hoi_tung_phan(self):
        self.dat(giai_doan="G2")
        self.bo_nhac()
        self.bo_nhac("y.mp3")
        ghi_json(self.da / "Project/Docs/app/canh-phim.json", {"canh": [{"id": "SC01", "ten": "Cầu", "phan": "Mở đầu", "giay": 5}, {"id": "SC02", "ten": "Chợ", "phan": "Ở chợ", "giay": 4}, {"id": "SC03", "ten": "Bà cười", "phan": "Ở chợ", "giay": 3}]})
        self.assertEqual(self.lam("tra_loi", {}, "giữ cảnh cuối thật chậm"), ("cho_duyet", "G3", "goi_y"))
        self.assertFalse((self.da / "nhan.jsonl").exists())  # hỏi ngay, không gọi AI
        self.assertEqual(self.lam("dung_nhac", ["Sound/Music/x.mp3", "Sound/Music/y.mp3"], {"Sound/Music/x.mp3": ["Ở chợ", "phần lạ"]}), ("cho_duyet", "G3", "nghe"))
        nhan = self.nhan()[-1]["nhan"]
        self.assertIn("x.mp3: dùng cho phần «Ở chợ» (SC02, SC03)", nhan)
        self.assertIn("y.mp3: bạn tự chọn phần hợp", nhan)
        self.assertIn("giữ cảnh cuối thật chậm", nhan)  # điều nhắn lúc duyệt Phân tích không bị mất
        self.assertNotIn("phần lạ", nhan)
        self.assertNotIn("giu", trangthai.doc(self.da))
        self.assertEqual(nhac.doc(self.da)["gan"], {"Sound/Music/x.mp3": ["Ở chợ"], "Sound/Music/y.mp3": []})
        n = len(self.nhan())
        self.assertEqual(len(self.nhan()), n)
        self.assertEqual(self.lam("chua_hop", ""), ("cho_duyet", "G3", "goi_y"))
        self.assertEqual(len(self.nhan()), n)  # không tốn lượt AI nào
        self.assertEqual(self.lam("goi_y_lai", "vui hơn"), ("cho_duyet", "G3", "goi_y"))
        self.assertIn("vui hơn", self.nhan()[-1]["nhan"])
        self.assertEqual(self.lam("khong_nhac"), ("cho_duyet", "G3", "da_chon"))
        self.assertIn("không dùng nhạc", self.nhan()[-1]["nhan"])

    def test_muc_ba_co_nhac_thi_khong_tim_bai(self):
        self.da = self.dp.tao({**self.b, "ten": "M3n", "muc_duyet": 3})
        self.dat(giai_doan="G1")
        self.bo_nhac()
        with mock.patch("mebo.source.da_di_chuyen", return_value=True):
            self.assertEqual(self.lam("tra_loi", {}), ("cho_duyet", "G3", "goi_y"))
        self.assertIn("KHÔNG tìm bài", self.nhan()[-1]["nhan"])

    def test_du_an_ban_truoc_di_tiep_nhu_cu(self):
        for g, sau in (("G3", "G4"),):
            self.dat(giai_doan=g)
            t = trangthai.doc(self.da)
            del t["nhac"]
            trangthai.ghi(self.da, t)
            self.assertEqual(self.lam("tra_loi", {}), ("cho_duyet", sau, None))
            self.assertNotIn("BƯỚC NHẠC", self.nhan()[-1]["nhan"])

    def test_thieu_bai_thi_bao_va_chay_lai_dung_buoc(self):
        self.gia("it_bai")
        self.assertEqual(self.tu_dau(6), ("loi", "G3", "goi_y"))
        self.assertIn("5 bài", trangthai.doc(self.da)["thong_bao"])
        self.gia("ok")
        self.assertEqual(self.lam("chay"), ("cho_duyet", "G3", "goi_y"))
        self.assertIn("BƯỚC NHẠC: goi_y", self.nhan()[-1]["nhan"])

    def test_tat_giua_chung_giu_dung_buoc(self):
        self.tu_dau(6)
        self.bo_nhac()
        self.gia("het_han_muc")
        self.assertEqual(self.lam("dung_nhac", ["Sound/Music/x.mp3"]), ("tam_dung", "G3", "nghe"))
        self.gia("ok")
        self.assertEqual(self.lam("chay"), ("cho_duyet", "G3", "nghe"))
        self.assertIn("Sound/Music/x.mp3", self.nhan()[-1]["nhan"])
        self.assertTrue((self.da / "Sound/Music/x.mp3").exists())

    def test_lam_lai_nhac(self):
        with self.assertRaises(LoiDieuPhoi):
            self.dp.lam_lai_nhac(self.da)
        self.dat(giai_doan="G5", trang_thai="xong")
        (self.da / "Export/Final/a.mp4").write_bytes(b"ban cu")
        cu = self.da / "Project/Docs/vedit.py"
        cu.write_text("cu", encoding="utf-8")
        (self.da / "Project/Docs/nhac.py").unlink()
        with mock.patch("mebo.luu.luu", side_effect=OSError("hết chỗ")), self.assertRaises(OSError):
            self.dp.lam_lai_nhac(self.da)
        self.assertEqual((trangthai.doc(self.da)["trang_thai"], cu.read_text(encoding="utf-8")), ("xong", "cu"))
        self.assertEqual(self.lam("lam_lai_nhac"), ("cho_duyet", "G3", "goi_y"))
        self.assertEqual(luu.cac_moc(self.da)[0]["ghi"], "Trước khi làm lại nhạc")
        kho = Path(self.dp.cd["skill"]) / "scripts"
        for f in ("vedit.py", "nhac.py"):
            self.assertEqual((self.da / "Project/Docs" / f).read_bytes(), (kho / f).read_bytes())
        self.assertEqual((self.da / "Export/Final/a.mp4").read_bytes(), b"ban cu")
        with self.assertRaises(LoiDieuPhoi):
            self.dp.lam_lai_nhac(self.da)

    def test_du_an_cu_dang_dung_duoc_cap_nhat_cong_cu(self):
        """Dự án của bản trước đang ở G3 thì vedit.py cũ sẽ lặng lẽ bỏ qua cột muc."""
        self.dat(giai_doan="G3", trang_thai="loi")
        d = self.da / "Project/Docs"
        (d / "vedit.py").write_text("cu", encoding="utf-8")
        (d / "nhac.py").unlink()
        self.lam("chay")
        self.assertIsNone(trangthai.doc(self.da)["nhac"])
        for f in ("vedit.py", "nhac.py"):
            self.assertEqual((d / f).read_bytes(), (Path(self.dp.cd["skill"]) / "scripts" / f).read_bytes())

    def test_ghi_chu_cho_chon_nhac_xong(self):
        self.tu_dau(6)
        ghichu.them(self.da, "Export/Preview/a.mp4", 1, "x")
        with self.assertRaises(LoiDieuPhoi):
            self.dp.gui_ghi_chu(self.da)
        self.assertEqual(len(ghichu.chua_gui(self.da)), 1)


class GhiChu(unittest.TestCase):
    def test_moc_giay(self):
        self.assertEqual([ghichu.moc(x) for x in (0, 42.5, 59.96, 125.04, 3725)], ["00:00:00.000", "00:00:42.500", "00:00:59.960", "00:02:05.040", "01:02:05.000"])

    def test_ghi_chu_ca_doan(self):
        with tempfile.TemporaryDirectory() as t:
            ghichu.them(Path(t), "a.mp4", 1, "bỏ đoạn", 3.5)
            ghichu.them(Path(t), "a.mp4", 9, "sáng hơn")
            v1 = [{"file": f"A{i}.mp4", "dau": i * 2.0, "dai": 2.0} for i in range(5)]
            x = ghichu.thanh_loi_nhan(ghichu.chua_gui(Path(t)), lambda v: v1).split("\n")
            self.assertEqual(x[0], "- a.mp4 từ 00:00:01.000 đến 00:00:03.500: bỏ đoạn [trên V1: đoạn 1 A0.mp4 (00:00:00.000 tới 00:00:02.000), đoạn 2 A1.mp4 (00:00:02.000 tới 00:00:04.000)]")
            self.assertEqual(x[1], "- a.mp4 tại 00:00:09.000: sáng hơn [trên V1: đoạn 5 A4.mp4 (00:00:08.000 tới 00:00:10.000)]")
            self.assertIn("chỉ sửa trong đoạn đó", x[2])
            for den in (1, .5):
                with self.assertRaises(ValueError):
                    ghichu.them(Path(t), "a.mp4", 1, "x", den)

    def test_xoa_va_loi_rong(self):
        with tempfile.TemporaryDirectory() as t:
            a = ghichu.them(Path(t), "a.mp4", 1, "x")
            ghichu.xoa(Path(t), a["id"])
            self.assertEqual(ghichu.chua_gui(Path(t)), [])
            with self.assertRaises(ValueError):
                ghichu.them(Path(t), "a.mp4", 1, "  ")


class LoiGiaoViec(unittest.TestCase):
    def test_nhac_viet_cau_hoi_ngan(self):
        """Phiên nối tiếp hay theo nếp cũ, nên mỗi lượt đều phải nhắc mẫu thẻ. Bước nhạc không có câu hỏi thì không nhắc."""
        from mebo.dieuphoi import DieuPhoi
        d = DieuPhoi.__new__(DieuPhoi)
        d.cd = {}
        t = {"giai_doan": "G3", "muc_duyet": 6, "nhac": "da_chon"}
        loi = d._giao(t)
        for x in ("8 chữ", "4 chữ", "phu", "hinh"):
            self.assertIn(x, loi)
        self.assertNotIn("4 chữ", d._giao({**t, "nhac": "goi_y"}))


if __name__ == "__main__":
    unittest.main()
