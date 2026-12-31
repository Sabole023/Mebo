"""Đếm token của từng lượt chạy và cộng theo giai đoạn."""
import time
from pathlib import Path

from .tep import doc_json, ghi_json
from .trangthai import APP

TEN = {"moi": "input_tokens", "ghi_cache": "cache_creation_input_tokens", "doc_cache": "cache_read_input_tokens", "ra": "output_tokens"}
KHONG = {"goi": 0, **{k: 0 for k in TEN}, "usd": 0, "chua_tron": False}


class Dem:
    """Nhận mọi sự kiện của một lượt. Lượt bị ngắt không có số tổng nên cộng từ từng tin."""

    def __init__(self):
        self._tin, self._cuoi, self.model, self._da_dung = {}, None, None, []

    def nhan(self, d: dict) -> None:
        if d.get("type") == "assistant":
            m = d.get("message") or {}
            if isinstance(m.get("model"), str) and not d.get("parent_tool_use_id") and not m["model"].startswith("<"):
                self._da_dung.append(m["model"])
            if m.get("id") and isinstance(m.get("usage"), dict):
                self._tin[m["id"]] = m["usage"]
        elif d.get("type") == "result":
            self._cuoi = d

    def doi_model(self) -> str | None:
        """Model khác loại đã giao mà hãng tự chuyển sang, để báo cho người dùng."""
        return next((m for m in self._da_dung if self.model and self.model not in m), None)

    def ngu_canh(self) -> int:
        """Hội thoại dài bao nhiêu token ở lần gọi cuối: nối lại phiên sau khi hết cache là nạp lại chừng đó."""
        u = list(self._tin.values())[-1:] or [{}]
        return sum(int(u[0].get(TEN[k]) or 0) for k in ("moi", "ghi_cache", "doc_cache"))

    def tong(self) -> dict:
        c = self._cuoi or {}
        nguon = [c["usage"]] if isinstance(c.get("usage"), dict) else list(self._tin.values())
        return {"goi": len(self._tin), **{k: sum(int(u.get(t) or 0) for u in nguon) for k, t in TEN.items()},
                "usd_phien": c.get("total_cost_usd"), "chua_tron": self._cuoi is None}


def _doc(du_an: Path) -> list[dict]:
    try:
        d = doc_json(Path(du_an) / APP / "token.json", [])
        return [{**KHONG, "usd_phien": None, "phien": None, "giai_doan": "?", **x} for x in d if isinstance(x, dict)]
    except (ValueError, TypeError):
        return []


def ghi(du_an: Path, giai_doan: str, phien: str | None, model: str, t: dict) -> None:
    ghi_json(Path(du_an) / APP / "token.json",
             [*_doc(du_an), {"luc": int(time.time()), "giai_doan": giai_doan, "phien": phien, "model": model, **t}])


def bang(du_an: Path) -> dict:
    """USD của Claude Code cộng dồn theo phiên, nên mỗi lượt chỉ lấy phần tăng thêm."""
    theo, tong, da_co = {}, dict(KHONG), {}
    for x in _doc(du_an):
        usd = 0
        if x["usd_phien"] is not None:
            truoc = da_co.get(x["phien"], 0)
            usd = x["usd_phien"] - (truoc if x["usd_phien"] >= truoc else 0)
            da_co[x["phien"]] = x["usd_phien"]
        for o in (theo.setdefault(x["giai_doan"], dict(KHONG)), tong):
            for k in ("goi", *TEN):
                o[k] += x[k]
            o["usd"] += usd
            o["chua_tron"] = o["chua_tron"] or x["chua_tron"]
    return {"theo_giai_doan": theo, "tong": tong}
