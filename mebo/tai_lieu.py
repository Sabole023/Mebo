"""Lấy chữ và hình từ tài liệu: Word, PDF, Excel, CSV, PowerPoint, TXT, ảnh. Đọc ngay trên máy, không sửa file gốc.
Chỗ có hình để lại dấu \\x02số\\x02 trong chữ, số là thứ tự trong danh sách `hinh`, để AI biết hình nào thuộc đoạn nào.
PDF do tiến trình con đọc (python -m mebo.tai_lieu <file>), để file hỏng hay quá nặng không kéo theo app."""
import csv
import io
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree

NANG_NHAT, NO_NHAT = 30_000_000, 100_000_000  # byte của file, byte sau khi giải nén
PDF_LAU = 60  # giây
NHIEU_HINH, NHO_NHAT = 60, 80  # hình mỗi file, cạnh nhỏ nhất tính bằng điểm ảnh
ANH = (".jpg", ".jpeg", ".png", ".webp")
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_BLIP, _VML = _A + "blip", "{urn:schemas-microsoft-com:vml}imagedata"
_LAP = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"  # bản vẽ lại cho Word đời cũ, trùng nội dung
_X = "{http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing}"
_AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class LoiTaiLieu(Exception):
    pass


# --- Word, Excel, PowerPoint đều là zip chứa XML ---
class _Goi:
    def __init__(self, p: Path, hang: str):
        with open(p, "rb") as f:
            if f.read(4) == b"\xd0\xcf\x11\xe0":
                raise LoiTaiLieu(f"File này có mật khẩu hoặc là dạng cũ. Mở bằng {hang}, bỏ mật khẩu rồi lưu lại dạng {p.suffix.lower()}")
        self.z, self.hinh, self.trang, self.sot, self._da = zipfile.ZipFile(p), [], 0, 0, {}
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

    def anh(self, phan: tuple[str, str] | None) -> str:
        """Dấu chỗ của một hình; bỏ hình quá nhỏ như dấu đầu dòng, và đếm hình không mở được."""
        loai, ten = phan or ("", "")
        if loai != "image":
            return ""
        if ten not in self._da:
            self._da[ten] = ""
            try:
                b = self.z.read(ten) if self.z.getinfo(ten).file_size <= NANG_NHAT else b""
                w, h = _co_anh(b)
            except Exception:  # hình lạ, hỏng hay thiếu không được làm hỏng cả kịch bản
                self.sot += 1
                return ""
            if min(w, h) >= NHO_NHAT:
                if len(self.hinh) >= NHIEU_HINH:
                    self.sot += 1
                else:
                    self._da[ten] = f"\x02{len(self.hinh)}\x02"
                    self.hinh.append(b)
        return self._da[ten]


def _co_anh(b: bytes) -> tuple[int, int]:
    from PIL import Image
    with Image.open(io.BytesIO(b)) as a:
        return a.size


def _di(e):
    """Mọi phần tử theo thứ tự, trừ bản lặp dành cho Word đời cũ."""
    yield e
    for x in e:
        if x.tag != _LAP:
            yield from _di(x)


def _word(g: _Goi) -> str:
    noi = g.noi("word/document.xml")

    def doan(e) -> str:
        ra = []
        for x in _di(e):
            if x.tag in (_BLIP, _VML):
                ra.append(g.anh(noi.get(x.get(_R + ("embed" if x.tag == _BLIP else "id")))))
            elif x.tag == _W + "t":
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
        hang, hinh, so = [], {}, 0
        for d in [f for loai, f in g.noi(p).values() if loai == "drawing"]:
            tro = g.noi(d)
            for neo in g.xml(d):
                m = "".join(g.anh(tro.get(b.get(_R + "embed"))) for b in neo.iter(_BLIP)) if (tu := neo.find(_X + "from")) is not None else ""
                if m:
                    hinh.setdefault(int(tu.findtext(_X + "row") or 0) + 1, []).append((int(tu.findtext(_X + "col") or 0), m))

        def gan(h, tu, den):  # hình nằm ở hàng nào thì vào ô của hàng đó
            for k in sorted(k for k in hinh if tu < k <= den):
                for cot, m in hinh.pop(k):
                    h += [""] * (cot + 1 - len(h))
                    h[cot] = f"{h[cot]} {m}".strip()
        for r in g.xml(p).iter(_S + "row"):
            h, truoc, so = [], so, int(r.get("r") or so + 1)
            if so > truoc + 1 and hang:
                gan(hang[-1], truoc, so - 1)
            for c in r.iterfind(_S + "c"):
                cot = 0
                for k in re.match(r"[A-Z]*", c.get("r", ""))[0]:
                    cot = cot * 26 + ord(k) - 64
                chu = o(c)
                if chu and cot <= 16384:
                    h += [""] * ((cot or len(h) + 1) - len(h) - 1) + [chu]
            gan(h, 0, so)
            hang.append(h)
        if hinh:
            hang.append([])
            gan(hang[-1], 0, max(hinh))
        if chu := _bang(hang):
            ra.append((sh.get("name", ""), chu))
    return ra[0][1] if len(ra) == 1 else "\n\n".join(f"# {t}\n{c}" for t, c in ra)


