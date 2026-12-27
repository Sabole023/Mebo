"""Người dùng tự chọn clip nào vào phim. Lựa chọn nằm riêng ở chon.json; trước mỗi lượt, app ghi nó vào bảng quét cho AI làm theo."""
import csv
import hashlib
import io
import re
import threading
import unicodedata
from pathlib import Path, PureWindowsPath

from . import source
from .canh import DOCS, _doc, _nhom, _so, _ten
from .tep import doc_json, ghi_chu, ghi_json
from .trangthai import APP

LUU, XEM, BANG = f"{APP}/chon.json", f"{APP}/xem", f"{DOCS}/scan/inventory.csv"
TIENG = {".wav", ".mp3", ".m4a", ".aac", ".flac"}
KIEU = {"music": "Music", "sfx": "Soundfx", "amb": "Ambience", "other": "Others"}
_TAG = re.compile(r"^(music|sfx|amb|other)(_|$)", re.I)
_DAU = {True: "Người dùng chọn", False: "Người dùng bỏ"}
_KHOA = threading.Lock()
# So theo từ nguyên vẹn và có dấu, vì "mưa" khác "mùa", "nhạc" khác "nhắc"
_TU = (("sfx", ("sfx", "fx", "soundfx", "sound effect", "sound effects", "effect", "effects", "whoosh", "swoosh", "swish", "impact", "riser", "click", "ding", "boom", "transition", "hiệu ứng", "hieu ung")),
       ("amb", ("amb", "ambience", "ambiance", "ambient", "atmos", "atmosphere", "room tone", "roomtone", "tiếng nền", "tieng nen", "tiếng mưa", "tieng mua", "tiếng gió", "tieng gio", "tiếng sóng", "tieng song",
                "tiếng chợ", "tieng cho", "môi trường", "moi truong", "rain", "wind", "birds", "crowd", "waves", "ocean", "traffic", "forest")),
       ("music", ("music", "nhạc", "nhac", "bgm", "instrumental", "soundtrack", "ost", "lofi", "beat", "beats", "remix")))


class LoiPhanLoai(Exception):
    pass


def doan_kieu(f: str) -> str:
    """Loại âm thanh theo tên file, rồi tới tên folder. Không đoán được thì other."""
    p = PureWindowsPath(f)
    for chu in (p.stem, p.parent.name):
        chu = re.sub(r"(?<=[a-zà-ỹ])(?=[A-ZĐ])", " ", unicodedata.normalize("NFC", chu))
        chu = f" {re.sub(r'[\W_]+', ' ', chu.lower()).strip()} "
        if k := next((k for k, tu in _TU if any(f" {t} " in chu for t in tu)), None):
            return k
    return "other"


def _goc(du_an: Path) -> dict[str, str]:
    """{chỗ mới: chỗ cũ}. Nhận ra clip theo chỗ cũ, nên di chuyển source xong lựa chọn vẫn đúng."""
    return {source._khoa(den): tu for tu, den in source._nhat_ky(du_an)}


def _ma(f: str, goc: dict) -> tuple[str, PureWindowsPath]:
    cu = goc.get(source._khoa(f), f)
    return hashlib.md5(source._khoa(cu).encode()).hexdigest()[:12], PureWindowsPath(cu)


def _luu(du_an: Path) -> dict:
    try:
        d = doc_json(Path(du_an) / LUU, {})
    except ValueError:
        return {}
    return {k: v for k, v in d.items() if isinstance(v, dict)} if isinstance(d, dict) else {}


def _cua_ai(d: dict, e: dict) -> tuple[str, str]:
    """(verdict, reason) AI tự xếp, dù dòng đó đang mang quyết định của người dùng."""
    v, r = d.get("verdict") or "", d.get("reason") or ""
    if r.startswith(tuple(_DAU.values())):
        return tuple(e["ai"]) if e.get("ai") else ("", "")
    return v, r


def file_goc(du_an: Path) -> dict[str, dict]:
    """{id: dòng trong bảng quét}, có đường dẫn trên máy nên chỉ dùng trong app."""
    goc = _goc(du_an)
    return {_ma(d["file"], goc)[0]: d for d in _doc(Path(du_an) / BANG) if d.get("file")}


