"""Cảnh và dải dựng để giao diện vẽ hình. Chỉ đọc file AI đã viết; thiếu hay hỏng thì trả rỗng."""
import csv
import math
import re
import unicodedata
from pathlib import Path, PureWindowsPath

DOCS = "Project/Docs"


def _doc(f: Path) -> list[dict]:
    try:
        with open(f, encoding="utf-8-sig", newline="") as h:
            return [{k: (v or "").strip() for k, v in d.items() if isinstance(k, str) and not isinstance(v, list)} for d in csv.DictReader(h)]
    except (OSError, ValueError, csv.Error):
        return []


def _so(x, mac_dinh=0.0) -> float:
    try:
        return v if math.isfinite(v := float(x)) else mac_dinh
    except (TypeError, ValueError):
        return mac_dinh


def _ten(chu: str) -> str:
    """SC07_BonBanDem_Can -> Bon Ban Dem; CHU T02_TieuDe -> Tieu De."""
    chu = re.sub(r"^((SC|T)\d+[ _]+|CHU +)+", "", chu)
    chu = re.sub(r"_(Toan|Trung|Can|DacTa)$", "", chu).replace("_", " ")
    return re.sub(r"(?<=[a-zà-ỹ])(?=[A-ZĐ])", " ", chu).strip()


def _nhom(chu: str) -> str:
    chu = "".join(c for c in unicodedata.normalize("NFD", chu.lower()) if not unicodedata.combining(c))
    return next((n for dau, n in (("chon", "chon"), ("du", "du_phong"), ("loai", "loai")) if chu.startswith(dau)), "chua")


def kho(du_an: Path) -> list[dict]:
    ra, sheets = [], Path(du_an) / DOCS / "scan/sheets"
    for d in _doc(sheets.parent / "inventory.csv"):
        if not (f := d.get("file")):
            continue
        p, s = PureWindowsPath(f), d.get("sheet") or ""
        co = s and s == PureWindowsPath(s).name and (sheets / s).is_file()
        ra.append({"file": p.name, "ten": _ten(d.get("tag") or "") or p.stem, "nhom": _nhom(d.get("verdict") or ""),
                   "giay": _so(d.get("sec")), "ly_do": d.get("reason") or "", "anh": f"{DOCS}/scan/sheets/{s}" if co else None})
    return ra


def _muc(chu: str) -> list[list[float]]:
    """Cột muc "2:0 2.5:-12" thành [[giây từ đầu đoạn, dB]]; viết sai thì bỏ."""
    try:
        ds = [[float(x) for x in m.split(":")] for m in chu.split()]
    except ValueError:
        return []
    return ds if all(len(m) == 2 and all(map(math.isfinite, m)) for m in ds) else []


def lop(du_an: Path) -> dict:
    """Các lớp của plan.csv theo giây, tính chỗ đặt như vedit.py build. `tep` là đường dẫn AI viết, chỉ dùng trong máy."""
    ra, anh = {}, {PureWindowsPath(c["file"]).stem.lower(): c["anh"] for c in kho(du_an) if c["anh"]}
    for d in _doc(Path(du_an) / DOCS / "plan.csv"):
        a, b = _so(d.get("in") or 0, -1), _so(d.get("out"), -1)
        if a < 0 or b <= a or not d.get("track") or not d.get("file"):
            continue
        ten = PureWindowsPath(d["file"]).stem
        hinh = next((anh[k] for k in sorted(anh, key=len, reverse=True) if ten.lower() == k or ten.lower().startswith(k + "_")), None)
        dau = None
        for t in d["track"].upper().split("+"):
            if not re.fullmatch(r"[VA]\d+", t):
                continue
            truoc = ra.setdefault(t, [])
            if dau is None:
                dau = _so(d["start"], 0) if d.get("start") else truoc[-1]["dau"] + truoc[-1]["dai"] if truoc else 0
            truoc.append({"dau": round(dau, 3), "dai": round(b - a, 3), "ten": _ten(d.get("note") or "") or _ten(ten) or ten, "anh": hinh if t[0] == "V" else None,
                          "file": PureWindowsPath(d["file"]).name, "vao": round(a, 3), "gain": _so(d.get("gain")), "muc": _muc(d.get("muc") or ""), "tep": d["file"]})
    return ra


def dai(du_an: Path) -> dict | None:
    """Các lớp để giao diện vẽ, không kèm đường dẫn trên máy."""
    lop_ = {t: [{k: v for k, v in c.items() if k != "tep"} for c in ds] for t, ds in lop(du_an).items()}
    if not lop_.get("V1"):
        return None
    return {"dai": round(max(c["dau"] + c["dai"] for c in lop_["V1"]), 3), "lop": dict(sorted(lop_.items(), key=lambda x: (x[0][0] != "V", int(x[0][1:]))))}
