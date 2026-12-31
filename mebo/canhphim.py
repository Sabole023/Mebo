"""Phim theo từng cảnh ở tab Phân tích. AI viết canh-phim.json, người dùng xếp lại, và thứ tự họ xếp là quyết định."""
import re
from pathlib import Path, PureWindowsPath

from .canh import DOCS, _doc, _so
from .tep import doc_json, ghi_json
from .trangthai import APP

F, CU = f"{APP}/canh-phim.json", f"{APP}/canh-phim-cu.json"
_NHO = 30  # số bước hoàn tác


class LoiCanh(Exception):
    pass


def _so_canh(x) -> int | None:
    m = re.match(r"SC0*(\d+)", str(x or "").strip(), re.I)
    return int(m[1]) if m else None


def _kiem(d) -> dict:
    """Chuẩn hóa file AI viết. Không có cảnh nào dùng được thì báo lỗi."""
    if isinstance(d, list):
        d = {"canh": d}
    if not isinstance(d, dict) or not isinstance(d.get("canh"), list):
        raise LoiCanh("danh sách cảnh sai định dạng")
    co = set()

    def mot(c):
        if not isinstance(c, dict) or not str(c.get("ten") or "").strip():
            return None
        n = _so_canh(c.get("id"))
        if n is None or n in co:
            n = next(i for i in range(1, 9999) if i not in co and i not in goc)
        co.add(n)
        clip = c.get("clip")
        phan = " ".join(str(c.get("phan") or "").split())[:40]
        return {**({"phan": phan} if phan else {}), "id": f"SC{n:02}", "ten": str(c["ten"]).strip()[:80], "giay": max(0.0, round(_so(c.get("giay")), 1)), "y": str(c.get("y") or "").strip()[:300],
                "clip": [str(x) for x in clip if isinstance(x, str)][:20] if isinstance(clip, list) else []}
    bo = d.get("bo") if isinstance(d.get("bo"), list) else []
    goc = {_so_canh(c.get("id")) for c in [*d["canh"], *bo] if isinstance(c, dict)}
    ra = {"canh": [x for c in d["canh"] if (x := mot(c))], "bo": [x for c in bo if (x := mot(c))], "nguoi_dung": bool(d.get("nguoi_dung"))}
    if not ra["canh"]:
        raise LoiCanh("danh sách cảnh trống")
    return ra


def tho(du_an: Path) -> dict | None:
    try:
        d = doc_json(Path(du_an) / F, None)
        return _kiem(d) if d is not None else None
    except (ValueError, LoiCanh, OSError):
        return None


def _cu(du_an: Path) -> list:
    try:
        d = doc_json(Path(du_an) / CU, [])
        return d if isinstance(d, list) else []
    except ValueError:
        return []


def _nho(du_an: Path, d: dict) -> None:
    ghi_json(Path(du_an) / CU, [*_cu(du_an), d][-_NHO:])


def doc(du_an: Path, kho: list[dict]) -> dict | None:
    """Cho giao diện: mỗi cảnh kèm ảnh của clip đầu tiên nhận ra được."""
    if not (d := tho(du_an)):
        return None
    anh = {}
    for c in kho:
        if c["anh"]:
            for k in (c["file"].lower(), f"{c['noi']}/{c['file']}".lower(), PureWindowsPath(c["file"]).stem.lower(), c.get("file_nay", "").lower(), c.get("ma_day", "").lower()):
                anh.setdefault(k, c["anh"])

    def hinh(x):
        p = PureWindowsPath(x)
        return next((anh[k] for k in (f"{p.parent.name}/{p.name}".lower(), p.name.lower(), p.stem.lower()) if k in anh), None)
    for c in [*d["canh"], *d["bo"]]:
        c["anh"] = next((a for x in c["clip"] if (a := hinh(x))), None)
    return {**d, "hoan_tac": len(_cu(du_an))}


