"""Trạng thái từng dự án và kết quả Claude gửi về."""
import json
import math
import re
from pathlib import Path
from urllib.parse import urlsplit

from .tep import doc_json, ghi_json

DUOI_XOA = ".dang-xoa"  # folder đang xóa dở, không còn là dự án
GIAI_DOAN = ["G0", "G1", "G2", "G3", "G4", "G5"]
APP = "Project/Docs/app"
MOI = {"giai_doan": "G0", "trang_thai": "moi", "session_id": None, "phien_giai_doan": None, "phien_model": None, "phien_muc": None, "phien_may": None, "phien_luc": 0, "phien_dai": 0, "muc_duyet": 6, "luot_bat_dau": 0,
       "thong_bao": "", "ket_qua": None, "viec": None, "truoc": None, "nhac": None, "soat": None, "bao_sau": "", "do_han": None}  # nhac: None (chưa tới, hoặc dự án cũ) | goi_y | nghe | da_chon


class KetQuaLoi(Exception):
    pass


def doc(du_an: Path) -> dict:
    try:
        d = {**MOI, **doc_json(Path(du_an) / APP / "trang-thai.json", {})}
        for h in (d["ket_qua"] or {}).get("cau_hoi") or []:
            if "phu" not in h:  # câu hỏi lưu từ bản Mebo trước chưa có phần vẽ thẻ
                h.update(_the(Path(du_an).resolve(), h))
        return d
    except (ValueError, TypeError, AttributeError, KeyError):
        return {**MOI, "trang_thai": "loi", "thong_bao": "File trạng thái của dự án bị hỏng"}


def ghi(du_an: Path, d: dict) -> None:
    ghi_json(Path(du_an) / APP / "trang-thai.json", d)


def ban_cuoi(du_an: Path) -> list[Path]:
    return sorted(p for p in (Path(du_an) / "Export/Final").glob("*")
                  if p.suffix.lower() in (".mp4", ".mov") and p.stat().st_size)


def _the(du_an: Path, h: dict) -> dict:
    """Phần để vẽ thẻ chọn: mỗi lựa chọn một dòng phụ, một hình, một link. Thiếu hay sai thì để trống, câu hỏi vẫn dùng được."""
    n = len(h["lua_chon"])

    def cot(khoa):
        ds = h.get(khoa)
        ds = ds[:n] if isinstance(ds, list) else []
        return ds + [None] * (n - len(ds))

    def hinh(x):
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            return {"giay": x} if math.isfinite(x) and x >= 0 else None
        if not isinstance(x, str) or not x.lower().endswith((".jpg", ".jpeg", ".png")):
            return None
        try:
            p = (du_an / x).resolve()
            return {"anh": p.relative_to(du_an).as_posix()} if p.is_relative_to(du_an) and p.is_file() else None
        except (OSError, ValueError):
            return None

    def link(x):
        try:
            u = urlsplit(x) if isinstance(x, str) else None
            return x if u and u.scheme in ("http", "https") and u.hostname else None
        except ValueError:
            return None
    return {"phu": [x if isinstance(x, str) else "" for x in cot("phu")], "hinh": [hinh(x) for x in cot("hinh")],
            "link": [link(x) for x in cot("link")], "them": str(h.get("them") or h.get("ly_do") or "")}


def doc_cho_duyet(du_an: Path, tu_luc: float) -> dict:
    du_an = Path(du_an).resolve()
    f = du_an / APP / "cho-duyet.json"
    if not f.exists():
        raise KetQuaLoi("không có file kết quả")
    if f.stat().st_mtime < tu_luc - 1:
        raise KetQuaLoi("chỉ có kết quả cũ của lượt trước")
    try:
        d = json.loads(f.read_text(encoding="utf-8-sig"))
    except ValueError:
        raise KetQuaLoi("file kết quả sai định dạng") from None
    if not isinstance(d, dict) or d.get("cong") not in GIAI_DOAN or d.get("trang_thai") not in ("cho_duyet", "loi", "xong"):
        raise KetQuaLoi("file kết quả thiếu thông tin")
    hoi = d.get("cau_hoi") or []
    if not isinstance(hoi, list) or any(not isinstance(h, dict) or not h.get("id") or not h.get("hoi") for h in hoi):
        raise KetQuaLoi("câu hỏi trong file kết quả sai định dạng")
    da_co = set()
    for n, h in enumerate(hoi, 1):
        h["id"] = str(h["id"]) if str(h["id"]) not in da_co else f"{h['id']}#{n}"  # trùng id thì câu này đè câu trả lời của câu kia
        da_co.add(h["id"])
        ds = h.get("lua_chon")
        h["lua_chon"] = [str(x).strip() or f"Lựa chọn {i}" for i, x in enumerate(ds if isinstance(ds, list) else [], 1)]
        i = h.get("de_xuat")
        h["de_xuat"] = i if type(i) is int and 0 <= i < len(h["lua_chon"]) else None
        h.update(_the(du_an, h))
    xem, thieu = [], []
    for x in d.get("xem") or []:
        p = (du_an / str(x)).resolve()
        (xem if p.is_relative_to(du_an) and p.is_file() else thieu).append(str(x))
    return {**d, "tom_tat": str(d.get("tom_tat") or ""), "cau_hoi": hoi, "xem": xem, "thieu_file": thieu}


def _cac_du_an(goc: Path, ngoai=()) -> list[Path]:
    """Dự án trong folder gốc, và những dự án người dùng đã lưu ra nơi khác."""
    ds = {p.name: p for p in [*map(Path, ngoai), *Path(goc).iterdir()] if re.match(r"\d{3,}_.*_\d{6}$", p.name) and p.is_dir()}
    return sorted(ds.values(), key=lambda p: p.name, reverse=True)


def so_tiep(goc: Path, ngoai=()) -> int:
    return max((int(p.name.split("_")[0]) for p in _cac_du_an(goc, ngoai)), default=0) + 1


def danh_sach(goc: Path, ngoai=()) -> list[dict]:
    return [{"ten": p.name, "duong": str(p), "trong_app": (p / APP / "trang-thai.json").exists(),
             **{k: d[k] for k in ("giai_doan", "trang_thai", "thong_bao")}}
            for p in _cac_du_an(goc, ngoai) for d in [doc(p)]]


def khoi_phuc(goc: Path, ngoai=()) -> None:
    """Sau khi app bị tắt đột ngột: không dự án nào còn đang chạy thật."""
    for p in _cac_du_an(goc, ngoai):
        if not (p / APP / "trang-thai.json").exists():
            continue
        if (d := doc(p))["giai_doan"] == "G5" and d["trang_thai"] != "xong":  # bản cũ để AI xuất; giờ người dùng tự xuất nên AI không còn việc gì
            ghi(p, {**d, "trang_thai": "xong", "truoc": None, "viec": None, "soat": None, "thong_bao": ""})
        elif d["trang_thai"] == "dang_chay":
            ghi(p, {**d, "trang_thai": d["truoc"] or "tam_dung", "truoc": None,
                    "thong_bao": "App đã tắt khi đang chạy. Bấm Chạy tiếp để làm nốt."})
