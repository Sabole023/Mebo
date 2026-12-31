import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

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


def doc(p):
    d = T.mo(p, ve=False)
    return d["chu"], d["luu_y"]


def anh(w=300, h=200, mau="red", dang="PNG") -> bytes:
    b = io.BytesIO()
    Image.new("RGB", (w, h), mau).save(b, dang)
    return b.getvalue()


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
        self.assertEqual(doc(p)[0], "Phim Huế\nCảnh | Lời thoại | Thời lượng\nCảnh: 1 | Lời thoại: Mẹ ơi, con về | Thời lượng: 0:05\nCảnh: 2.5 | Thời lượng: 01:15\nCảnh: 28/12/2026 | Lời thoại: 50%")

    def test_excel_khong_co_hang_ten_cot_van_du_chu(self):
        p = self.xlsx('<c r="A1"><v>1</v></c><c r="B1" t="inlineStr"><is><t>Bà đi chợ</t></is></c>', '<c r="A2"><v>2</v></c><c r="B2" t="inlineStr"><is><t>Mưa</t></is></c>')
        self.assertEqual(doc(p)[0], "1 | Bà đi chợ\n2 | Mưa")

    def test_csv(self):
        for ten, chu, ma in (("a.csv", "Cảnh;Lời\n1;Chào, mẹ\n", "utf-8-sig"), ("b.csv", 'Cảnh,Lời\n1,"Chào, mẹ"\n', "utf-8"), ("c.tsv", "Cảnh\tLời\n1\tChào, mẹ\n", "utf-16")):
            (self.d / ten).write_bytes(chu.encode(ma))
            self.assertEqual(doc(self.d / ten)[0], "Cảnh | Lời\nCảnh: 1 | Lời: Chào, mẹ", ten)

    def test_powerpoint_dung_thu_tu_kem_ghi_chu(self):
        o = lambda chu, dau="": f"<p:sp>{dau}<p:txBody><a:p><a:r><a:t>{chu}</a:t></a:r></a:p></p:txBody></p:sp>"
        trang = lambda than, them="": f"<p:sld {P} {them}><p:cSld><p:spTree>{than}</p:spTree></p:cSld></p:sld>"
        p = self.zip("a.pptx", **{"ppt/presentation.xml": f'<p:presentation {P}><p:sldIdLst><p:sldId id="1" r:id="r2"/><p:sldId id="2" r:id="r1"/><p:sldId id="3" r:id="r3"/></p:sldIdLst></p:presentation>',
                                  "ppt/_rels/presentation.xml.rels": R % "".join(f'<Relationship Id="r{i}" Type="{TT}slide" Target="slides/slide{i}.xml"/>' for i in (1, 2, 3)),
                                  "ppt/slides/slide1.xml": trang(o("Chợ sớm")), "ppt/slides/slide2.xml": trang(o("Cầu")), "ppt/slides/slide3.xml": trang(o("Ẩn"), 'show="0"'),
                                  "ppt/slides/_rels/slide2.xml.rels": R % f'<Relationship Id="r9" Type="{TT}notesSlide" Target="../notesSlides/notesSlide1.xml"/>',
                                  "ppt/notesSlides/notesSlide1.xml": f'<p:notes {P}><p:cSld><p:spTree>{o("Đọc chậm", "<p:nvSpPr><p:nvPr><p:ph type=&quot;body&quot;/></p:nvPr></p:nvSpPr>".replace("&quot;", chr(34)))}{o("7", "<p:nvSpPr><p:nvPr><p:ph type=&quot;sldNum&quot;/></p:nvPr></p:nvSpPr>".replace("&quot;", chr(34)))}</p:spTree></p:cSld></p:notes>'})
        self.assertEqual(doc(p)[0], "# Trang 1\nCầu\nGhi chú: Đọc chậm\n\n# Trang 2\nChợ sớm")

    def test_pdf(self):
        p = self.d / "a b.pdf"
        p.write_bytes(pdf(a := "Canh 1, cau Truong Tien luc suong som, quay cham", b := "Canh 2, ba di cho Dong Ba, quay can ban tay"))
        self.assertEqual(doc(p), (f"{a}\n{b}", ""))
        p.write_bytes(pdf("Canh 1", "", "Canh 3", ""))
        self.assertEqual(len(T.mo(p, ve=False)["hinh"]), 4)  # trang ít chữ thì xem cả trang
        p.write_bytes(b"%PDF-1.4 hong")
        with self.assertRaisesRegex(T.LoiTaiLieu, "Không đọc được"):
            doc(p)

    def test_pdf_scan_thanh_hinh_va_bo_trang_trang(self):
        p, ds = self.d / "bản vẽ d'été.pdf", [Image.new("RGB", c, "white") for c in ((600, 850), (850, 600), (600, 850))]
        ImageDraw.Draw(ds[0]).rectangle((50, 50, 300, 300), fill="red")
        ImageDraw.Draw(ds[1]).rectangle((50, 50, 300, 300), fill="blue")
        ds[0].save(p, save_all=True, append_images=ds[1:])
        d = T.mo(p)
        self.assertEqual((d["trang"], d["chu"], [n for _, n in d["hinh"]], d["luu_y"]), (3, "\x020\x02\n\x021\x02", [1, 1], ""))
        a = Image.open(io.BytesIO(d["hinh"][1][0]))
        self.assertEqual((a.width, a.width > a.height), (1500, True))
        with mock.patch.object(T, "ve_pdf", return_value={}):
            with self.assertRaisesRegex(T.LoiTaiLieu, "không có chữ hay hình"):
                T.mo(p)

    def test_word_giu_hinh_dung_cho(self):
        A = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
        o, h = (lambda c: f"<w:p><w:r><w:t>{c}</w:t></w:r></w:p>"), (lambda i: f'<w:r><w:drawing><a:blip r:embed="r{i}"/></w:drawing></w:r>')
        lap = f'<w:p><mc:AlternateContent><mc:Choice>{h(2)}</mc:Choice><mc:Fallback><w:pict><v:imagedata r:id="r2"/></w:pict></mc:Fallback></mc:AlternateContent></w:p>'
        than = o("Cảnh 1") + f"<w:p>{h(1)}</w:p>" + o("Cảnh 2") + lap + f"<w:p>{h(3)}{h(4)}{h(5)}{h(1)}</w:p>"
        noi = "".join(f'<Relationship Id="r{i}" Type="{TT}image" Target="media/{t}"/>' for i, t in ((1, "a.png"), (2, "b.jpg"), (3, "nho.png"), (4, "hong.emf"), (5, "mat.png")))
        p = self.zip("a.docx", **{"word/document.xml": f"<w:document {A}><w:body>{than}</w:body></w:document>", "word/_rels/document.xml.rels": R % noi,
                                  "word/media/a.png": anh(), "word/media/b.jpg": anh(mau="blue", dang="JPEG"), "word/media/nho.png": anh(20, 20), "word/media/hong.emf": b"x"})
        d = T.mo(p)
        self.assertEqual((d["chu"], len(d["hinh"]), d["luu_y"]), ("Cảnh 1\n\x020\x02\nCảnh 2\n\x021\x02\n\x020\x02", 2, "2 hình không lấy được"))

    def test_excel_hinh_vao_dung_hang(self):
        neo = lambda hang, cot, i: f'<xdr:twoCellAnchor><xdr:from><xdr:col>{cot}</xdr:col><xdr:row>{hang}</xdr:row></xdr:from><xdr:pic><a:blip r:embed="r{i}"/></xdr:pic></xdr:twoCellAnchor>'
        p = self.xlsx('<c r="A1" t="inlineStr"><is><t>Cảnh</t></is></c><c r="B1" t="inlineStr"><is><t>Hình minh họa</t></is></c>', '<c r="A2"><v>1</v></c>', '<c r="A3"><v>2</v></c>')
        with zipfile.ZipFile(p, "a") as z:
            z.writestr("xl/worksheets/_rels/sheet1.xml.rels", R % f'<Relationship Id="r1" Type="{TT}drawing" Target="../drawings/drawing1.xml"/>')
            z.writestr("xl/drawings/drawing1.xml", f'<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">{neo(2, 1, 1)}{neo(1, 1, 2)}{neo(8, 1, 1)}</xdr:wsDr>')
            z.writestr("xl/drawings/_rels/drawing1.xml.rels", R % "".join(f'<Relationship Id="r{i}" Type="{TT}image" Target="../media/{i}.png"/>' for i in (1, 2)))
            z.writestr("xl/media/1.png", anh())
            z.writestr("xl/media/2.png", anh(mau="blue"))
        self.assertEqual(T.mo(p)["chu"], "Cảnh | Hình minh họa\nCảnh: 1 | Hình minh họa: \x021\x02\nCảnh: 2 | Hình minh họa: \x020\x02\nHình minh họa: \x020\x02")

    def test_powerpoint_trang_chi_co_hinh(self):
        p = self.zip("a.pptx", **{"ppt/presentation.xml": f'<p:presentation {P}><p:sldIdLst><p:sldId id="1" r:id="r1"/></p:sldIdLst></p:presentation>', "ppt/_rels/presentation.xml.rels": R % f'<Relationship Id="r1" Type="{TT}slide" Target="slides/slide1.xml"/>',
                                  "ppt/slides/slide1.xml": f'<p:sld {P}><p:cSld><p:spTree><p:pic><p:blipFill><a:blip r:embed="r1"/></p:blipFill></p:pic></p:spTree></p:cSld></p:sld>',
                                  "ppt/slides/_rels/slide1.xml.rels": R % f'<Relationship Id="r1" Type="{TT}image" Target="../media/1.png"/>', "ppt/media/1.png": anh()})
        d = T.mo(p)
        self.assertEqual((d["chu"], d["trang"], len(d["hinh"])), ("# Trang 1\n\x020\x02", 1, 1))

    def test_anh_la_kich_ban(self):
        (self.d / "a.JPG").write_bytes(anh(dang="JPEG"))
        self.assertEqual(len(T.mo(self.d / "a.JPG")["hinh"]), 1)
        (self.d / "b.png").write_bytes(b"x")
        with self.assertRaisesRegex(T.LoiTaiLieu, "ảnh"):
            T.mo(self.d / "b.png")

    def test_pdf_co_mat_khau(self):
        from pypdf import PdfReader, PdfWriter
        w = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf("Canh 1"))))
        w.encrypt("x", algorithm="RC4-128")
        w.write(p := self.d / "a.pdf")
        with self.assertRaisesRegex(T.LoiTaiLieu, "mật khẩu"):
            doc(p)

    def test_pdf_doc_qua_lau_thi_bo(self):
        p = self.d / "a.pdf"
        p.write_bytes(pdf("a"))
        with mock.patch.object(T.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)), self.assertRaisesRegex(T.LoiTaiLieu, "quá lâu"):
            doc(p)

    def test_file_doi_cu_va_file_no(self):
        for ten, chu in (("a.doc", r"\.docx"), ("a.xls", r"\.xlsx"), ("a.ppt", r"\.pptx"), ("a.zip", "Word, PDF")):
            (self.d / ten).write_bytes(b"x")
            with self.assertRaisesRegex(T.LoiTaiLieu, chu):
                doc(self.d / ten)
        with mock.patch.object(T, "NO_NHAT", 1000), self.assertRaisesRegex(T.LoiTaiLieu, "quá lớn"):
            doc(self.zip("no.docx", word__document_xml="a" * 5000))
        (self.d / "khoa.xlsx").write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")
        with self.assertRaisesRegex(T.LoiTaiLieu, "mật khẩu"):
            doc(self.d / "khoa.xlsx")


