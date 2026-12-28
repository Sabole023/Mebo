"""Lấy chữ từ tài liệu: Word, PDF, Excel, CSV, PowerPoint, TXT. Đọc ngay trên máy, không sửa file gốc.
PDF do tiến trình con đọc (python -m mebo.tai_lieu <file>), để file hỏng hay quá nặng không kéo theo app."""
import csv
import json
import posixpath
import re
import subprocess
import sys
import unicodedata
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree

NANG_NHAT, NO_NHAT = 30_000_000, 100_000_000  # byte của file, byte sau khi giải nén
PDF_LAU = 60  # giây
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class LoiTaiLieu(Exception):
    pass


# --- Word, Excel, PowerPoint đều là zip chứa XML ---
class _Goi:
    def __init__(self, p: Path, hang: str):
        with open(p, "rb") as f:
            if f.read(4) == b"\xd0\xcf\x11\xe0":
                raise LoiTaiLieu(f"File này có mật khẩu hoặc là dạng cũ. Mở bằng {hang}, bỏ mật khẩu rồi lưu lại dạng {p.suffix.lower()}")
        self.z = zipfile.ZipFile(p)
        if sum(i.file_size for i in self.z.infolist() if i.filename.endswith((".xml", ".rels"))) > NO_NHAT:
            self.z.close()
            raise LoiTaiLieu("File này quá lớn")

    def xml(self, ten: str):
        return ElementTree.fromstring(self.z.read(ten))

    def noi(self, ten: str) -> dict[str, tuple[str, str]]:
        """{id: (loại, đường dẫn)} của các phần mà `ten` trỏ tới."""
        d, f = posixpath.split(ten)
        try:
            goc = self.xml(f"{d}/_rels/{f}.rels")
        except KeyError:
            return {}
        return {r.get("Id"): (r.get("Type", "").rpartition("/")[2], posixpath.normpath(posixpath.join(d, t)) if not (t := r.get("Target", "")).startswith("/") else t[1:])
                for r in goc if r.get("TargetMode") != "External"}


def _word(g: _Goi) -> str:
    def doan(e) -> str:
        ra = []
        for x in e.iter():
            if x.tag == _W + "t":
                ra.append(x.text or "")
            elif x.tag == _W + "tab":
                ra.append("\t")
            elif x.tag in (_W + "br", _W + "cr"):
                ra.append("\n")
        return "".join(ra)

    def khoi(e):
        for x in e:
            if x.tag == _W + "p":
                yield doan(x)
            elif x.tag == _W + "tbl":  # mỗi hàng của bảng thành một dòng
                for hang in x.iter(_W + "tr"):
                    yield " | ".join(" ".join(filter(None, (doan(q).strip() for q in o.iter(_W + "p")))) for o in hang.iter(_W + "tc"))
            elif x.tag in (_W + "sdt", _W + "sdtContent"):
                yield from khoi(x)
    than = g.xml("word/document.xml").find(_W + "body")
    return "\n".join(khoi(than)) if than is not None else ""


def _la_so(x: str) -> bool:
    return bool(re.fullmatch(r"[\d.,:/%\s-]+", x))


def _bang(hang: list[list[str]]) -> str:
    """Mỗi hàng một dòng kèm tên cột. Hàng tên cột: hàng đầu có từ hai ô chữ, không ô nào là số. Không có thì giữ nguyên các ô."""
    hang = [[re.sub(r"\s+", " ", o).strip() for o in h] for h in hang]
    hang = [h for h in hang if any(h)]
    dau = next((i for i, h in enumerate(hang[:20]) if sum(map(bool, h)) >= 2), None)
    if dau is not None and any(_la_so(o) or len(o) > 60 for o in hang[dau] if o):
        dau = None
    ra = []
    for i, h in enumerate(hang):
        ten = hang[dau] if dau is not None and i > dau else []
        ra.append(" | ".join(f"{ten[k]}: {o}" if k < len(ten) and ten[k] else o for k, o in enumerate(h) if o))
    return "\n".join(ra)


def _kieu_so(ma: str) -> str:
    """Kiểu hiện của một định dạng số trong Excel: phan_tram, ngay, ngay_gio, gio, phut_giay, gio_phut hoặc rỗng."""
    m = re.sub(r'"[^"]*"|\\.|_.|\*.|\[(?![hms]+\])[^\]]*\]', "", ma.lower().split(";")[0])
    if "general" in m:
        return ""
    if "y" in m or "d" in m or "mmm" in m:
        return "ngay_gio" if "h" in m else "ngay"
    if "s" in m:
        return "gio" if "h" in m else "phut_giay"
    return "gio_phut" if "h" in m else "phan_tram" if "%" in m else ""


