"""Lưu mốc để quay lại, và chép cả dự án sang chỗ khác. Không hàm nào ở đây xóa hay sửa bản gốc của video."""
import hashlib
import json
import os
import re
import shutil
import time
from datetime import datetime
from pathlib import Path

from . import source, trangthai
from .tep import doc_json, ghi_json
from .trangthai import APP

MOC = f"{APP}/moc"
GIU = {".csv", ".json", ".md", ".txt", ".otio", ".xml", ".prproj", ".drp", ".drt", ".cube", ".srt", ".ass", ".py"}
CHU = {".csv", ".json", ".md", ".txt", ".otio", ".xml", ".py"}  # file chữ có thể ghi đường dẫn của dự án
KHOI = 4 * 1024 * 1024
NHAT_KY = "Project/Docs/nhat-ky-nhap.csv"
TAM = (f"{APP}/chat-truoc", f"{APP}/doc-nhanh", f"{APP}/doan", f"{APP}/may", f"{APP}/mau", f"{APP}/xem", f"{APP}/nhe")  # đoạn dựng sẵn, số đo tiến độ, ảnh màu, bản xem nhẹ: máy tự làm lại được


class LoiLuu(Exception):
    pass


# --- Mốc ---
def _file_moc(du_an: Path) -> list[Path]:
    """Timeline, kế hoạch, ghi chú, trạng thái. Không lấy video, và không lấy bảng token vì token đã dùng là đã dùng."""
    bo = (du_an / MOC, du_an / APP / "token.json", *(du_an / x for x in TAM))
    return [p for p in (du_an / "Project").rglob("*") if p.suffix.lower() in GIU and not any(p.is_relative_to(b) for b in bo)
            and p.is_file() and p.stat().st_size < 50_000_000]


def luu(du_an: Path, ghi: str = "") -> str:
    du_an, luc = Path(du_an).resolve(), datetime.now()
    d = du_an / MOC / f"{luc:%Y%m%d-%H%M%S-%f}"
    for p in _file_moc(du_an):
        den = d / "tep" / p.relative_to(du_an)
        den.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, den)
    # ghi sau cùng: thiếu file này nghĩa là mốc chưa lưu xong
    ghi_json(d / "moc.json", {"ghi": ghi.strip()[:120], "luc": luc.timestamp(), "giai_doan": trangthai.doc(du_an)["giai_doan"]})
    return d.name


def cac_moc(du_an: Path) -> list[dict]:
    ra = []
    for f in sorted((Path(du_an) / MOC).glob("*/moc.json"), reverse=True):
        try:
            d = doc_json(f, {})
            ra.append({"id": f.parent.name, "ghi": str(d["ghi"]), "luc": float(d["luc"]), "giai_doan": str(d["giai_doan"])})
        except (ValueError, KeyError, TypeError):
            continue
    return ra


def _can_chep(du_an: Path) -> list[Path]:
    return [p for p in du_an.rglob("*") if not any(p.is_relative_to(du_an / x) for x in TAM)]


def _doc(p: Path) -> bytes:
    return p.read_bytes() if p.exists() else b""


def ve_moc(du_an: Path, id: str) -> None:
    du_an = Path(du_an).resolve()
    if id not in {m["id"] for m in cac_moc(du_an)}:
        raise LoiLuu("Không thấy mốc này")
    tep = du_an / MOC / id / "tep"
    if _doc(tep / NHAT_KY) != _doc(du_an / NHAT_KY):
        raise LoiLuu("Từ mốc này đến nay source đã được di chuyển, nên quay lại sẽ làm mất liên kết với source. Chỉ quay lại được các mốc lưu sau lần di chuyển đó")
    luu(du_an, "Trước khi quay lại mốc cũ")
    for p in [p for p in tep.rglob("*") if p.is_file()]:
        den = du_an / p.relative_to(tep)
        den.parent.mkdir(parents=True, exist_ok=True)
        tam = den.with_name(den.name + ".tam")
        shutil.copy2(p, tam)
        os.replace(tam, den)
    _phien_moi(du_an)


def _phien_moi(du_an: Path) -> None:
    """AI đang nhớ chuyện của bản khác, nên cho phiên mới đọc lại dự án từ đầu."""
    if (du_an / APP / "trang-thai.json").exists():
        trangthai.ghi(du_an, {**trangthai.doc(du_an), "session_id": None, "phien_giai_doan": None, "phien_model": None, "phien_may": None})


# --- Chép dự án ---
def do(du_an: Path, dich: Path, khai: list[str]) -> dict:
    du_an = Path(du_an).resolve()
    ds = [p.stat().st_size for p in _can_chep(du_an) if p.is_file()]
    trong = shutil.disk_usage(dich).free
    return {"so_file": len(ds), "dung_luong": sum(ds), "trong": trong, "du_cho": sum(ds) < trong,
            "source_ngoai": sum(not p.resolve().is_relative_to(du_an) for p in source.liet_ke(khai))}


