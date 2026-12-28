"""Ảnh bìa nét cho màn Dự án: một khung hình từ bản dựng mới nhất, chưa có thì từ clip source đầu tiên."""
import csv
import subprocess
from pathlib import Path

from .trangthai import APP

_AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_hong: set[str] = set()  # file không đọc được thì không thử lại mãi


def co(da: Path) -> str | None:
    return next((f.relative_to(da).as_posix() for f in (Path(da) / APP).glob("bia-*.jpg")), None)


def _nguon(da: Path) -> tuple[Path, float] | None:
    ds = [f for x in ("Final", "Preview") for f in (da / "Export" / x).glob("*.mp4")]
    if ds:
        return max(ds, key=lambda f: f.stat().st_mtime), 0
    try:
        with open(da / "Project/Docs/scan/inventory.csv", encoding="utf-8-sig", newline="") as h:
            for d in csv.DictReader(h):
                if float(d.get("w") or 0) and Path(d["file"]).is_file():
                    return Path(d["file"]), float(d.get("sec") or 0) / 2
    except (OSError, ValueError, KeyError, csv.Error):
        pass
    return None


def lam(da: Path, ffmpeg: str) -> bool:
    da = Path(da)
    if not (n := _nguon(da)):
        return False
    f, luc = n
    s = f.stat()
    ten = f"bia-{s.st_mtime_ns // 10**6:x}-{s.st_size:x}.jpg"
    dich, khoa = da / APP / ten, f"{f}|{ten}"
    if dich.exists() or khoa in _hong:
        return False
    tam = dich.with_name("tam-" + ten)
    # bản dựng: chọn khung tiêu biểu trong những giây đầu, tránh khung đen mở phim
    loc = ("" if luc else "thumbnail=150,") + "scale=960:960:force_original_aspect_ratio=decrease"
    try:
        r = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-ss", f"{luc:.2f}", "-i", str(f), "-frames:v", "1", "-vf", loc, "-q:v", "3", str(tam)],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, creationflags=_AN)
        if r.returncode or not tam.is_file():
            raise OSError("ffmpeg")
        cu = list((da / APP).glob("bia-*.jpg"))
        tam.replace(dich)
        for x in cu:
            x.unlink(missing_ok=True)
        return True
    except (OSError, subprocess.TimeoutExpired):
        _hong.add(khoa)
        tam.unlink(missing_ok=True)
        return False