def kho(du_an: Path) -> list[dict]:
    du_an, luu, goc, ra = Path(du_an), _luu(du_an), _goc(du_an), []
    sheets = {p.name for p in (du_an / DOCS / "scan/sheets").glob("*.jpg")}
    lon = {p.stem for p in (du_an / XEM).glob("*.jpg")}
    for d in _doc(du_an / BANG):
        if not d.get("file"):
            continue
        ma, cu = _ma(d["file"], goc)
        e, tieng = luu.get(ma, {}), cu.suffix.lower() in TIENG
        v, r = _cua_ai(d, e)
        nhom, tag, w, h = _nhom(v), d.get("tag") or "", _so(d.get("w")), _so(d.get("h"))
        ai = None if nhom == "chua" else nhom == "chon"
        kieu = _TAG.match(tag) if tieng else None
        ra.append({
            "id": ma, "file": cu.name, "noi": cu.parent.name, "ten": _ten(_TAG.sub("", tag) if kieu else tag) or cu.stem,
            "loai": "tieng" if tieng else "video", "giay": _so(d.get("sec")), "ngay": d.get("made") or "", "ti_le": round(w / h, 4) if w > 0 and h > 0 else None,
            "nhom": nhom, "ly_do": r or ("lỗi file" if "BROKEN" in (d.get("flags") or "") else ""), "ai": ai,
            "chon": ai if e.get("chon") is None else e["chon"], "tay": e.get("chon") is not None,
            "kieu": (e.get("kieu") or (kieu[1].lower() if kieu else doan_kieu(str(cu)))) if tieng else None,
            "anh": f"{DOCS}/scan/sheets/{s}" if (s := d.get("sheet") or "") in sheets else None, "lon": f"{XEM}/{ma}.jpg" if ma in lon else None})
    return ra


def chon(du_an: Path, doi: dict) -> None:
    """doi: {id: {"chon": True hoặc False} hoặc {"kieu": loại âm thanh}}. Bấm trả về đúng ý AI thì coi như chưa đụng vào."""
    with _KHOA:
        co, luu = {c["id"]: c for c in kho(du_an)}, _luu(du_an)
        for i, x in doi.items():
            if i not in co or not isinstance(x, dict) or not x or set(x) - {"chon", "kieu"}:
                raise LoiPhanLoai("Không thấy clip này trong bảng quét")
            if not isinstance(x.get("chon", True), bool) or ("kieu" in x and (co[i]["loai"] != "tieng" or x["kieu"] not in KIEU)):
                raise LoiPhanLoai("Lựa chọn không hợp lệ")
        for i, x in doi.items():
            e = luu.setdefault(i, {})
            if "chon" in x:
                e["chon"] = None if x["chon"] is co[i]["ai"] else x["chon"]
            if "kieu" in x:
                e["kieu"] = x["kieu"]
        ghi_json(Path(du_an) / LUU, luu)


def _ten_file(cu: PureWindowsPath) -> str:
    return f"{cu.parent.name}/{cu.name}" if cu.parent.name else cu.name


