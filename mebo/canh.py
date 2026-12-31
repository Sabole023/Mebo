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


def toc(d: dict) -> float:
    """Tốc độ của một dòng plan, không tính chiều; 1 nếu trống hoặc sai."""
    return abs(t) if .1 <= abs(t := _so(d.get("toc"), 1)) <= 10 else 1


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


def plan_cua(du_an: Path, video: str) -> str | None:
    """File kế hoạch của đúng bản này; không chắc thì None, vì vẽ nhầm cảnh thì người dùng ghi chú sai chỗ."""
    docs, v = Path(du_an) / DOCS, Path(du_an) / video

    def khoa(ten):  # Edit_002_C, plan_002C và plan_Edit_002_C là một
        return re.sub(r"edit|plan|[^a-z0-9]", "", ten.lower())
    try:
        luc, rieng, chung = v.stat().st_mtime, list(docs.glob("plan_*.csv")), docs / "plan.csv"
        if khoa(v.stem) and (dung := [p for p in rieng if khoa(p.stem) == khoa(v.stem)]):
            return max(dung, key=lambda p: p.stat().st_mtime).name
        sua = chung.stat().st_mtime
        if sua > luc + 2 or any(sua < p.stat().st_mtime <= luc and p.read_bytes() != chung.read_bytes() for p in rieng):
            return None
        return chung.name
    except OSError:
        return None


def cac_ban(du_an: Path, video: list[str]) -> dict:
    """{"ban": {video: tên kế hoạch}, "plan": {tên kế hoạch: dải}}, bỏ bản không có thông tin."""
    ban = {v: p for v in video if (p := plan_cua(du_an, v))}
    plan = {p: d for p in sorted(set(ban.values())) if (d := dai(du_an, p))}
    return {"ban": {v: p for v, p in ban.items() if p in plan}, "plan": plan}


def lop(du_an: Path, plan: str = "plan.csv") -> dict:
    """Các lớp của kế hoạch theo giây, tính chỗ đặt như vedit.py build. `tep` là đường dẫn AI viết, chỉ dùng trong máy."""
    ra, co = {}, {PureWindowsPath(c["file"]).stem.lower(): c for c in kho(du_an)}
    for d in _doc(Path(du_an) / DOCS / plan):
        a, b = _so(d.get("in") or 0, -1), _so(d.get("out"), -1)
        if a < 0 or b <= a or not d.get("track") or not d.get("file"):
            continue
        ten = PureWindowsPath(d["file"]).stem
        goc = next((co[k] for k in sorted(co, key=len, reverse=True) if ten.lower() == k or ten.lower().startswith(k + "_")), None)
        dau = None
        for t in d["track"].upper().split("+"):
            if not re.fullmatch(r"[VA]\d+", t):
                continue
            truoc = ra.setdefault(t, [])
            if dau is None:
                dau = _so(d["start"], 0) if d.get("start") else truoc[-1]["dau"] + truoc[-1]["dai"] if truoc else 0
            truoc.append({"dau": round(dau, 3), "dai": round((b - a) / toc(d), 3), "ten": _ten(d.get("note") or "") or _ten(ten) or ten, "anh": goc["anh"] if goc and t[0] == "V" else None, "goc": goc["file"] if goc else None,
                          "file": PureWindowsPath(d["file"]).name, "vao": round(a, 3), "gain": _so(d.get("gain")), "muc": _muc(d.get("muc") or ""), "tep": d["file"]})
    return ra


def dai(du_an: Path, plan: str = "plan.csv") -> dict | None:
    """Các lớp để giao diện vẽ, không kèm đường dẫn trên máy."""
    lop_ = {t: [{k: v for k, v in c.items() if k != "tep"} for c in ds] for t, ds in lop(du_an, plan).items()}
    if not lop_.get("V1"):
        return None
    return {"dai": round(max(c["dau"] + c["dai"] for c in lop_["V1"]), 3), "lop": dict(sorted(lop_.items(), key=lambda x: (x[0][0] != "V", int(x[0][1:]))))}
