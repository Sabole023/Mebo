"""Ghi chú theo mốc giây trên bản xem thử."""
import uuid
from pathlib import Path

from .tep import doc_json, ghi_json
from .trangthai import APP


def _f(du_an: Path) -> Path:
    return Path(du_an) / APP / "ghi-chu.json"


def tat_ca(du_an: Path) -> list[dict]:
    return doc_json(_f(du_an), [])


def them(du_an: Path, video: str, giay: float, loi: str, den: float | None = None) -> dict:
    """`den` có khi người dùng đánh dấu cả đoạn, từ `giay` tới `den`."""
    if not loi.strip():
        raise ValueError("Ghi chú đang trống")
    g = {"id": uuid.uuid4().hex[:8], "video": video, "giay": round(float(giay), 3), "loi": loi.strip(), "da_gui": False}
    if den is not None:
        g["den"] = round(float(den), 3)
        if g["den"] <= g["giay"]:
            raise ValueError("Cuối đoạn phải nằm sau đầu đoạn")
    ghi_json(_f(du_an), [*tat_ca(du_an), g])
    return g


def xoa(du_an: Path, id: str) -> None:
    ghi_json(_f(du_an), [g for g in tat_ca(du_an) if g["id"] != id])


def chua_gui(du_an: Path) -> list[dict]:
    return [g for g in tat_ca(du_an) if not g["da_gui"]]


def danh_dau(du_an: Path, ids: list[str]) -> None:
    ghi_json(_f(du_an), [{**g, "da_gui": g["da_gui"] or g["id"] in ids} for g in tat_ca(du_an)])


def moc(giay: float) -> str:
    """giờ:phút:giây.mili, như timecode trên màn hình."""
    t = round(giay * 1000)
    return f"{t // 3_600_000:02d}:{t // 60_000 % 60:02d}:{t // 1000 % 60:02d}.{t % 1000:03d}"


def _nam_o(g: dict, v1: list[dict]) -> str:
    """Các đoạn trên V1 mà ghi chú chạm tới, để AI khỏi dò lại timeline."""
    a, b = g["giay"], g.get("den")
    dinh = [(i, c) for i, c in enumerate(v1, 1) if (c["dau"] < b - .02 and c["dau"] + c["dai"] > a + .02 if b else c["dau"] <= a < c["dau"] + c["dai"])]
    chu = ", ".join(f"đoạn {i} {c['file']} ({moc(c['dau'])} tới {moc(c['dau'] + c['dai'])})" for i, c in dinh[:6]) + (f" và {len(dinh) - 6} đoạn nữa" if len(dinh) > 6 else "")
    return f" [trên V1: {chu}]" if chu else ""


def thanh_loi_nhan(ds: list[dict], v1=lambda video: []) -> str:
    ds = sorted(ds, key=lambda g: (g["video"], g["giay"]))
    dong = [f"- {g['video']} " + (f"từ {moc(g['giay'])} đến {moc(g['den'])}" if g.get("den") else f"tại {moc(g['giay'])}") + f": {g['loi']}{_nam_o(g, v1(g['video']))}" for g in ds]
    if any(g.get("den") for g in ds):
        dong.append("Ghi chú có đầu và cuối đoạn thì chỉ sửa trong đoạn đó, phần còn lại giữ nguyên hình và thứ tự. Bỏ một đoạn thì khép chỗ trống lại và nối nhạc cho trúng phách.")
    return "\n".join(dong)