class NhieuFile(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for ten, chu in (("Lời.txt", "Mẹ ơi"), ("Cảnh.csv", "Cảnh,Nơi\n1,Cầu\n"), ("hỏng.docx", "x")):
            (self.d / ten).write_text(chu, encoding="utf-8")

    def ds(self, *ten):
        return [str(self.d / t) for t in ten]

    def test_dem_ben_trong_va_neu_file_hong(self):
        kq = K.xem_tep(self.ds("Cảnh.csv", "hỏng.docx", "Lời.txt"))
        self.assertEqual([(x["ten"], x.get("chu"), "loi" in x) for x in kq], [("Cảnh.csv", 6, False), ("hỏng.docx", None, True), ("Lời.txt", 2, False)])
        with self.assertRaisesRegex(K.LoiKichBan, "20 file"):
            K.xem_tep(self.ds("Lời.txt") * 21)

    def test_chep_file_vao_du_an_va_mo_dung_thu_tu(self):
        da = self.d / "phim"
        for i, mau in ((1, "red"), (2, "blue")):
            (self.d / f"ảnh {i}.png").write_bytes(anh(mau=mau))
        kb, duong = K.luu(da, {"kieu": "co", "chu": " quay chậm ", "tep": K.xem_tep(self.ds("Lời.txt", "ảnh 1.png", "ảnh 2.png"))})
        self.assertEqual((duong, kb["tep"][0]["duong"]), (K.CHU, "Project/Docs/kich-ban/goc/Lời.txt"))
        (self.d / "Lời.txt").unlink()  # file gốc bị dời: dự án vẫn có bản riêng
        nk = []
        d = K.mo(da, kb, lambda t, y: nk.append((t["ten"], bool(y))))
        self.assertEqual(d["chu"], "=== Lời.txt ===\nMẹ ơi\n\n=== ảnh 1.png ===\n[Hình 1]\n\n=== ảnh 2.png ===\n[Hình 2]\n\n=== Người dùng dặn thêm ===\nquay chậm")
        self.assertEqual((nk[:2], [(t["tu"], t["den"]) for t in d["tam"]]), ([("Lời.txt", False), ("Lời.txt", True)], [(1, 1), (2, 2)]))
        chu = (da / K.CHU).read_text("utf-8")
        self.assertIn("Project/Docs/kich-ban/hinh/tam-2.jpg: hình 2\n", chu)
        self.assertTrue((da / K.HINH / "hinh-2.jpg").is_file())
        with mock.patch.object(T, "mo", side_effect=AssertionError("mở lại")):
            self.assertEqual(K.mo(da, kb)["hinh"], 2)
        kb, _ = K.luu(da, {**kb, "tep": kb["tep"][1:]})  # bỏ một file, giữ file còn lại
        self.assertEqual((sorted(p.name for p in (da / K.TEP).iterdir()), K.mo(da, kb)["hinh"]), (["ảnh 1.png", "ảnh 2.png"], 2))
        self.assertEqual(K.luu(da, {"kieu": "khong", "chu": ""}), ({"kieu": "khong", "chu": ""}, ""))
        self.assertFalse(any((da / K.TEP).iterdir()) or (da / K.HINH).exists() or (da / K.CHU).exists())

    def test_file_mat_va_kich_ban_qua_dai(self):
        with self.assertRaisesRegex(K.LoiKichBan, "Không thấy file a.txt"):
            K.luu(self.d / "phim", {"kieu": "co", "tep": [{"ten": "a.txt", "duong": str(self.d / "a.txt"), "dau": "1"}]})
        kb, _ = K.luu(self.d / "phim", {"kieu": "co", "tep": K.xem_tep(self.ds("Lời.txt", "Cảnh.csv"))})
        with mock.patch.object(K, "DAI_NHAT", 20), self.assertRaisesRegex(K.LoiKichBan, "quá dài"):
            K.mo(self.d / "phim", kb)

    def test_bon_hinh_nho_mot_tam(self):
        t = K._xep_tam(self.d, [(anh(400, 300), 4)] * 5 + [(b"hong", 1)])
        self.assertEqual([(x["tu"], x["den"]) for x in t], [(1, 4), (5, 5), (6, 6)])
        with Image.open(self.d / t[0]["file"]) as a:
            self.assertLessEqual(max(a.size), 1560)

    def test_ai_duoc_dan_xem_hinh(self):
        tam = [{"file": "Project/Docs/kich-ban/hinh/tam-1.jpg", "tu": 1, "den": 3}]
        n = K._loi_nhan({"kieu": "co", "chu": "[Hình 1]"}, [], [], {}, [], set(), 0, tam=tam)
        for x in ("tam-1.jpg (hình 1 đến 3)", "ý đồ", '"y_do"', '"hinh"'):
            self.assertIn(x, n)
        self.assertNotIn('"y_do"', K._loi_nhan({"kieu": "co", "chu": "a"}, [], [], {}, [], set(), 0))
        kq = K.kiem(json.dumps({"nhan_xet": {"tom": "a", "hinh": "Máy cầm tay, nắng xiên"}, "canh": [{"ten": "Cầu", "hinh": [2, 9, 2, "1"], "y_do": "toàn cảnh thấp"}, {"ten": "Chợ"}]}), [], [], True, 3)
        self.assertEqual([(c["hinh"], c["y_do"]) for c in kq["canh"]], [([2], "toàn cảnh thấp"), ([], "")])
        self.assertEqual(kq["nhan_xet"]["hinh"], "Máy cầm tay, nắng xiên")

    def test_bang_khong_co_loi_thoai_thi_khong_can_nghe(self):
        self.assertFalse(K.co_thoai("Cảnh | Nơi\nCảnh: 1 | Nơi: Cầu"))
        self.assertTrue(K.co_thoai("Cảnh | Lời thoại\nCảnh: 1 | Lời thoại: Mẹ ơi"))

    def test_dan_ai_ve_ten_file(self):
        nhan = lambda chu: K._loi_nhan({"kieu": "co", "chu": chu}, [], [], {}, [], set(), 0)
        self.assertIn("tên file", nhan("=== a.txt ===\nx\n\n=== b.txt ===\ny"))
        self.assertNotIn("tên file nguồn", nhan("x"))


if __name__ == "__main__":
    unittest.main()
