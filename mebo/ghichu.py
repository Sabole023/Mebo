"""Ghi chú theo mốc giây trên bản xem thử."""
import uuid
from pathlib import Path

from .tep import doc_json, ghi_json
from .trangthai import APP


def _f(du_an: Path) -> Path:
    return Path(du_an) / APP / "ghi-chu.json"


def tat_ca(du_an: Path) -> list[dict]:
    return doc_json(_f(du_an), [])


def them(du_an: Path, video: str, giay: float, loi: str) -> dict:
    if not loi.strip():
        raise ValueError("Ghi chú đang trống")
    g = {"id": uuid.uuid4().hex[:8], "video": video, "giay": round(float(giay), 2), "loi": loi.strip(), "da_gui": False}
    ghi_json(_f(du_an), [*tat_ca(du_an), g])
    return g


def xoa(du_an: Path, id: str) -> None:
    ghi_json(_f(du_an), [g for g in tat_ca(du_an) if g["id"] != id])


def chua_gui(du_an: Path) -> list[dict]:
    return [g for g in tat_ca(du_an) if not g["da_gui"]]


def danh_dau(du_an: Path, ids: list[str]) -> None:
    ghi_json(_f(du_an), [{**g, "da_gui": g["da_gui"] or g["id"] in ids} for g in tat_ca(du_an)])


def moc(giay: float) -> str:
    t = round(giay * 10)
    p, d = divmod(t, 600)
    g, p = divmod(p, 60)
    return (f"{g}:{p:02d}" if g else f"{p}") + f":{d // 10:02d}.{d % 10}"


def thanh_loi_nhan(ds: list[dict]) -> str:
    ds = sorted(ds, key=lambda g: (g["video"], g["giay"]))
    return "\n".join(f"- {g['video']} tại {moc(g['giay'])}: {g['loi']}" for g in ds)
