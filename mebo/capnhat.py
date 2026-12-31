"""Cập nhật Mebo từ bản đã phát hành trên GitHub. Không cần cài Git.

Chỉ hỏi số phiên bản và tải mã của app, không gửi gì về máy hay dự án. Ngoài đây, chỉ nhac.py ra mạng, để thử link nghe nhạc."""
import io
import re
import urllib.request
import zipfile
from pathlib import Path

KHO = "Sabole023/Mebo"
RIENG = {"caidat.json", "nhap.json", "hieu-ung-rieng.json", "ban-da-xem.txt", "thoi-gian.json", "han-muc.json", "NHAT-KY.md", "ho-so-nguoi-dung.md"}


class LoiCapNhat(Exception):
    pass


def _tai(url: str) -> tuple[str, bytes]:
    """(địa chỉ sau khi chuyển hướng, nội dung)"""
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.geturl(), r.read(60_000_000)


def _so(chu: str) -> tuple | None:
    chu = chu.strip()
    return tuple(map(int, chu.split("."))) if re.fullmatch(r"\d+(\.\d+){1,3}", chu) else None


def ban_moi(goc: Path, tai=_tai) -> str | None:
    """Số phiên bản mới hơn trên GitHub; None nếu không có, mất mạng, hoặc đây là bản đang phát triển."""
    goc = Path(goc)
    if (goc / ".git").exists():
        return None
    try:
        moi = _moi_nhat(tai)
        co = (goc / "PHIEN-BAN").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
    return moi if _so(moi) and _so(moi) > (_so(co) or ()) else None


def _moi_nhat(tai) -> str:
    """Bản phát hành mới nhất; trang releases/latest chuyển hướng tới .../tag/v0.4.0."""
    return tai(f"https://github.com/{KHO}/releases/latest")[0].rpartition("/tag/v")[2]


def tin_ban(goc: Path, da_xem: Path, phien: str) -> dict | None:
    """Có gì mới kể từ bản người dùng đã thấy lần trước; None nếu không có gì để báo."""
    goc, da_xem = Path(goc), Path(da_xem)
    tu = da_xem.read_text(encoding="utf-8").strip() if da_xem.exists() else None
    if tu == phien:
        return None
    try:
        chu = (goc / "CO-GI-MOI.md").read_text(encoding="utf-8")
    except OSError:
        chu = ""
    moi, cu = [], _so(tu or "")
    for muc in chu.split("\n## ")[1:]:
        so, _, than = muc.partition("\n")
        if (n := _so(so)) and n <= _so(phien) and (n > cu if cu else n == _so(phien)):
            moi += [x[2:].strip() for x in than.splitlines() if x.startswith("- ")]
    return {"phien": phien, "tu": tu, "moi": moi}


def cap_nhat(goc: Path, tai=_tai) -> str:
    goc = Path(goc).resolve()
    if (goc / ".git").exists():
        raise LoiCapNhat("Đây là bản đang phát triển, hãy dùng git pull")
    try:
        z = zipfile.ZipFile(io.BytesIO(tai(f"https://github.com/{KHO}/archive/refs/tags/v{_moi_nhat(tai)}.zip")[1]))
        ds = {}
        for ten in z.namelist():
            trong = ten.partition("/")[2]
            if not trong or ten.endswith("/"):
                continue
            dich = (goc / trong).resolve()
            if not dich.is_relative_to(goc):
                raise LoiCapNhat("Gói cập nhật có đường dẫn lạ")
            if dich.name not in RIENG and not trong.startswith(("thu-vien/", "bo-sung/", "cua-toi/")):
                ds[dich] = z.read(ten)  # đọc hết trước, hỏng ở đâu cũng chưa đụng vào app
    except (OSError, zipfile.BadZipFile) as e:
        raise LoiCapNhat(f"Không tải được bản mới: {e}") from None
    phien = ds.get(goc / "PHIEN-BAN", b"").decode("utf-8", "replace").strip()
    if not _so(phien):
        raise LoiCapNhat("Gói cập nhật thiếu số phiên bản")
    if _so(phien) < (_so((goc / "PHIEN-BAN").read_text(encoding="utf-8")) or ()):
        raise LoiCapNhat(f"Bản {phien} cũ hơn bản đang dùng")
    can = goc / "requirements.txt"
    if can.exists() and ds.get(can, b"").split() != can.read_bytes().split():
        raise LoiCapNhat(f"Bản {phien} cần thêm thư viện mới. Tải bộ cài mới nhất trên trang GitHub của Mebo rồi cài đè lên")
    cuoi = ds.pop(goc / "PHIEN-BAN")
    for p, du_lieu in [*ds.items(), (goc / "PHIEN-BAN", cuoi)]:  # số phiên bản ghi sau cùng: dở dang thì bấm lại được
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(du_lieu)
    return phien
