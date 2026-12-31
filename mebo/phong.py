"""Phông chữ cho phần chữ và phụ đề: bộ đi kèm Mebo và phông người dùng để trong thư viện. Phim dùng thẳng file phông, không cần cài vào Windows."""
import hashlib
import re
from pathlib import Path

from .canh import DOCS
from .tep import doc_json, ghi_json

UI = Path(__file__).parent.parent / "ui"
F = f"{DOCS}/app/phong.json"  # cho vedit.py biết mỗi phông nằm ở đâu


def _dam(p: Path) -> bool:
    return bool(re.search(r"bold|black|heavy|dam", p.stem, re.I))


def _chon(ds: list[Path]) -> dict:
    """Mỗi họ phông lấy một file thường và một file đậm; họ chỉ có một nét thì dùng file đó cho cả hai."""
    ds = sorted((p for p in ds if not re.search(r"italic|oblique", p.stem, re.I)) or ds, key=lambda p: p.name) or ds
    ds = ds or []
    thuong = min(ds, key=lambda p: (_dam(p), not re.search(r"regular|thuong", p.stem, re.I), not re.search(r"medium", p.stem, re.I), len(p.stem)))
    dam = min((p for p in ds if _dam(p)), key=lambda p: (not re.search(r"(?<!semi)(?<!extra)bold", p.stem, re.I), len(p.stem)), default=None)
    return {"thuong": thuong, "dam": dam or thuong}


def tat_ca(thu_vien: str = "", thuong_mai: bool = False) -> list[dict]:
    """[{ten, kem: đi kèm app hay của người dùng, thuong, dam}]. Trùng tên thì bộ đi kèm được dùng."""
    ho: dict[str, list[Path]] = {"Be Vietnam Pro": sorted((UI / "font").glob("*.ttf"))}
    for p in sorted((UI / "phong").glob("*.ttf")):
        ho.setdefault(re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", p.stem.split("-")[0]).replace("VT 323", "VT323"), []).append(p)
    ra = {t: {"ten": t, "kem": True, **_chon(ds)} for t, ds in ho.items() if ds}
    goc, rieng = Path(thu_vien) / "Fonts" if thu_vien else None, {}
    if goc and goc.is_dir():
        for p in sorted(goc.rglob("*")):
            if p.suffix.lower() in (".ttf", ".otf") and not (thuong_mai and "_ChiCaNhan" in p.parts):
                rieng.setdefault(re.sub(r"[_\s]+", " ", p.stem if p.parent == goc else p.parent.name).strip(), []).append(p)
    ra |= {t: {"ten": t, "kem": False, **_chon(ds)} for t, ds in rieng.items() if t not in ra}
    return sorted(ra.values(), key=lambda x: (not x["kem"], x["ten"].lower()))


def ma(p: Path) -> str:
    return hashlib.md5(str(p).lower().encode()).hexdigest()[:12]


def ghi(du_an: Path, ds: list[dict]) -> None:
    moi, f = {x["ten"]: [str(x["thuong"]), str(x["dam"])] for x in ds}, Path(du_an) / F
    try:
        if doc_json(f, {}) == moi:
            return
    except ValueError:
        pass
    ghi_json(f, moi)