def _so_excel(v: str, kieu: str, goc: datetime) -> str:
    try:
        x = float(v)
        if kieu in ("ngay", "ngay_gio"):
            t = goc + timedelta(seconds=round(x * 86400))
            return t.strftime("%d/%m/%Y %H:%M" if kieu == "ngay_gio" else "%d/%m/%Y")
    except (ValueError, OverflowError):
        return v
    if kieu == "phan_tram":
        return f"{x * 100:.10g}%"
    if kieu:
        s = round(x * 86400)
        return f"{s // 60:02}:{s % 60:02}" if kieu == "phut_giay" else f"{s // 3600}:{s // 60 % 60:02}" + (f":{s % 60:02}" if kieu == "gio" else "")
    return f"{x:.15g}"


_CO_SAN = {9: "phan_tram", 10: "phan_tram", **{i: "ngay" for i in range(14, 18)}, 18: "gio_phut", 19: "gio", 20: "gio_phut", 21: "gio", 22: "ngay_gio", 45: "phut_giay", 46: "gio", 47: "phut_giay"}


def _excel(g: _Goi) -> str:
    wb, noi = g.xml("xl/workbook.xml"), g.noi("xl/workbook.xml")
    ten = {loai: p for loai, p in noi.values()}
    chu_o = lambda e: "".join(t.text or "" for c in e if c.tag != _S + "rPh" for t in c.iter(_S + "t"))  # rPh là phiên âm
    chung = [chu_o(x) for x in g.xml(ten["sharedStrings"])] if "sharedStrings" in ten else []
    kieu = []
    if "styles" in ten:
        st = g.xml(ten["styles"])
        ma = {int(n.get("numFmtId")): _kieu_so(n.get("formatCode", "")) for n in st.iter(_S + "numFmt")}
        kieu = [ma.get(k := int(x.get("numFmtId", 0)), _CO_SAN.get(k, "")) for x in st.iterfind(f"{_S}cellXfs/{_S}xf")]
    pr = wb.find(_S + "workbookPr")
    goc = datetime(1904, 1, 1) if pr is not None and pr.get("date1904") in ("1", "true") else datetime(1899, 12, 30)

    def o(c) -> str:
        loai, v = c.get("t"), c.findtext(_S + "v") or ""
        if loai == "s":
            return chung[int(v)] if v else ""
        if loai == "inlineStr":
            return chu_o(e) if (e := c.find(_S + "is")) is not None else ""
        if loai == "e" or not v:
            return ""
        if loai == "b":
            return "Có" if v == "1" else "Không"
        k = int(c.get("s", 0))
        return v if loai in ("str", "d") else _so_excel(v, kieu[k] if k < len(kieu) else "", goc)

    ra = []
    for sh in wb.iter(_S + "sheet"):
        loai, p = noi.get(sh.get(_R + "id"), ("", ""))
        if sh.get("state") in ("hidden", "veryHidden") or loai != "worksheet":
            continue
        hang = []
        for r in g.xml(p).iter(_S + "row"):
            h = []
            for c in r.iterfind(_S + "c"):
                cot = 0
                for k in re.match(r"[A-Z]*", c.get("r", ""))[0]:
                    cot = cot * 26 + ord(k) - 64
                chu = o(c)
                if chu and cot <= 16384:
                    h += [""] * ((cot or len(h) + 1) - len(h) - 1) + [chu]
            hang.append(h)
        if chu := _bang(hang):
            ra.append((sh.get("name", ""), chu))
    return ra[0][1] if len(ra) == 1 else "\n\n".join(f"# {t}\n{c}" for t, c in ra)


def _powerpoint(g: _Goi) -> str:
    noi, ra = g.noi("ppt/presentation.xml"), []

    def doan(e) -> list[str]:
        return [c for p in e.iter(_A + "p") if (c := "".join("\n" if x.tag == _A + "br" else x.text or "" for x in p.iter() if x.tag in (_A + "t", _A + "br")).strip())]
    for s in g.xml("ppt/presentation.xml").iter(_P + "sldId"):
        p = noi.get(s.get(_R + "id"), ("", ""))[1]
        if not p or (e := g.xml(p)).get("show") == "0":
            continue
        d = doan(e)
        for loai, f in g.noi(p).values():
            if loai == "notesSlide":
                ghi = [c for o in g.xml(f).iter(_P + "sp") if (ph := o.find(f".//{_P}ph")) is not None and ph.get("type") == "body" for c in doan(o)]
                d += ["Ghi chú: " + " ".join(ghi)] if ghi else []
        if d:
            ra.append(f"# Trang {len(ra) + 1}\n" + "\n".join(d))
    return "\n\n".join(ra)


