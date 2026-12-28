import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from mebo import kichban as K
from mebo import tai_lieu as T

sys.path.insert(0, str(Path(T.__file__).parent / "kem"))
M = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
P = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
R = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>'
TT = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'


def pdf(*trang: str) -> bytes:
    """PDF nhỏ nhất, mỗi chuỗi một trang; chuỗi rỗng là trang không có chữ."""
    vat = ["<</Type/Catalog/Pages 2 0 R>>", f"<</Type/Pages/Count {len(trang)}/Kids[{' '.join(f'{4 + 2 * i} 0 R' for i in range(len(trang)))}]>>",
           "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    for i, chu in enumerate(trang):
        s = f"BT /F1 12 Tf 72 700 Td ({chu}) Tj ET" if chu else "0 0 10 10 re f"
        vat += [f"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Resources<</Font<</F1 3 0 R>>>>/Contents {5 + 2 * i} 0 R>>", f"<</Length {len(s)}>>stream\n{s}\nendstream"]
    ra, vi = b"%PDF-1.4\n", []
    for i, v in enumerate(vat, 1):
        vi.append(len(ra))
        ra += f"{i} 0 obj{v}endobj\n".encode()
    x = len(ra)
    return ra + (f"xref\n0 {len(vat) + 1}\n0000000000 65535 f \n" + "".join(f"{v:010} 00000 n \n" for v in vi) + f"trailer<</Size {len(vat) + 1}/Root 1 0 R>>\nstartxref\n{x}\n%%EOF").encode()


class TaiLieu(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def zip(self, ten, **f):
        p = self.d / ten
        with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
            for k, v in f.items():
                z.writestr(k.replace("__", "/").replace("_xml", ".xml"), v)
        return p

    def xlsx(self, *hang, ten="Cảnh.xlsx", an=""):
        return self.zip(ten, xl__workbook_xml=f'<workbook {M}><sheets><sheet name="Danh sách" r:id="r1"/><sheet name="Nháp" state="hidden" r:id="r2"/>{an}</sheets></workbook>',
                        **{"xl/_rels/workbook.xml.rels": R % (f'<Relationship Id="r1" Type="{TT}worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="r2" Type="{TT}worksheet" Target="/xl/worksheets/sheet2.xml"/><Relationship Id="r3" Type="{TT}sharedStrings" Target="sharedStrings.xml"/><Relationship Id="r4" Type="{TT}styles" Target="styles.xml"/>'),
                           "xl/sharedStrings.xml": f"<sst {M}><si><t>Cảnh</t></si><si><r><t>Lời </t></r><r><t>thoại</t></r></si><si><t>Thời lượng</t></si></sst>",
                           "xl/styles.xml": f'<styleSheet {M}><numFmts><numFmt numFmtId="170" formatCode="mm:ss"/></numFmts><cellXfs><xf numFmtId="0"/><xf numFmtId="14"/><xf numFmtId="20"/><xf numFmtId="170"/><xf numFmtId="9"/></cellXfs></styleSheet>',
                           "xl/worksheets/sheet1.xml": f"<worksheet {M}><sheetData>{''.join(f'<row>{h}</row>' for h in hang)}</sheetData></worksheet>",
                           "xl/worksheets/sheet2.xml": f'<worksheet {M}><sheetData><row><c r="A1" t="inlineStr"><is><t>BÍ MẬT</t></is></c></row></sheetData></worksheet>'})

    DAU = '<c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c><c r="D1" t="s"><v>2</v></c>'

    def test_excel_moi_hang_mot_dong_kem_ten_cot(self):
        p = self.xlsx('<c r="A1" t="inlineStr"><is><t>Phim Huế</t></is></c>', self.DAU,
                      '<c r="A3"><v>1</v></c><c r="B3" t="str"><f>X</f><v>Mẹ ơi,\ncon về</v></c><c r="C3" t="e"><v>#N/A</v></c><c r="D3" s="2"><v>0.00347222222222222</v></c>', "",
                      '<c r="A5"><v>2.5</v></c><c r="D5" s="3"><v>0.000868055555555556</v></c>', '<c r="A6" s="1"><v>46384</v></c><c r="B6" s="4"><v>0.5</v></c>')
        self.assertEqual(T.doc(p)[0], "Phim Huế\nCảnh | Lời thoại | Thời lượng\nCảnh: 1 | Lời thoại: Mẹ ơi, con về | Thời lượng: 0:05\nCảnh: 2.5 | Thời lượng: 01:15\nCảnh: 28/12/2026 | Lời thoại: 50%")

    def test_excel_khong_co_hang_ten_cot_van_du_chu(self):
        p = self.xlsx('<c r="A1"><v>1</v></c><c r="B1" t="inlineStr"><is><t>Bà đi chợ</t></is></c>', '<c r="A2"><v>2</v></c><c r="B2" t="inlineStr"><is><t>Mưa</t></is></c>')
        self.assertEqual(T.doc(p)[0], "1 | Bà đi chợ\n2 | Mưa")

    def test_csv(self):
        for ten, chu, ma in (("a.csv", "Cảnh;Lời\n1;Chào, mẹ\n", "utf-8-sig"), ("b.csv", 'Cảnh,Lời\n1,"Chào, mẹ"\n', "utf-8"), ("c.tsv", "Cảnh\tLời\n1\tChào, mẹ\n", "utf-16")):
            (self.d / ten).write_bytes(chu.encode(ma))
            self.assertEqual(T.doc(self.d / ten)[0], "Cảnh | Lời\nCảnh: 1 | Lời: Chào, mẹ", ten)

    def test_powerpoint_dung_thu_tu_kem_ghi_chu(self):
        o = lambda chu, dau="": f"<p:sp>{dau}<p:txBody><a:p><a:r><a:t>{chu}</a:t></a:r></a:p></p:txBody></p:sp>"
        trang = lambda than, them="": f"<p:sld {P} {them}><p:cSld><p:spTree>{than}</p:spTree></p:cSld></p:sld>"
        p = self.zip("a.pptx", **{"ppt/presentation.xml": f'<p:presentation {P}><p:sldIdLst><p:sldId id="1" r:id="r2"/><p:sldId id="2" r:id="r1"/><p:sldId id="3" r:id="r3"/></p:sldIdLst></p:presentation>',
                                  "ppt/_rels/presentation.xml.rels": R % "".join(f'<Relationship Id="r{i}" Type="{TT}slide" Target="slides/slide{i}.xml"/>' for i in (1, 2, 3)),
                                  "ppt/slides/slide1.xml": trang(o("Chợ sớm")), "ppt/slides/slide2.xml": trang(o("Cầu")), "ppt/slides/slide3.xml": trang(o("Ẩn"), 'show="0"'),
                                  "ppt/slides/_rels/slide2.xml.rels": R % f'<Relationship Id="r9" Type="{TT}notesSlide" Target="../notesSlides/notesSlide1.xml"/>',
                                  "ppt/notesSlides/notesSlide1.xml": f'<p:notes {P}><p:cSld><p:spTree>{o("Đọc chậm", "<p:nvSpPr><p:nvPr><p:ph type=&quot;body&quot;/></p:nvPr></p:nvSpPr>".replace("&quot;", chr(34)))}{o("7", "<p:nvSpPr><p:nvPr><p:ph type=&quot;sldNum&quot;/></p:nvPr></p:nvSpPr>".replace("&quot;", chr(34)))}</p:spTree></p:cSld></p:notes>'})
        self.assertEqual(T.doc(p)[0], "# Trang 1\nCầu\nGhi chú: Đọc chậm\n\n# Trang 2\nChợ sớm")

    def test_pdf(self):
        p = self.d / "a b.pdf"
        p.write_bytes(pdf("Canh 1 cau", "Canh 2 cho"))
        self.assertEqual(T.doc(p), ("Canh 1 cau\nCanh 2 cho", ""))
        p.write_bytes(pdf("Canh 1", "", "Canh 3", ""))
        self.assertEqual(T.doc(p), ("Canh 1\nCanh 3", "Trang 2, 4 là ảnh, chưa đọc được"))
        for than, loi in ((pdf("", ""), "ảnh scan"), (b"%PDF-1.4 hong", "Không đọc được")):
            p.write_bytes(than)
            with self.assertRaisesRegex(T.LoiTaiLieu, loi):
                T.doc(p)

    def test_pdf_co_mat_khau(self):
        import io
        from pypdf import PdfReader, PdfWriter
        w = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf("Canh 1"))))
        w.encrypt("x", algorithm="RC4-128")
        w.write(p := self.d / "a.pdf")
        with self.assertRaisesRegex(T.LoiTaiLieu, "mật khẩu"):
            T.doc(p)

    def test_pdf_doc_qua_lau_thi_bo(self):
        p = self.d / "a.pdf"
        p.write_bytes(pdf("a"))
        with mock.patch.object(T.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)), self.assertRaisesRegex(T.LoiTaiLieu, "quá lâu"):
            T.doc(p)

    def test_file_doi_cu_va_file_no(self):
        for ten, chu in (("a.doc", r"\.docx"), ("a.xls", r"\.xlsx"), ("a.ppt", r"\.pptx"), ("a.zip", "Word, PDF")):
            (self.d / ten).write_bytes(b"x")
            with self.assertRaisesRegex(T.LoiTaiLieu, chu):
                T.doc(self.d / ten)
        with mock.patch.object(T, "NO_NHAT", 1000), self.assertRaisesRegex(T.LoiTaiLieu, "quá lớn"):
            T.doc(self.zip("no.docx", word__document_xml="a" * 5000))
        (self.d / "khoa.xlsx").write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")
        with self.assertRaisesRegex(T.LoiTaiLieu, "mật khẩu"):
            T.doc(self.d / "khoa.xlsx")


