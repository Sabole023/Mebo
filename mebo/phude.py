"""Phụ đề: người dùng soát rồi mới được gắn vào phim. tieng_noi.py gan kiểm lại đúng dấu này."""
import hashlib
import math
from pathlib import Path

from . import source
from .canh import DOCS
from .tep import doc_json, ghi_chu, ghi_json
from .trangthai import APP

F, SOAT = f"{DOCS}/phu-de.srt", f"{APP}/phu-de-soat.json"
_T = Path(__file__).parent.parent / "quy-trinh/skills/dung-video/scripts/tieng_noi.py"


class LoiPhuDe(Exception):
    pass


def _dau(b: bytes) -> str:
    return hashlib.md5(b.replace(b"\r\n", b"\n")).hexdigest()


def doc(du_an: Path) -> dict | None:
    try:
        b = (Path(du_an) / F).read_bytes()
        s = doc_json(Path(du_an) / SOAT, {})
    except FileNotFoundError:
        return None
    except ValueError:
        s = {}
    return {"dong": source._nap(str(_T)).doc_srt(b.decode("utf-8-sig", "replace")), "soat": isinstance(s, dict) and s.get("md5") == _dau(b)}


def thanh_srt(dong: list) -> str:
    ds = []
    for x in dong if isinstance(dong, list) else []:
        if not isinstance(x, list) or len(x) != 3 or not isinstance(x[2], str) or not all(isinstance(t, (int, float)) and math.isfinite(t) and t >= 0 for t in x[:2]) or x[1] <= x[0]:
            raise LoiPhuDe("Dòng phụ đề không hợp lệ")
        if loi := "\n".join(d.strip() for d in x[2].splitlines() if d.strip()).replace("-->", "→"):
            ds.append((x[0], x[1], loi))
    return source._nap(str(_T)).viet_srt(sorted(ds))


def luu(du_an: Path, dong: list) -> None:
    chu = thanh_srt(dong)
    ghi_chu(Path(du_an) / F, chu)
    ghi_json(Path(du_an) / SOAT, {"md5": _dau(chu.encode("utf-8"))})


def doc_file(f: str) -> list:
    try:
        b = Path(f).read_bytes()
        chu = b.decode("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return []
    return source._nap(str(_T)).doc_srt(chu)


def nhan(du_an: Path, f: str) -> None:
    """File .srt người dùng đưa ở tab Kịch bản."""
    if ds := doc_file(f):
        ghi_chu(Path(du_an) / F, source._nap(str(_T)).viet_srt(ds))
