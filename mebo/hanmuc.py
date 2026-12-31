"""Mỗi bước từng tốn bao nhiêu hạn mức hay tiền trên máy này, để báo trước lần sau. File riêng của máy, không gửi đi đâu."""
import statistics
import threading
import time
from datetime import datetime
from pathlib import Path

from .tep import doc_json, ghi_json

KHUNG = ("five_hour", "seven_day")
# Đo thật 31/12/2026: phim giả 11 clip, gói Pro. Phần trăm của khung 5 giờ, rồi tiền theo giá API.
DO_SAN = {"claude|pro|nhe|G1": [11, 1.0, 0.68], "claude|pro|nhe|G2+G3": [11, 2.0, 1.15],
          "claude|pro|chat_luong|G1": [11, 2.7, 1.74], "claude|pro|chat_luong|G2+G3": [11, 5.3, 3.51]}


def khoa(ai: str, goi: str, che_do: str, cac: list[str]) -> str:
    return f"{ai}|{goi}|{che_do}|{'+'.join(x for x in cac if x not in ('soat', 'sua'))}"


def luc_nap(x: dict) -> float | None:
    """Lúc nạp lại, tính bằng giây. Claude ghi số, Google ghi ngày giờ."""
    v = x.get("resetsAt") or x.get("resets_at")
    try:
        return float(v) if isinstance(v, (int, float)) else datetime.fromisoformat(v).timestamp()
    except (TypeError, ValueError):
        return None


def con_hieu_luc(han: dict) -> dict:
    """Bỏ khung đã tới giờ nạp lại: số cũ không còn đúng."""
    return {k: x for k, x in (han or {}).items() if isinstance(x, dict) and ((n := luc_nap(x)) is None or n > time.time())}


def _ton(truoc: dict, sau: dict) -> tuple[str, float] | None:
    for k in KHUNG:
        a, b = (truoc or {}).get(k), (sau or {}).get(k)
        if not a or not b:
            continue
        na, nb = luc_nap(a), luc_nap(b)
        if na and nb and abs(na - nb) > 600:
            return None
        d = (float(b["utilization"]) - float(a["utilization"])) * 100
        return (k, round(d, 2)) if d > 0 else None
    return None


class SoHan:
    def __init__(self, f: Path | None):
        self.f, self._d, self._khoa = f, {}, threading.Lock()
        try:
            for k, v in (doc_json(f, {}) if f else {}).items():
                self._d[k] = [[int(c), g if g in KHUNG else None, None if p is None else float(p), None if u is None else float(u)] for c, g, p, u in v][-8:]
        except (ValueError, TypeError, AttributeError, OSError):
            self._d = {}  # hỏng thì đo lại từ đầu

    def ghi(self, khoa: str, clip: int, truoc: dict, sau: dict, usd: float | None) -> None:
        t = _ton(truoc, sau)
        usd = round(usd, 3) if usd and usd > 0 else None
        if not t and usd is None:
            return
        with self._khoa:
            self._d[khoa] = [*self._d.get(khoa, []), [clip, *(t or (None, None)), usd]][-8:]
            if self.f:
                try:
                    ghi_json(self.f, self._d)
                except OSError:
                    pass

    def doan(self, khoa: str, clip: int) -> dict | None:
        """Chỉ dựa vào những phim có số clip gần giống. Không có thì None: chưa đo thì không đoán."""
        gan = lambda c: clip and c and .5 <= clip / c <= 2
        ds = [x for x in self._d.get(khoa, []) if gan(x[0])]
        san = not ds
        if san:
            if not (m := DO_SAN.get(khoa)) or not gan(m[0]):
                return None
            ds = [[m[0], "five_hour", m[1], m[2]]]
        khung = next((k for k in KHUNG if any(x[1] == k for x in ds)), None)

        def doc(so):
            if not so:
                return None, None
            if len(so) < 3:
                g = statistics.median(so)
                return min(min(so), g * .7), max(max(so), g * 1.5)
            return min(so), max(so)
        a, b = doc([x[2] for x in ds if khung and x[1] == khung])
        c, d = doc([x[3] for x in ds if x[3] is not None])
        return {"thap": a and max(1, round(a)), "cao": b and max(1, round(b)), "khung": khung, "usd_thap": c and round(c, 2), "usd_cao": d and round(d, 2), "do_san": san}
