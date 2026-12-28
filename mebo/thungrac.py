"""Thùng rác: dự án chỉ được đánh dấu và nằm yên tại chỗ 7 ngày, nên lấy lại là nguyên vẹn. Hết hạn mới xóa thật.
Video gốc quý hơn dự án: mặc định trả về chỗ cũ trước; không trả được thì giữ dự án lại."""
import os
import re
import shutil
import stat
import time
from pathlib import Path

from . import source
from .tep import doc_json, ghi_json
from .trangthai import APP, DUOI_XOA

RAC, HAN = "thung-rac.json", 7 * 86400


class LoiThungRac(Exception):
    pass


def doc(da: Path) -> dict | None:
    """con: còn mấy ngày; loi: vì sao hết hạn mà chưa xóa được."""
    f = Path(da) / APP / RAC
    if not f.exists():
        return None
    try:
        d = doc_json(f, {})
        luc = float(d["luc"])
    except (ValueError, KeyError, TypeError, OSError):  # hỏng dấu thì tính lại từ đầu, không xóa sớm
        d, luc = {}, f.stat().st_mtime
    con = HAN - (time.time() - luc)
    return {"con": max(0, min(7, -int(-con // 86400))), "het": con <= 0, "ca_source": d.get("ca_source") is True, "loi": str(d.get("loi") or "")}


def do(da: Path) -> dict:
    """Số video gốc đang nằm trong dự án, để hỏi trước khi xóa."""
    files = source.liet_ke([str(Path(da) / "Video raw")])
    return {"so": len(files), "dung_luong": sum(f.stat().st_size for f in files)}


def bo(da: Path, ca_source: bool) -> None:
    ghi_json(Path(da) / APP / RAC, {"luc": time.time(), "ca_source": ca_source})


def lay_lai(da: Path) -> None:
    (Path(da) / APP / RAC).unlink(missing_ok=True)


def ghi_loi(da: Path, loi: str) -> None:
    f = Path(da) / APP / RAC
    d = doc(da)
    if d and d["loi"] != loi:
        try:
            cu = doc_json(f, {})
        except ValueError:
            cu = {"luc": f.stat().st_mtime}
        ghi_json(f, {**cu, "loi": loi})


def _tra_source(da: Path, skill: Path) -> None:
    nk = source._nhat_ky(da)
    if any(Path(tu).resolve().is_relative_to(da.resolve()) for tu, _ in nk):
        raise LoiThungRac("Chỗ cũ của video gốc nằm ngay trong dự án")
    cua_nk = {source._khoa(den) for _, den in nk}
    la = [f for f in source.liet_ke([str(da / "Video raw")]) if source._khoa(f) not in cua_nk]
    if la:
        raise LoiThungRac(f"Có {len(la)} file trong Video raw không rõ chỗ cũ, ví dụ {la[0].name}")
    if any(Path(den).exists() for _, den in nk):
        source.dua_ve(da, skill)
        if con := source.liet_ke([str(da / "Video raw")]):
            raise LoiThungRac(f"Còn {len(con)} video gốc chưa về chỗ cũ")


def _xoa_cay(p: Path) -> None:
    def chi_doc(ham, f, _):
        os.chmod(f, stat.S_IWRITE)
        ham(f)
    shutil.rmtree(p, onexc=chi_doc)


def xoa_han(da: Path, skill: Path, ca_source: bool) -> None:
    da = Path(da)
    if doc(da) is None or not (da / APP / "trang-thai.json").exists() or da.is_symlink() or da.is_junction():
        raise LoiThungRac("Dự án này không ở trong thùng rác")
    tam = da.with_name(da.name + DUOI_XOA)
    try:  # đổi tên thử: có file đang mở thì dừng khi chưa đụng gì
        os.rename(da, tam)
        os.rename(tam, da)
    except OSError:
        raise LoiThungRac("Có file của dự án đang mở. Đóng phần mềm dựng rồi thử lại") from None
    if not ca_source:
        try:
            _tra_source(da, skill)
        except OSError as e:
            raise LoiThungRac(f"Chưa trả được video gốc về chỗ cũ: {e}") from None
    os.rename(da, tam)
    try:
        _xoa_cay(tam)
    except OSError:
        pass  # tên đã đổi nên không còn là dự án; lần mở app sau dọn nốt


def don_do(goc: Path) -> None:
    """Dọn nốt folder mà lần xóa trước chưa xong."""
    for p in Path(goc).iterdir():
        if re.fullmatch(r"\d{3,}_.*_\d{6}" + re.escape(DUOI_XOA), p.name) and p.is_dir() and not p.is_junction():
            try:
                _xoa_cay(p)
            except OSError:
                pass
