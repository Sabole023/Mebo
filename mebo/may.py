"""Dò máy rồi đề xuất thiết lập. Kết quả chỉ nằm trên máy này; người dùng bấm nhận thì mới đổi."""
import ctypes
import os
import shutil
import string
import subprocess
from pathlib import Path

NEN_CO = 100  # GB trống nên có: source, bản xem nhẹ và các bản xuất
SAP_DAY = 20


class _Ram(ctypes.Structure):
    _fields_ = [("dai", ctypes.c_ulong), ("phan", ctypes.c_ulong), *((f"x{i}", ctypes.c_ulonglong) for i in range(7))]


def ram_gb() -> int:
    r = _Ram()
    r.dai = ctypes.sizeof(r)
    return round(r.x0 / 2**30) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(r)) else 0


def la_yeu() -> bool:
    return (os.cpu_count() or 1) < 6 or 0 < ram_gb() < 12


def luong(n: int) -> int:
    """Số việc chạy cùng lúc: máy yếu thì giảm nửa cho khỏi đơ."""
    return max(1, n // 2) if la_yeu() else n


def _o_co_dinh() -> list[str]:
    return [f"{c}:/" for c in string.ascii_uppercase if ctypes.windll.kernel32.GetDriveTypeW(f"{c}:\\") == 3]


def o_dia() -> list[dict]:
    ra = []
    for o in _o_co_dinh():
        try:
            d = shutil.disk_usage(o)
        except OSError:  # ổ vừa rút hoặc đang khóa
            continue
        ra.append({"o": o, "trong": d.free // 10**9, "tong": d.total // 10**9})
    return ra


def card(cd: dict) -> str | None:
    """Card nén phim được: vedit.py nén thử thật vài khung rồi mới trả lời."""
    try:
        r = subprocess.run([cd["python"], "-X", "utf8", str(Path(cd["skill"]) / "scripts/vedit.py"), "do_card"], capture_output=True, timeout=60, stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        ten = r.stdout.decode("utf-8", "replace").strip()
        return ten if ten in ("nvidia", "intel", "amd") else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def do(cd: dict) -> dict:
    return {"nhan": os.cpu_count() or 1, "ram": ram_gb(), "card": card(cd), "o": o_dia(), "yeu": la_yeu()}


MUC = {"antigravity": {"pro": "tiet_kiem", "ultra": "chat_luong"}, "claude": {"max": "chat_luong", "ultra": "chat_luong"}}


def de_xuat(m: dict, ai: str, goi: str, goc: str) -> dict:
    nay = next((x for x in m["o"] if x["o"][:2].lower() == goc[:2].lower()), None)
    rong = max(m["o"], key=lambda x: x["trong"], default=None)
    doi = nay and nay["trong"] < NEN_CO and rong["trong"] > nay["trong"]
    return {"che_do": MUC.get(ai, {}).get(goi, "tiet_kiem" if ai == "claude" else "nhe"),  # Claude Code chỉ có ở gói trả tiền
            "ban_cuoi": "nhanh", "muc_xem": "nhe" if m["yeu"] else "tu_dong",
            "whisper": "nvidia" if m["card"] == "nvidia" else "nhe" if m["yeu"] else "cpu",
            "goc": rong["o"] + "Mebo" if doi else goc}