def _bam(p: Path, theo=lambda n: None) -> str:
    b = hashlib.sha256()
    with open(p, "rb") as f:
        while d := f.read(KHOI):
            b.update(d)
            theo(len(d))
    return b.hexdigest()


def _chep_file(tu: Path, den: Path, theo) -> str:
    b = hashlib.sha256()
    with open(tu, "rb") as f, open(den, "wb") as g:
        while d := f.read(KHOI):
            b.update(d)
            g.write(d)
            theo(len(d))
    shutil.copystat(tu, den)
    return b.hexdigest()


def _cach_viet(p: Path) -> list[str]:
    """Các cách một đường dẫn được ghi trong timeline: Premiere, địa chỉ file, JSON, Windows, gạch xuôi."""
    ra, w = [], str(p)
    if p.drive.endswith(":"):
        u = p.as_uri()
        ra = [f"file://localhost/{u[8]}%3a{u[10:]}", u]
    return [*ra, json.dumps(w, ensure_ascii=False)[1:-1], w, p.as_posix()]


def _doi_duong(goc: Path, cu: Path, moi: Path) -> None:
    a, b = _cach_viet(cu), _cach_viet(moi)
    if len(a) != len(b):  # ổ mạng không có dạng địa chỉ file, nên chỉ đổi các dạng cả hai bên cùng có
        a, b = a[-3:], b[-3:]
    # sau tên dự án phải là hết tên, để không đụng dự án khác có tên bắt đầu giống hệt
    mau = re.compile("(?:" + "|".join(f"({re.escape(x)})" for x in a) + r")(?![\w.%-])", re.I)
    for p in (goc / "Project").rglob("*"):
        if p.suffix.lower() not in CHU or not p.is_file():
            continue
        s, luc = p.read_bytes().decode("utf-8", "surrogateescape"), p.stat()
        if (t := mau.sub(lambda m: b[m.lastindex - 1], s)) != s:
            p.write_bytes(t.encode("utf-8", "surrogateescape"))
            os.utime(p, ns=(luc.st_atime_ns, luc.st_mtime_ns))


def chep(du_an: Path, dich: Path, so: int, them_ten: str = "", bao=lambda x: None, huy=lambda: False) -> Path:
    """Chép sang folder tạm, so khớp từng file, xong hết mới đặt tên thật."""
    du_an, dich = Path(du_an).resolve(), Path(dich)
    if not dich.is_dir():
        raise LoiLuu(f"Không thấy folder {dich}")
    dich = dich.resolve()
    if dich.is_relative_to(du_an):
        raise LoiLuu("Không chép dự án vào trong chính nó được. Chọn folder khác")
    tat = _can_chep(du_an)
    files = [p for p in tat if p.is_file()]
    tong, trong = sum(p.stat().st_size for p in files), shutil.disk_usage(dich).free
    if tong >= trong:
        raise LoiLuu(f"Ổ đích không đủ chỗ: cần {tong / 1e9:.1f} GB, còn {trong / 1e9:.1f} GB")
    moi = dich / re.sub(r"^\d+", f"{so:03d}", du_an.name)
    tam = dich / f"{moi.name}.dang-chep-{int(time.time() * 1000)}"
    if moi.exists():
        raise LoiLuu(f"Đã có folder {moi}")
    xong = 0

    def theo(n):
        nonlocal xong
        xong += n
        if huy():
            raise LoiLuu("Đã hủy, chưa tạo bản nào")
        bao(min(1, xong / (2 * tong or 1)))
    tam.mkdir()
    try:
        for p in tat:
            if p.is_dir():
                (tam / p.relative_to(du_an)).mkdir(parents=True, exist_ok=True)
        for p in files:
            den = tam / p.relative_to(du_an)
            if _chep_file(p, den, theo) != _bam(den, theo):
                raise LoiLuu(f"Bản chép không khớp với bản gốc: {p.name}. Đã bỏ bản chép, bản gốc còn nguyên")
        _doi_duong(tam, du_an, moi)
        _phien_moi(tam)
        f = tam / APP / "brief.json"
        if them_ten and f.exists():
            b = doc_json(f, {})
            ghi_json(f, {**b, "ten": f"{b.get('ten') or du_an.name}{them_ten}"})
        for lan in range(20):  # phần mềm diệt virus có thể đang giữ file vừa chép
            try:
                tam.rename(moi)
                break
            except PermissionError:
                if lan == 19:
                    raise
                time.sleep(.25)
    except BaseException:
        shutil.rmtree(tam, ignore_errors=True)  # chỉ là bản chép dở do chính hàm này tạo
        raise
    return moi
