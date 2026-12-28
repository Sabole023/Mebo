"""Bảo vệ source. Việc di chuyển dùng đúng code của tao_du_an.py trong skill."""
import csv
import importlib.util
import os
import shutil
from datetime import datetime
from functools import lru_cache
from pathlib import Path


class LoiSource(Exception):
    pass


@lru_cache
def _nap(p: str):
    spec = importlib.util.spec_from_file_location("tao_du_an", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def nap(skill: Path):
    return _nap(str(Path(skill) / "scripts/tao_du_an.py"))


def _khoa(p) -> str:
    return os.path.normcase(os.path.abspath(p))


def liet_ke(duong_dan: list[str]) -> list[Path]:
    ra = {}
    for x in map(Path, duong_dan):
        for p in ([x] if x.is_file() else sorted(x.rglob("*")) if x.is_dir() else []):
            if p.is_file():
                ra.setdefault(_khoa(p), p)
    return list(ra.values())


ANH = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff", ".bmp", ".dng", ".arw", ".cr2", ".cr3", ".nef"}  # máy quét chưa đọc được


def dem(duong_dan: list[str], goc: Path) -> dict:
    files, o = liet_ke(duong_dan), Path(goc).stat().st_dev
    co = [(p.stat().st_size, p.stat().st_dev == o) for p in files]
    can, trong = sum(c for c, cung in co if not cung), shutil.disk_usage(goc).free
    return {"so_file": len(files), "anh": sum(p.suffix.lower() in ANH for p in files), "dung_luong": sum(c for c, _ in co), "trong": trong, "du_cho": can <= trong,
            "cung_o": all(c for _, c in co), "khong_thay": [x for x in duong_dan if not Path(x).exists()]}


def cua_du_an(du_an: Path, khai: list[str]) -> list[Path]:
    """Mọi file source của dự án, dù đã di chuyển hay chưa."""
    return liet_ke([*khai, str(Path(du_an) / "Video raw")])


def dau_van_tay(files: list[Path]) -> dict[str, tuple[int, int]]:
    ra = {}
    for f in files:
        try:
            s = f.stat()
        except FileNotFoundError:
            continue
        ra[str(f)] = (s.st_size, s.st_mtime_ns)
    return ra


def khac(truoc: dict, sau: dict) -> list[str]:
    return sorted(f for f, v in truoc.items() if sau.get(f) != v)


def _bang(du_an: Path) -> list[tuple[str, str, str, str]]:
    f = Path(du_an) / "Project/Docs/bang.csv"
    if not f.exists():
        raise LoiSource("Chưa có bảng phân loại source")
    with open(f, encoding="utf-8-sig", newline="") as h:
        try:
            return [(d["file"], d["loai"], d.get("the") or "", d.get("ten") or "") for d in csv.DictReader(h)]
        except KeyError as e:
            raise LoiSource(f"Bảng phân loại thiếu cột {e}") from None


def _nhat_ky(du_an: Path) -> list[tuple[str, str]]:
    f = Path(du_an) / "Project/Docs/nhat-ky-nhap.csv"
    if not f.exists():
        return []
    with open(f, encoding="utf-8-sig", newline="") as h:
        return [(d["tu"], d["den"]) for d in csv.DictReader(h)]


def _con_lai(du_an: Path) -> list[tuple[str, str, str, str]]:
    xong = {_khoa(tu) for tu, den in _nhat_ky(du_an) if Path(den).exists()}
    return [d for d in _bang(du_an) if _khoa(d[0]) not in xong]


def xem_bang(du_an: Path, khai: list[str]) -> dict:
    dong, con = _bang(du_an), _con_lai(du_an)
    co, trong_bang = {_khoa(p): str(p) for p in liet_ke(khai)}, {_khoa(d[0]) for d in dong}
    return {"dong": [list(d) for d in dong], "ngoai": [d[0] for d in con if _khoa(d[0]) not in co],
            "bo_sot": [p for k, p in co.items() if k not in trong_bang]}


def da_di_chuyen(du_an: Path) -> bool:
    return bool(_nhat_ky(du_an)) and not _con_lai(du_an)


def di_chuyen(du_an: Path, skill: Path, khai: list[str]) -> int:
    T, du_an = nap(skill), Path(du_an).resolve()
    if ngoai := xem_bang(du_an, khai)["ngoai"]:
        raise LoiSource("Bảng phân loại có file không thuộc source đã khai: " + ", ".join(ngoai[:5]))
    return len(T._thuc_hien(T._lap_ke_hoach(_con_lai(du_an), du_an), du_an))


def dua_ve(du_an: Path, skill: Path) -> int:
    T, du_an, viec = nap(skill), Path(du_an).resolve(), []
    for tu, den in ((Path(a), Path(b)) for a, b in _nhat_ky(du_an)):
        if not den.resolve().is_relative_to(du_an):  # folder dự án được chép hay đổi tên bằng tay
            raise LoiSource(f"Sổ di chuyển trỏ tới dự án khác, không đụng vào: {den}")
        if den.exists() and tu.exists():
            raise LoiSource(f"Chỗ cũ đã có file khác, không ghi đè: {tu}")
        if den.exists():
            viec.append((den, tu))
        elif not tu.exists():
            raise LoiSource(f"Không thấy file ở cả chỗ cũ lẫn chỗ mới: {den}")
    for den, tu in viec:
        tu.parent.mkdir(parents=True, exist_ok=True)
        T._chuyen(den, tu)
    T._sua_inventory(du_an, {str(den): str(tu) for den, tu in viec})
    f = du_an / "Project/Docs/nhat-ky-nhap.csv"
    if f.exists():
        f.rename(f.with_name(f"nhat-ky-nhap.da-tra-{datetime.now():%Y%m%d-%H%M%S}.csv"))
    return len(viec)