# --- Chữ thuần ---
def _chu(p: Path) -> str:
    b = p.read_bytes()
    for ma in ("utf-16",) if b[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1258", "latin-1"):
        try:
            return b.decode(ma)
        except UnicodeDecodeError:
            continue
    raise LoiTaiLieu("Không đọc được chữ trong file này")


def _csv(p: Path) -> str:
    chu = _chu(p)
    dau = next((d for d in chu.splitlines() if d.strip()), "")
    csv.field_size_limit(1_000_000)
    try:
        return _bang(list(csv.reader(chu.splitlines(keepends=True), delimiter=max("\t;,", key=dau.count))))
    except csv.Error:
        raise LoiTaiLieu("Không đọc được bảng trong file này") from None


# --- PDF ---
def _pdf(p: Path) -> tuple[str, str]:
    try:
        r = subprocess.run([sys.executable, "-m", "mebo.tai_lieu", str(p.resolve())], cwd=Path(__file__).resolve().parent.parent, capture_output=True,
                           timeout=PDF_LAU, stdin=subprocess.DEVNULL, creationflags=_AN)
        d = json.loads(r.stdout)
    except subprocess.TimeoutExpired:
        raise LoiTaiLieu("PDF này đọc quá lâu. Hãy tách bớt trang") from None
    except ValueError:
        raise LoiTaiLieu("Không đọc được PDF này") from None
    if d.get("khoa"):
        raise LoiTaiLieu("PDF này có mật khẩu. Bỏ mật khẩu rồi thử lại")
    trang = [unicodedata.normalize("NFC", t).strip() for t in d["trang"]]
    trong = [str(i) for i, t in enumerate(trang, 1) if not t]
    if len(trong) == len(trang):
        raise LoiTaiLieu("PDF này là ảnh scan, chưa đọc được")
    nhieu = f"{len(trong)} trang" if len(trong) > 8 else "Trang " + ", ".join(trong)
    return "\n".join(filter(None, trang)), f"{nhieu} là ảnh, chưa đọc được" if trong else ""


def _doc_pdf(ten: str) -> dict:
    sys.path.insert(0, str(Path(__file__).resolve().parent / "kem"))
    from pypdf import PdfReader
    r = PdfReader(ten)
    if r.is_encrypted:
        try:
            if not r.decrypt(""):  # nhiều PDF chỉ khóa sửa, mở đọc không cần mật khẩu
                return {"khoa": True}
        except Exception:
            return {"khoa": True}
    return {"trang": [t.extract_text() or "" for t in r.pages]}


# --- Cổng chung ---
_GOI = {".docx": ("Word", _word), ".xlsx": ("Excel", _excel), ".xlsm": ("Excel", _excel), ".pptx": ("PowerPoint", _powerpoint)}
_CU = {".doc": ("Word", ".docx"), ".xls": ("Excel", ".xlsx"), ".ppt": ("PowerPoint", ".pptx")}
DUOI = (*_GOI, ".pdf", ".csv", ".tsv", ".txt", ".md")


def doc(p: Path) -> tuple[str, str]:
    """(chữ, lưu ý). Không đọc được thì LoiTaiLieu, câu báo dành cho người dùng."""
    p = Path(p)
    duoi, luu_y = p.suffix.lower(), ""
    if duoi in _CU:
        raise LoiTaiLieu("File đời cũ. Mở bằng {} rồi lưu lại dạng {}".format(*_CU[duoi]))
    if duoi not in DUOI:
        raise LoiTaiLieu("Mebo đọc được Word, PDF, Excel, CSV, PowerPoint và TXT")
    try:
        if p.stat().st_size > NANG_NHAT:
            raise LoiTaiLieu("File này quá lớn")
        if duoi in _GOI:
            hang, ham = _GOI[duoi]
            try:
                g = _Goi(p, hang)
                with g.z:
                    chu = ham(g)
            except (zipfile.BadZipFile, KeyError, ValueError, IndexError, TypeError, NotImplementedError, RuntimeError, ElementTree.ParseError):
                raise LoiTaiLieu(f"Không đọc được file {hang} này. Mở bằng {hang} rồi lưu lại dạng {duoi}") from None
        elif duoi == ".pdf":
            chu, luu_y = _pdf(p)
        else:
            chu = _csv(p) if duoi in (".csv", ".tsv") else _chu(p)
    except OSError as e:
        raise LoiTaiLieu(f"Không mở được file: {e.strerror or e}") from None
    chu = re.sub(r"\n{3,}", "\n\n", chu.replace("\r\n", "\n").replace("\r", "\n").replace("\0", "")).strip()
    if not chu:
        raise LoiTaiLieu("File này không có chữ nào")
    return chu, luu_y


if __name__ == "__main__":
    print(json.dumps(_doc_pdf(sys.argv[1])))
