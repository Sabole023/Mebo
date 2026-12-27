"""Cập nhật Mebo từ GitHub, chỉ khi người dùng bấm. Không cần cài Git."""
import io
import re
import urllib.request
import zipfile
from pathlib import Path

KHO = "Sabole023/Mebo"
RIENG = {"caidat.json", "NHAT-KY.md", "ho-so-nguoi-dung.md"}


class LoiCapNhat(Exception):
    pass


def _tai(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read(60_000_000)


def _so(chu: str) -> tuple | None:
    chu = chu.strip()
    return tuple(map(int, chu.split("."))) if re.fullmatch(r"\d+(\.\d+){1,3}", chu) else None


def ban_moi(goc: Path, tai=_tai) -> str | None:
    """Số phiên bản mới hơn trên GitHub; None nếu không có, mất mạng, hoặc đây là bản đang phát triển."""
    goc = Path(goc)
    if (goc / ".git").exists():
        return None
    try:
        moi = tai(f"https://raw.githubusercontent.com/{KHO}/main/PHIEN-BAN").decode("utf-8")
        co = (goc / "PHIEN-BAN").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
    return moi.strip() if _so(moi) and _so(moi) > (_so(co) or ()) else None


def cap_nhat(goc: Path, tai=_tai) -> str:
    goc = Path(goc).resolve()
    if (goc / ".git").exists():
        raise LoiCapNhat("Đây là bản đang phát triển, hãy dùng git pull")
    try:
        z = zipfile.ZipFile(io.BytesIO(tai(f"https://github.com/{KHO}/archive/refs/heads/main.zip")))
        ds = {}
        for ten in z.namelist():
            trong = ten.partition("/")[2]
            if not trong or ten.endswith("/"):
                continue
            dich = (goc / trong).resolve()
            if not dich.is_relative_to(goc):
                raise LoiCapNhat("Gói cập nhật có đường dẫn lạ")
            if dich.name not in RIENG and not trong.startswith("thu-vien/"):
                ds[dich] = z.read(ten)  # đọc hết trước, hỏng ở đâu cũng chưa đụng vào app
    except (OSError, zipfile.BadZipFile) as e:
        raise LoiCapNhat(f"Không tải được bản mới: {e}") from None
    phien = ds.get(goc / "PHIEN-BAN", b"").decode("utf-8", "replace").strip()
    if not _so(phien):
        raise LoiCapNhat("Gói cập nhật thiếu số phiên bản")
    cuoi = ds.pop(goc / "PHIEN-BAN")
    for p, du_lieu in [*ds.items(), (goc / "PHIEN-BAN", cuoi)]:  # số phiên bản ghi sau cùng: dở dang thì bấm lại được
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(du_lieu)
    return phien
