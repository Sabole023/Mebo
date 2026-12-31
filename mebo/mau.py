"""Ảnh trước và sau khi chỉnh màu của từng cảnh, lấy thẳng từ source và file màu. Chỉ đọc source, không gọi AI."""
import csv
import hashlib
import re
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PureWindowsPath
from typing import Callable

from . import canh, may
from .canh import DOCS, _doc, _so, _ten
from .trangthai import APP

ANH = f"{APP}/mau"
_AN = subprocess.CREATE_NO_WINDOW


def plan_moi(du_an: Path) -> str | None:
    """Kế hoạch mới nhất của cả phim. AI hay viết thêm plan nháp vài cảnh để thử màu: plan thiếu quá nhiều cảnh so với plan chính thì bỏ qua."""
    docs, ds = Path(du_an) / DOCS, {}
    for p in docs.glob("plan*.csv"):
        try:
            if p.name != "plan-tho.csv":
                ds[p.name] = (p.stat().st_mtime, {PureWindowsPath(d.get("file") or "").stem.lower() for d in _doc(p) if "V1" in (d.get("track") or "").upper().split("+")})
        except OSError:  # vừa bị đổi tên
            pass
    if not ds:
        return None
    chinh = ds["plan.csv"][1] if "plan.csv" in ds else max((c for _, c in ds.values()), key=len)
    du = {t: luc for t, (luc, c) in ds.items() if len(c & chinh) >= .6 * len(chinh)}
    return max(du, key=du.get) if du else None


def _canh(du_an: Path, plan: str) -> list[dict]:
    """Các cảnh của V1 theo thứ tự trên phim, kèm chỗ lấy ảnh và nội dung file màu."""
    ra, docs, dau, luts = [], Path(du_an) / DOCS, 0.0, {}
    for d in _doc(docs / plan):
        a, b = _so(d.get("in") or 0, -1), _so(d.get("out"), -1)
        if "V1" not in (d.get("track") or "").upper().split("+") or a < 0 or b <= a or not d.get("file"):
            continue
        dau = _so(d["start"], dau) if d.get("start") else dau
        lut = None
        if d.get("lut"):
            p = docs / d["lut"]
            try:
                lut = luts.setdefault(p, p.read_bytes())
            except OSError:
                pass  # AI chưa ghi xong file màu
        ten = PureWindowsPath(d["file"]).stem
        ra.append({"ten": _ten(d.get("note") or "") or _ten(ten) or ten, "dau": round(dau, 3), "giua": round(dau + (b - a) / canh.toc(d) / 2, 3), "file": docs / d["file"], "luc": round((a + b) / 2, 3), "lut": lut})
        dau += (b - a) / canh.toc(d)
    return ra


class Mau:
    def __init__(self, khi_doi: Callable[[], None]):
        self._khi_doi, self._khoa, self._dang, self._hong = khi_doi, threading.Lock(), set(), set()

    def xem(self, du_an: Path, plan: str, ffmpeg: str = "ffmpeg") -> dict:
        """Trả ngay những ảnh đã có; ảnh còn thiếu thì làm ở nền rồi báo giao diện vẽ lại."""
        du_an, ra, viec = Path(du_an), [], {}
        for i, c in enumerate(_canh(du_an, plan)):
            try:
                s = c["file"].stat()
                dau = f"{c['file']}|{s.st_size}|{s.st_mtime_ns}|{c['luc']}"
            except OSError:
                dau = None

            def anh(lut):
                if dau is None:
                    return None
                ten = hashlib.md5(dau.encode() + (lut or b"")).hexdigest() + ".jpg"
                p = du_an / ANH / ten
                if p.exists():
                    return f"{ANH}/{ten}"
                if p not in self._hong:
                    viec[p] = (c["file"], c["luc"], lut)
                return None
            ra.append({"so": i + 1, "ten": c["ten"], "dau": c["dau"], "giua": c["giua"], "truoc": anh(None), "sau": anh(c["lut"]) if c["lut"] else None, "da_chinh": bool(c["lut"])})
        with self._khoa:
            viec = {p: v for p, v in viec.items() if p not in self._dang}
            self._dang |= set(viec)
        if viec:
            threading.Thread(target=self._lam, args=(viec, ffmpeg), daemon=True).start()
        return {"canh": ra, "dang_lam": any(p.is_relative_to(du_an) for p in list(self._dang))}

    def _lam(self, viec: dict, ffmpeg: str) -> None:
        dem = iter(range(1, len(viec) + 1))

        def mot(x):
            p, (f, luc, lut) = x
            try:
                with tempfile.TemporaryDirectory() as t:
                    loc = "scale=960:960:force_original_aspect_ratio=decrease:force_divisible_by=2"
                    if lut:
                        (Path(t) / "m.cube").write_bytes(lut)
                        loc += ":in_color_matrix=auto,format=gbrp10le,lut3d=m.cube"
                    subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-ss", str(luc), "-i", str(f.resolve()), "-frames:v", "1", "-vf", loc, "-q:v", "3", "a.jpg"],
                                   cwd=t, check=True, capture_output=True, creationflags=_AN, timeout=60)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(Path(t) / "a.jpg", p)
            except (OSError, subprocess.SubprocessError):
                self._hong.add(p)  # file hỏng thì không thử mãi
            with self._khoa:
                self._dang.discard(p)
            if next(dem) % 6 == 0:
                self._khi_doi()
        with ThreadPoolExecutor(may.luong(3)) as ex:
            list(ex.map(mot, viec.items()))
        self._khi_doi()