def ap(du_an: Path) -> str:
    """Ghi lựa chọn vào bảng quét và trả về lời báo cho AI. Không có gì để nói thì trả chuỗi rỗng."""
    f = Path(du_an) / BANG
    with _KHOA:
        luu, goc = _luu(du_an), _goc(du_an)
        if not luu or not f.is_file():
            return ""
        with open(f, encoding="utf-8-sig", newline="") as h:
            doc = csv.DictReader(h)
            cot, dong = list(doc.fieldnames or []), list(doc)
        if "file" not in cot:
            return ""
        cuoi = cot[-1]
        cot += [c for c in ("tag", "verdict", "reason") if c not in cot]
        sua, tin = False, {"Dùng": [], "Bỏ, không được dùng": [], "Thôi, theo như bạn đã xếp": [], "Loại âm thanh": []}
        for d in dong:
            if du := d.pop(None, None):  # AI quên bọc dấu phẩy trong cột cuối
                d[cuoi] = ",".join([d.get(cuoi) or "", *du])
            ma, cu = _ma(d.get("file") or "", goc)
            if not (e := luu.get(ma)):
                continue
            muon, v, r = e.get("chon"), d.get("verdict") or "", d.get("reason") or ""
            dau = next((k for k, x in _DAU.items() if r.startswith(x)), None)
            if muon is None:
                if dau is not None:
                    d["verdict"], d["reason"] = _cua_ai(d, e)
                    sua = True
                e.pop("ai", None)
            elif dau is not muon or (_nhom(v) == "chon") is not muon:
                ai = _cua_ai(d, e)
                e["ai"] = list(ai)
                d["verdict"] = "chon" if muon else "loai"
                d["reason"] = f"{_DAU[muon]}. AI xếp: {ai[0] or 'chưa xếp'}" + (f", {ai[1]}" if ai[1] else "")
                sua = True
            if e.get("gui") is not muon:
                tin["Dùng" if muon else "Thôi, theo như bạn đã xếp" if muon is None else "Bỏ, không được dùng"].append(_ten_file(cu))
                e["gui"] = muon
            if k := e.get("kieu"):
                tag = d.get("tag") or ""
                if not (m := _TAG.match(tag)) or m[1].lower() != k:
                    d["tag"] = f"{k.upper()}_{_TAG.sub('', tag)}"
                    sua = True
                if e.get("gui_kieu") != k:
                    tin["Loại âm thanh"].append(f"{_ten_file(cu)} là {KIEU[k]}")
                    e["gui_kieu"] = k
        if sua:
            o = io.StringIO(newline="")
            w = csv.DictWriter(o, cot)
            w.writeheader()
            w.writerows(dong)
            ghi_chu(f, "\ufeff" + o.getvalue())
        moi = {k: e for k, e in luu.items() if e.get("chon") is not None or e.get("kieu") or e.get("gui") is not None}
        if sua or moi != _luu(du_an):
            ghi_json(Path(du_an) / LUU, moi)
    ke = [f"- {k}: {', '.join(x[:40])}" + (f" và {len(x) - 40} file khác" if len(x) > 40 else "") for k, x in tin.items() if x]
    if not ke and not any(e.get("chon") is not None for e in moi.values()):
        return ""
    return ("Người dùng đã tự chọn source trong app. App đã ghi vào inventory.csv: dòng nào có reason bắt đầu bằng \"Người dùng\" là quyết định của họ, không đổi lại; clip họ bỏ thì không dùng."
            + ("\nVừa đổi:\n" + "\n".join(ke) if ke else ""))


def dung_nham(du_an: Path, plan: str) -> list[str]:
    """Clip người dùng đã bỏ mà kế hoạch vẫn dùng. File đã chuyển đổi chỉ còn tên, nên trùng tên với clip được dùng thì không kết luận."""
    luu, goc, docs = _luu(du_an), _goc(du_an), Path(du_an) / DOCS
    ds = [(source._khoa(d["file"]), *_ma(d["file"], goc)) for d in _doc(Path(du_an) / BANG) if d.get("file")]
    bo, ra = {ma for _, ma, _ in ds if luu.get(ma, {}).get("chon") is False}, {}
    if not bo:
        return []
    dau = sorted({cu.stem.lower() for _, _, cu in ds}, key=len, reverse=True)
    for d in _doc(docs / plan):
        if not d.get("file"):
            continue
        khoa, ten = source._khoa(docs / d["file"]), PureWindowsPath(d["file"]).stem.lower()
        co = [(ma, cu) for k, ma, cu in ds if k == khoa]
        if not co and (s := next((s for s in dau if ten == s or ten.startswith(s + "_")), None)):
            co = [(ma, cu) for _, ma, cu in ds if cu.stem.lower() == s]
        if co and all(ma in bo for ma, _ in co):
            ra[_ten_file(co[0][1])] = None
    return list(ra)


def doi_duoc(t: dict, dich: str, co_ban: bool) -> bool:
    """Đổi được cho tới trước khi dựng. Lượt đang chạy sẽ dựng luôn thì thôi, vì lựa chọn không kịp tới AI."""
    if co_ban or t["giai_doan"] > "G3":
        return False
    o_nhac = t["nhac"] in ("goi_y", "nghe")
    if t["giai_doan"] == "G3":
        return o_nhac
    dang = t["trang_thai"] == "dang_chay" and t.get("truoc") is None
    return o_nhac or not (dang and dich >= "G3")