class NhieuFile(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for ten, chu in (("Lời.txt", "Mẹ ơi"), ("Cảnh.csv", "Cảnh,Nơi\n1,Cầu\n"), ("hỏng.docx", "x")):
            (self.d / ten).write_text(chu, encoding="utf-8")

    def ds(self, *ten):
        return [str(self.d / t) for t in ten]

    def test_noi_dung_thu_tu_va_bo_file_hong(self):
        kq = K.mo_cac_file(self.ds("Cảnh.csv", "hỏng.docx", "Lời.txt"))
        self.assertEqual(kq["chu"], "=== Cảnh.csv ===\nCảnh | Nơi\nCảnh: 1 | Nơi: Cầu\n\n=== Lời.txt ===\nMẹ ơi")
        self.assertEqual([x["ten"] for x in kq["loi"]], ["hỏng.docx"])

    def test_mot_file_khong_ghi_ten_tru_khi_noi(self):
        self.assertEqual(K.mo_cac_file(self.ds("Lời.txt"))["chu"], "Mẹ ơi")
        self.assertEqual(K.mo_cac_file(self.ds("Lời.txt"), True)["chu"], "=== Lời.txt ===\nMẹ ơi")

    def test_khong_file_nao_doc_duoc_hoac_qua_nhieu(self):
        with self.assertRaisesRegex(K.LoiKichBan, "Word"):
            K.mo_cac_file(self.ds("hỏng.docx"))
        with self.assertRaisesRegex(K.LoiKichBan, "20 file"):
            K.mo_cac_file(self.ds("Lời.txt") * 21)
        with mock.patch.object(K, "DAI_NHAT", 20), self.assertRaisesRegex(K.LoiKichBan, "quá dài"):
            K.mo_cac_file(self.ds("Lời.txt", "Cảnh.csv"))

    def test_bang_khong_co_loi_thoai_thi_khong_can_nghe(self):
        self.assertFalse(K.co_thoai("Cảnh | Nơi\nCảnh: 1 | Nơi: Cầu"))
        self.assertTrue(K.co_thoai("Cảnh | Lời thoại\nCảnh: 1 | Lời thoại: Mẹ ơi"))

    def test_dan_ai_ve_ten_file(self):
        nhan = lambda chu: K._loi_nhan({"kieu": "co", "chu": chu}, [], [], {}, [], set(), 0)
        self.assertIn("tên file", nhan("=== a.txt ===\nx\n\n=== b.txt ===\ny"))
        self.assertNotIn("tên file nguồn", nhan("x"))


if __name__ == "__main__":
    unittest.main()