def _powerpoint(g: _Goi) -> str:
    noi, ra = g.noi("ppt/presentation.xml"), []

    def doan(e, tro={}) -> list[str]:
        return [c for p in _di(e) if (c := g.anh(tro.get(p.get(_R + "embed"))) if p.tag == _BLIP else "" if p.tag != _A + "p" else
                                      "".join("\n" if x.tag == _A + "br" else x.text or "" for x in p.iter() if x.tag in (_A + "t", _A + "br")).strip())]
    for s in g.xml("ppt/presentation.xml").iter(_P + "sldId"):
        p = noi.get(s.get(_R + "id"), ("", ""))[1]
        if not p or (e := g.xml(p)).get("show") == "0":
            continue
        tro, g.trang = g.noi(p), g.trang + 1
        d = doan(e, tro)
        for loai, f in tro.values():
            if loai == "notesSlide":
                ghi = [c for o in g.xml(f).iter(_P + "sp") if (ph := o.find(f".//{_P}ph")) is not None and ph.get("type") == "body" for c in doan(o)]
                d += ["Ghi chú: " + " ".join(ghi)] if ghi else []
        if d:
            ra.append(f"# Trang {g.trang}\n" + "\n".join(d))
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
def _pdf(p: Path) -> tuple[list[str], list[int]]:
    """(chữ từng trang, những trang cần xem hình)."""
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
    return trang, [i for i, t in enumerate(trang) if len(t) < 40 or i in d["hinh"]]


# Windows tự vẽ được trang PDF, nên không phải kèm thêm thư viện. Tham số đi qua biến môi trường để tên file có dấu vẫn đúng.
_VE_PDF = r"""$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$ms=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1}
$op=$ms | Where-Object {$_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'} | Select-Object -First 1
$ac=$ms | Where-Object {$_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'} | Select-Object -First 1
function Wait-Op($x,$t){$k=$op.MakeGenericMethod($t).Invoke($null,@($x)); $k.Wait(); $k.Result}
$f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:MEBO_PDF)) ([Windows.Storage.StorageFile])
$d=Wait-Op ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument])
foreach($i in $env:MEBO_TRANG.Split(',')){$p=$d.GetPage([uint32]$i); $o=New-Object Windows.Data.Pdf.PdfPageRenderOptions; if($p.Size.Width -ge $p.Size.Height){$o.DestinationWidth=1500}else{$o.DestinationHeight=1500}; $s=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream; $ac.Invoke($null,@($p.RenderToStreamAsync($s,$o))).Wait(); $n=[System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($s.GetInputStreamAt(0)); $w=[IO.File]::Create((Join-Path $env:MEBO_RA "$i.png")); $n.CopyTo($w); $w.Close(); $p.Dispose()}
"""


def ve_pdf(p: Path, trang: list[int]) -> dict[int, bytes]:
    """{trang: ảnh PNG}. Trang nào Windows không vẽ được thì thiếu trong kết quả."""
    if not trang:
        return {}
    with tempfile.TemporaryDirectory() as d:
        try:
            subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", "-"], input=_VE_PDF.encode(), capture_output=True, timeout=PDF_LAU, creationflags=_AN,
                           env={**os.environ, "MEBO_PDF": str(Path(p).resolve()), "MEBO_RA": d, "MEBO_TRANG": ",".join(map(str, trang))})
        except (OSError, subprocess.TimeoutExpired):
            pass
        return {i: f.read_bytes() for i in trang if (f := Path(d) / f"{i}.png").is_file() and f.stat().st_size}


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
    def co_hinh(t) -> bool:  # ảnh chèn, hoặc bản vẽ bằng nét
        try:
            for x in ((t.get("/Resources") or {}).get("/XObject") or {}).values():
                x = x.get_object()
                if x.get("/Subtype") == "/Form" or min(int(x.get("/Width", 0)), int(x.get("/Height", 0))) >= NHO_NHAT:
                    return True
            than = t.get_contents()
            return bool(than) and len(re.findall(rb"\s[lcvy]\s", than.get_data())) > 60
        except Exception:
            return True
    return {"trang": [t.extract_text() or "" for t in r.pages], "hinh": [i for i, t in enumerate(r.pages) if co_hinh(t)]}


