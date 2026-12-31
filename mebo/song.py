"""Hình sóng của từng đoạn tiếng để vẽ layer. Chỉ đọc file trong dự án và thư viện, đọc một lần rồi lưu lại."""
import array
import math
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import canh, may
from .tep import doc_json, ghi_json

LUU, NHIP, TAN, DAI_NHAT = "Project/Docs/app/song.json", 20, 8000, 4 * 3600  # 20 cột mỗi giây, đoạn dài nhất 4 giờ
AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _dinh(p: Path, vao: float, dai: float) -> list[int] | None:
    """Đỉnh từng 0,05 giây, từ 0 đến 100."""
    dai = min(dai, DAI_NHAT)
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(vao), "-t", str(dai), "-i", str(p), "-map", "0:a:0", "-ac", "1", "-ar", str(TAN), "-f", "s16le", "-"],
                           capture_output=True, timeout=60, creationflags=AN)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode or len(r.stdout) < 2:
        return None
    a, k, n = array.array("h", r.stdout[:len(r.stdout) // 2 * 2]), TAN // NHIP, math.ceil(round(dai * NHIP, 3))
    ra = [round(min(32767, max(max(x), -min(x))) / 327.67) for i in range(0, len(a), k) if (x := a[i:i + k])][:n]
    return ra + [0] * (n - len(ra))


def doc(du_an: Path, thu_vien: Path, plan: str = "plan.csv") -> dict[str, list]:
    """{track tiếng: [hình sóng từng đoạn, hoặc None nếu không đọc được]}, cùng thứ tự với canh.dai."""
    du_an, duoc, viec = Path(du_an).resolve(), [Path(du_an).resolve(), Path(thu_vien).resolve()], {}
    goc = du_an / canh.DOCS
    try:
        cu = doc_json(du_an / LUU, {})
    except ValueError:
        cu = {}
    cu = cu if isinstance(cu, dict) else {}

    def khoa(c):
        try:
            p = (goc / c["tep"]).resolve()
            if not any(p.is_relative_to(x) for x in duoc) or not p.is_file():
                return None
            s = p.stat()
        except (OSError, ValueError):
            return None
        k = f"{p}|{s.st_size}|{s.st_mtime_ns}|{c['vao']}|{c['dai']}"
        viec[k] = (p, c["vao"], c["dai"])
        return k
    lop = {t: [khoa(c) for c in ds] for t, ds in canh.lop(du_an, plan).items() if t[0] == "A"}
    moi = [k for k in viec if k not in cu]
    with ThreadPoolExecutor(may.luong(4)) as ex:
        co = {k: cu[k] for k in viec if k in cu} | dict(zip(moi, ex.map(lambda k: _dinh(*viec[k]), moi)))
    if co != cu:
        ghi_json(du_an / LUU, co)
    return {t: [co.get(k) for k in ds] for t, ds in lop.items()}