def xep(du_an: Path, thu_tu: list[str]) -> None:
    """Thứ tự mới, đủ mọi cảnh còn giữ. Cảnh không có trong đó là cảnh bị bỏ; cảnh đã bỏ thì đưa lại được."""
    d = tho(du_an)
    if not d:
        raise LoiCanh("Dự án này chưa có danh sách cảnh")
    co = {c["id"]: c for c in [*d["canh"], *d["bo"]]}
    if not isinstance(thu_tu, list) or not thu_tu or len(set(thu_tu)) != len(thu_tu) or not set(thu_tu) <= set(co):
        raise LoiCanh("Phim phải còn ít nhất một cảnh" if not thu_tu else "Danh sách cảnh vừa đổi. Thử lại")
    if thu_tu == [c["id"] for c in d["canh"]]:
        return
    _nho(du_an, d)
    ghi_json(Path(du_an) / F, {"canh": [co[i] for i in thu_tu], "bo": [c for i, c in co.items() if i not in thu_tu], "nguoi_dung": True})


def hoan_tac(du_an: Path) -> None:
    if not (cu := _cu(du_an)):
        raise LoiCanh("Không còn gì để hoàn tác")
    ghi_json(Path(du_an) / F, cu[-1])
    ghi_json(Path(du_an) / CU, cu[:-1])


def sau_luot(du_an: Path, truoc: dict | None, duoc_doi: bool) -> str:
    """Sau khi AI chạy. File hỏng, hoặc AI đổi khi không được phép, thì trả lại bản trước. Trả về điều cần báo."""
    f = Path(du_an) / F
    if not f.exists() and not truoc:
        return ""
    nay = tho(du_an)
    if nay == truoc:
        return ""
    if truoc and (not nay or not duoc_doi):
        ghi_json(f, truoc)
        return "" if nay else "AI viết danh sách cảnh bị lỗi nên Mebo giữ bản trước."
    if not nay:
        return "AI viết danh sách cảnh bị lỗi nên chưa hiện được."
    if truoc:
        nay["nguoi_dung"] = truoc["nguoi_dung"]
        _nho(du_an, truoc)
    ghi_json(f, nay)
    return ""


def cac_phan(du_an: Path) -> list[dict]:
    """Các phần nội dung của phim theo thứ tự, để người dùng chọn nhạc cho từng phần. AI chưa chia thì mỗi cảnh là một phần."""
    ds, ra = (tho(du_an) or {"canh": []})["canh"], {}
    chia = any(c.get("phan") for c in ds)
    for c in ds:
        x = ra.setdefault((c.get("phan") or "Khác") if chia else c["ten"], {"canh": [], "giay": 0})
        x["canh"].append(c["id"])
        x["giay"] = round(x["giay"] + c["giay"], 1)
    return [{"ten": k, **v} for k, v in ra.items()]


def loi_nhan(du_an: Path) -> str:
    if not (d := tho(du_an)):
        return ""
    dau = "Thứ tự cảnh người dùng đã xếp, phải dựng đúng như vậy" if d["nguoi_dung"] else "Thứ tự cảnh đã duyệt"
    return (f"{dau} (canh-phim.json): " + ", ".join(f"{c['id']} {c['ten']}" for c in d["canh"]) + "."
            + (" Người dùng bỏ, không dựng: " + ", ".join(f"{c['id']} {c['ten']}" for c in d["bo"]) + "." if d["bo"] else ""))


def lech(du_an: Path, plan: str) -> list[str]:
    """Bản dựng có theo đúng danh sách cảnh không, tính theo lần đầu mỗi cảnh xuất hiện trên V1."""
    if not (d := tho(du_an)):
        return []
    ten = {_so_canh(c["id"]): c["ten"] for c in [*d["canh"], *d["bo"]]}
    muon, bo, thay = [_so_canh(c["id"]) for c in d["canh"]], {_so_canh(c["id"]) for c in d["bo"]}, []
    for r in _doc(Path(du_an) / DOCS / plan):
        if "V1" in r.get("track", "").upper().split("+"):
            for x in re.findall(r"\bSC0*(\d+)", r.get("note") or "", re.I):
                if int(x) not in thay:
                    thay.append(int(x))
    if not thay:
        return ["Bản dựng không ghi mã cảnh nên chưa đối chiếu được với danh sách cảnh"]
    ra = [f"Thiếu cảnh {ten[n]}" for n in muon if n not in thay] + [f"Vẫn còn cảnh đã bỏ: {ten[n]}" for n in thay if n in bo]
    co = [n for n in thay if n in muon]
    if co != [n for n in muon if n in thay]:
        ra.append("Thứ tự khác danh sách: " + ", ".join(ten[n] for n in co))
    return ra