# --- Cổng chung ---
_GOI = {".docx": ("Word", _word), ".xlsx": ("Excel", _excel), ".xlsm": ("Excel", _excel), ".pptx": ("PowerPoint", _powerpoint)}
_CU = {".doc": ("Word", ".docx"), ".xls": ("Excel", ".xlsx"), ".ppt": ("PowerPoint", ".pptx")}
DUOI = (*_GOI, ".pdf", ".csv", ".tsv", ".txt", ".md", *ANH)


def mo(p: Path, ve: bool = True) -> dict:
    """{"chu", "hinh": [(ảnh, mấy hình một tấm)], "so_hinh", "trang", "luu_y"}. ve=False: chỉ đếm, không vẽ trang PDF.
    Không đọc được thì LoiTaiLieu, câu báo dành cho người dùng."""
    p = Path(p)
    duoi, luu_y, hinh, trang = p.suffix.lower(), "", [], 0
    if duoi in _CU:
        raise LoiTaiLieu("File đời cũ. Mở bằng {} rồi lưu lại dạng {}".format(*_CU[duoi]))
    if duoi not in DUOI:
        raise LoiTaiLieu("Mebo đọc được Word, PDF, Excel, CSV, PowerPoint, TXT và ảnh")
    try:
        if p.stat().st_size > NANG_NHAT:
            raise LoiTaiLieu("File này quá lớn")
        if duoi in _GOI:
            hang, ham = _GOI[duoi]
            try:
                g = _Goi(p, hang)
                with g.z:
                    chu, trang = ham(g), g.trang
                    if any(re.search(r"/(charts|diagrams)/", x) for x in g.z.namelist()):
                        luu_y = f"Có biểu đồ hoặc sơ đồ vẽ trong {hang}, AI chưa xem được. Chụp màn hình rồi thêm ảnh đó vào"
                hinh = [(b, 4 if len(g.hinh) > 2 else 2) for b in g.hinh]
                if g.sot:
                    luu_y = ". ".join(filter(None, (f"{g.sot} hình không lấy được", luu_y)))
            except (zipfile.BadZipFile, KeyError, ValueError, IndexError, TypeError, NotImplementedError, RuntimeError, ElementTree.ParseError):
                raise LoiTaiLieu(f"Không đọc được file {hang} này. Mở bằng {hang} rồi lưu lại dạng {duoi}") from None
        elif duoi == ".pdf":
            chu_, xem = _pdf(p)
            trang, bo = len(chu_), xem[NHIEU_HINH:]
            anh = ve_pdf(p, xem[:NHIEU_HINH]) if ve else {}
            for i in xem[:NHIEU_HINH]:
                b, day = anh.get(i), len(chu_[i]) >= 40
                if ve and (not b or _trang_tron(b)):  # trang không vẽ được, hoặc trắng
                    if not b and not day:
                        bo.append(i)
                    continue
                chu_[i] = f"{chu_[i]}\n\x02{len(hinh)}\x02".strip()
                hinh.append((b, 2 if day else 1))
            chu, luu_y = "\n".join(filter(None, chu_)), f"{len(bo)} trang có hình chưa xem được" if bo else ""
        elif duoi in ANH:
            b = p.read_bytes()
            try:
                _co_anh(b)
            except Exception:
                raise LoiTaiLieu("Không mở được ảnh này") from None
            chu, hinh = "\x020\x02", [(b, 1)]
        else:
            chu = _csv(p) if duoi in (".csv", ".tsv") else _chu(p)
    except OSError as e:
        raise LoiTaiLieu(f"Không mở được file: {e.strerror or e}") from None
    chu = re.sub(r"\n{3,}", "\n\n", chu.replace("\r\n", "\n").replace("\r", "\n").replace("\0", "")).strip()
    if not chu:
        raise LoiTaiLieu("File này không có chữ hay hình nào")
    return {"chu": chu, "hinh": hinh, "trang": trang, "luu_y": luu_y}


def _trang_tron(b: bytes) -> bool:
    from PIL import Image
    with Image.open(io.BytesIO(b)) as a:
        lo, hi = a.convert("L").getextrema()
    return hi - lo < 12


if __name__ == "__main__":
    print(json.dumps(_doc_pdf(sys.argv[1])))
