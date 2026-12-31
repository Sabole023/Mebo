import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

from mebo import khotang as K

SKILL = Path(__file__).parent.parent / "quy-trinh/skills/dung-video"
QUY_UOC = Path(__file__).parent.parent / "quy-uoc-app.md"
sys.path.insert(0, str(SKILL / "scripts"))
from kiem_kho_tang import CAN  # noqa: E402

BA = """Cảnh 1. Cầu lúc sáng sớm, sương.
Cảnh 2. Bà ở chợ. "Cá này tươi, bà mua về nấu."
Cảnh 3. Bữa cơm gia đình, lật album ảnh cũ, nhớ lại ngày xưa.
Cảnh 4. Bà vẫy tay tạm biệt."""


class KhoTang(unittest.TestCase):
    def setUp(self):
        self.da = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.da / "Project/Docs/app").mkdir(parents=True)

    def ten(self, gd, b, chu=""):
        (self.da / "Project/Docs/kich-ban.txt").write_text(chu, encoding="utf-8")
        chon, _ = K.chon(SKILL, gd, K.tin_hieu(self.da, b))
        return {(m.file, m.ten) for m in chon}

    def co(self, ds, file, dau):
        return any(f == file and t.startswith(dau) for f, t in ds)

    def test_bang_chon_khop_kho_tang(self):
        """Đổi tên một mục trong kho tàng mà quên bảng chọn thì mục đó sẽ âm thầm mất."""
        self.assertEqual(K.thieu(SKILL), [])
        co = {(m.file, m.ten) for m in K.doc(SKILL)}
        self.assertEqual({x for x in co if not any(x[0] == f and x[1].startswith(d) for f, d, *_ in K.BANG)}, set())
        self.assertNotEqual(K.thieu(self.da), [])

    def test_loc_theo_kich_ban(self):
        v = {"the_loai": "Vlog", "nhac": "de_xuat", "phu_de": "nghe"}
        a = self.ten(["G3"], v, BA)
        self.assertTrue(self.co(a, 5, "1. Món đồ"))
        self.assertTrue(self.co(a, 5, "2. Cảnh cũ"))
        self.assertTrue(self.co(a, 3, "7. Phụ đề"))
        self.assertFalse(self.co(a, 5, "12. Kỷ yếu"))
        b = self.ten(["G3"], {**v, "phu_de": "khong", "nhac": "khong"}, "Một ngày ở xưởng rèn, bác thợ kể chuyện nghề.")
        self.assertTrue(self.co(b, 5, "6. Chân dung"))
        self.assertFalse(self.co(b, 3, "4. Kết thúc một bài nhạc"))
        self.assertFalse(self.co(b, 3, "7. Phụ đề"))
        self.assertTrue(self.co(self.ten(["G3"], v, "Lop minh tot nghiep, ky yeu cuoi nam"), 5, "12. Kỷ yếu"))  # gõ không dấu
        self.assertTrue(self.co(self.ten(["G3"], v, "Grandma opens an old album. A craftsman at work."), 5, "1. Món đồ"))

    def test_doc_het_kich_ban_dai(self):
        """Chi tiết nằm cuối một kịch bản rất dài vẫn phải được thấy."""
        self.assertTrue(self.co(self.ten(["G3"], {"the_loai": "Vlog"}, "Đi dạo. " * 20000 + "Cuối phim cả lớp chụp ảnh kỷ yếu."), 5, "12. Kỷ yếu"))

    def test_cot_loi_luon_co(self):
        """Phim nào cũng phải có chuyện, nhịp, cách cắt, âm thanh, mối nối và phần tự soát; mỗi file bắt buộc ít nhất một mục."""
        for b, chu in (({}, ""), ({"the_loai": "Quảng cáo", "nhac": "khong"}, "x"), ({"the_loai": "MV"}, BA)):
            ds = self.ten(["G3"], b, chu)
            for f, t in ((1, "Kể chuyện"), (1, "Nhịp cắt"), (4, "Biết lúc nào"), (4, "Bảy kiểu cắt"), (4, "Vẽ bản đồ"), (4, "Thiết kế âm thanh"),
                         (6, "A. "), (6, "B. "), (6, "C. "), (8, "1. "), (8, "4. "), (8, "9. "), (3, "2. Sáu lỗi")):
                self.assertTrue(self.co(ds, f, t), (b, f, t))
            for g, can in CAN.items():
                self.assertLessEqual(set(can), {f for f, _ in self.ten([g], b, chu)}, (g, b))

    def ghep(self, gd, b, nhac=False, chu=BA):
        (self.da / "Project/Docs/kich-ban.txt").write_text(chu, encoding="utf-8")
        return K.ghep(SKILL, QUY_UOC, self.da, b, gd, nhac)

    def test_ghep_du_luat_va_quy_trinh(self):
        b = {"the_loai": "Vlog", "nhac": "de_xuat", "phu_de": "nghe", "khoang_lang": "vua"}
        x = self.ghep(["G3"], b)
        for co in ("Không sửa, đổi tên hay xóa nội dung file gốc", "cho-duyet.json", "Gặp các trường hợp này thì hỏi ngay", "## Bước 1: Tìm chuyện", "## plan.csv",
                   "## Tự chấm trước khi gửi", "kiem_kho_tang.py G3", "tối đa 25 dòng", "tieng_noi.py", "Mục còn lại"):
            self.assertIn(co, x)
        self.assertNotIn("tối đa 60 dòng", x)
        self.assertNotIn("CLAUDE_SKILL_DIR", x)
        self.assertNotIn("](http", x)
        self.assertNotIn("đọc trọn `kho-tang", x)
        self.assertTrue("Một vòng xuất" in x and "-v error" in x)
        self.assertNotIn("Một vòng xuất", self.ghep(["G2"], b))
        self.assertIn("Soát riêng tư", self.ghep(["G0", "G1"], b))
        self.assertNotIn("Soát riêng tư", x)
        self.assertEqual((self.da / "Project/Docs/app/huong-dan-G3.md").read_text(encoding="utf-8"), x)

    def test_buoc_nhac_chi_can_phan_nhac(self):
        x = self.ghep(["G3"], {"the_loai": "Vlog"}, nhac=True)
        self.assertIn("**`goi_y`**", x)
        self.assertNotIn("## plan.csv", x)
        self.assertLess(len(x), len(self.ghep(["G3"], {"the_loai": "Vlog"})) / 2)

    def test_chi_cho_mo_danh_sach_hieu_ung(self):
        f = "Project/Docs/quy-trinh/quy-trinh/3b-hieu-ung-va-chu.md"
        self.assertIn(f"mở `{f}`", self.ghep(["G3"], {"the_loai": "Vlog"}))
        self.assertTrue((SKILL / f.removeprefix("Project/Docs/quy-trinh/")).is_file())  # đúng chỗ antigravity.chuan_bi chép tới
        self.assertNotIn(f, self.ghep(["G4"], {"the_loai": "Vlog"}))
        self.assertNotIn(f, self.ghep(["G3"], {"the_loai": "Vlog"}, nhac=True))

    def test_gon_hon_ban_du(self):
        qt = {}
        for p in (SKILL / "quy-trinh").glob("*.md"):  # một bước có thể có hai file, như 3-dung và 3b
            qt[p.name[0]] = qt.get(p.name[0], 0) + len(p.read_text(encoding="utf-8"))
        kt = {int(p.name.split("-")[0]): len(p.read_text(encoding="utf-8")) for p in (SKILL / "kho-tang").glob("[0-9]*.md")}
        luat = len((SKILL / "SKILL.md").read_text(encoding="utf-8")) + len(QUY_UOC.read_text(encoding="utf-8"))
        for g, q in ((["G0", "G1"], "01"), (["G2"], "2"), (["G3"], "3"), (["G4"], "45"), (["G5"], "6")):
            du = luat + sum(qt[i] for i in q) + sum(kt[i] for i in {i for x in g for i in CAN[x]})
            self.assertLess(len(self.ghep(g, {"the_loai": "Vlog", "phu_de": "nghe", "nhac": "de_xuat"})), du * .7, g)

    def test_muc_con_lai_mo_dung_dong(self):
        (self.da / "Project/Docs/kich-ban.txt").write_text("", encoding="utf-8")
        _, con = K.chon(SKILL, ["G3"], K.tin_hieu(self.da, {}))
        for m in con:
            dong = next((SKILL / "kho-tang").glob(f"{m.file}-*.md")).read_text(encoding="utf-8").splitlines()
            self.assertEqual(re.sub(r"^#+ ", "", dong[m.tu - 1]), m.ten)
            self.assertLessEqual(m.den, len(dong))

    def test_preset_theo_the_loai_va_kich_ban(self):
        n = lambda loai, chu="": K.chon_nen(loai, chu)
        self.assertEqual(n("vlog", "chuyến đi hà giang, sân bay"), ["vlog_di"])
        self.assertEqual(n("vlog", "sáng bình yên, pha cà phê"), ["vlog_yen"])
        self.assertEqual(n("quảng cáo", "món ăn mới, đầu bếp nấu")[:2], ["quang_cao", "am_thuc"])  # người dùng chọn loại thì giữ, kịch bản thêm nền phụ
        self.assertEqual(n("", "cô dâu, chú rể, đám cưới")[0], "su_kien")
        self.assertEqual(n("", "abc"), [])
        self.assertEqual({(f, d) for p in K.NEN.values() for f, d in p.muc} - {x[:2] for x in K.BANG}, set())
        bang = (SKILL / "kho-tang/1-tong-quan.md").read_text(encoding="utf-8") + (SKILL / "kho-tang/6-so-do-nhip-va-the-loai.md").read_text(encoding="utf-8")
        for p in K.NEN.values():
            self.assertTrue(set(p.mau) <= set(K.MAU) and len(p.mau) == 3, p.ten)
            self.assertIn("| " + p.hang if p.hang else "", bang, p.ten)

    def test_hai_chi_khi_nguoi_dung_chon(self):
        """Kịch bản có vui tới đâu cũng không tự bật phần Hài; chọn Vlog + Hài thì vẫn giữ nền Vlog."""
        chu = "Kịch bản hài hước, tấu hài, comedy, cả nhà cười."
        for b in ({"the_loai": "Vlog"}, {"the_loai": "de_xuat"}, {"the_loai": "Vlog + Hài", "ai_the": ["the_loai"]}, {"the_loai": "Vlog", "ghi_chu": "hài"}):
            for g in CAN:
                self.assertFalse(any(f == 9 for f, _ in self.ten([g], b, chu)), (b, g))
        b = {"the_loai": "Vlog + Hài"}
        ds = self.ten(["G3"], b, "chuyến đi hà giang")
        self.assertEqual({t for f, t in ds if f == 9}, {m.ten for m in K.doc(SKILL) if m.file == 9})
        self.assertEqual(K.tin_hieu(self.da, b)["nen"].split()[0], "vlog_di")
        self.assertTrue(any(f == 9 for f, _ in self.ten(["G2"], {"the_loai": "Hài"}, chu)))
        self.assertIn("[gài 1]", self.ghep(["G3"], b))

    def test_recap(self):
        """Người dùng chọn Recap, hoặc kịch bản cho thấy là phim nhìn lại, thì có trọn file 11; phim khác thì không."""
        tron = {m.ten for m in K.doc(SKILL) if m.file == 11}
        self.assertEqual(len(tron), 9)
        for b, chu in (({"the_loai": "Recap", "nhac": "de_xuat"}, ""), ({"the_loai": "Vlog, Recap", "nhac": "de_xuat"}, "Chuyến đi du lịch"), ({"the_loai": "de_xuat", "nhac": "de_xuat"}, "Recap một năm của công ty")):
            self.assertEqual({t for f, t in self.ten(["G3"], b, chu) if f == 11}, tron)
        self.assertTrue(any(f == 11 and t.startswith("4.") for f, t in self.ten(["G2"], {"the_loai": "Recap"}, "")))
        self.assertFalse(any(f == 11 for f, _ in self.ten(["G3"], {"the_loai": "Vlog"}, "Chuyến đi Hà Giang")))

    def test_doc_duoc_file_hai_chu_so(self):
        self.assertTrue(any(m.file == 10 for m in K.doc(SKILL)))
        self.assertTrue(any(f == 10 for f, _ in self.ten(["G3"], {"the_loai": "Vlog"})))

    def test_kho_rieng_chua_co_hai_file_moi_van_dung_ban_gon(self):
        import shutil
        k = self.da / "skill"
        shutil.copytree(SKILL, k, ignore=shutil.ignore_patterns("scripts", "__pycache__"))
        for f in (*k.glob("kho-tang/9-*.md"), *k.glob("kho-tang/1[01]-*.md")):
            f.unlink()
        self.assertEqual(K.thieu(k), [])
        (k / "kho-tang/8-moi-noi-va-chon-nhac.md").unlink()
        self.assertNotEqual(K.thieu(k), [])

    def test_moi_phim_chon_lai(self):
        """Đổi kịch bản thì lựa chọn phải đổi theo, không dùng lại của lần trước."""
        b = {"the_loai": "Vlog", "nhac": "de_xuat"}
        a, c = self.ghep(["G3"], b, chu="Chuyến đi Hà Giang, thử thách 24 giờ."), self.ghep(["G3"], b, chu="Lớp mình tốt nghiệp, cả lớp chụp kỷ yếu.")
        self.assertIn("[File 5] 10. Thử thách", a)
        self.assertNotIn("[File 5] 12.", a)
        self.assertIn("[File 5] 12. Kỷ yếu", c)
        self.assertNotIn("[File 5] 10. Thử thách", c)
        ra = {k: frozenset(x for x in self.ten(["G3"], {"the_loai": k, "nhac": "de_xuat"}) if x[0] == 5) for k in ("Vlog", "MV", "Recap", "Quảng cáo", "Phỏng vấn", "Phim ngắn")}
        self.assertEqual(len(set(ra.values())), 6)

    def test_file_hong_khong_lam_dung(self):
        (self.da / "Project/Docs/app/kich-ban.json").write_text("{hong", encoding="utf-8")
        (self.da / "Project/Docs/scan").mkdir()
        (self.da / "Project/Docs/scan/inventory.csv").write_bytes(b"\xff\xfe\x00")
        self.assertIn("## plan.csv", self.ghep(["G3"], {"the_loai": None, "nhac": ["x.mp3"], "ghi_chu": 5}))


if __name__ == "__main__":
    unittest.main()
