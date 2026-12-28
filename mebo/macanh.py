"""Mã cảnh theo kịch bản. AI chỉ ghi mã gốc của cảnh; hậu tố cho các bản quay lặp do app tính, nên không bao giờ trùng tên."""
import re
import unicodedata
from pathlib import Path, PureWindowsPath

from .tep import doc_json, ghi_json
from .trangthai import APP

CANH, CHOT = f"{APP}/canh-kich-ban.json", f"{APP}/ma-chot.json"
_CAM = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
_DANH_RIENG = re.compile(r"(CON|PRN|AUX|NUL|COM\d|LPT\d)(\..*)?")  # tên Windows không cho đặt


def chuan(x) -> str:
    """'a 7' và 'Cảnh A7' là A7."""
    s = unicodedata.normalize("NFC", str(x or "")).strip()
    s = re.sub(r"^(cảnh|canh|scene|shot)\s*[:.#-]?\s*(?=[a-zđ]?\d)", "", s, flags=re.I)
    s = _CAM.sub("-", re.sub(r"\s+", "", s).upper())[:16].strip(".-")
    return "C-" + s if _DANH_RIENG.fullmatch(s) else s


def khoa(ma: str) -> list:
    """A5 trước A10, A7 trước A7B."""
    return [(1, int(x), "") if x.isdigit() else (0, 0, x) for x in re.findall(r"\d+|\D+", ma)]


def kich_ban(du_an: Path) -> list[dict]:
    """Danh sách cảnh AI đọc từ kịch bản, đúng thứ tự; hỏng thì trống."""
    try:
        d = doc_json(Path(du_an) / CANH, [])
    except ValueError:
        return []
    ra, co = [], set()
    for c in (d.get("canh") if isinstance(d, dict) else d) or []:
        if isinstance(c, dict) and (ma := chuan(c.get("ma"))) and ma not in co:
            co.add(ma)
            ra.append({"ma": ma, "ten": str(c.get("ten") or "").strip()[:80]})
    return ra


def _noi(ds) -> str:
    """Kịch bản đã dùng 5.1 làm mã cảnh thì hậu tố bản quay phải khác đi."""
    return "-" if any(re.search(r"\.\d+$", ma) for ma in ds) else "."


def tach(x: str, ds: list[str]) -> tuple[str, int | None]:
    """Người dùng gõ 'A5.2': cảnh A5, đứng ở bản quay số 2."""
    ma = chuan(x)
    m = re.fullmatch(r"(.+)" + re.escape(_noi(ds)) + r"(\d{1,3})", ma)
    return (m[1], int(m[2])) if m and ma not in ds else (ma, None)


def xep_canh(kb: list[dict], dung: set[str]) -> list[dict]:
    """Thứ tự kịch bản; mã kịch bản không có thì xếp cạnh mã gần nhất."""
    ra = [dict(c) for c in kb]
    for ma in sorted(dung - {c["ma"] for c in kb}, key=khoa):
        dau = khoa(ma)[0]
        truoc = [i for i, c in enumerate(ra) if khoa(c["ma"])[0][0] == dau[0] and (dau[0] or khoa(c["ma"])[0] == dau) and khoa(c["ma"]) < khoa(ma)]
        ra.insert(truoc[-1] + 1 if truoc else len(ra), {"ma": ma, "ten": ""})
    return ra


def dat_ten(clip: list[dict], kb: list[dict]) -> dict[str, str]:
    """{id: mã đầy đủ}. Quay sớm nhất giữ mã gốc; người dùng chỉ định chỗ thì theo họ."""
    noi, nhom, ra = _noi([c["ma"] for c in kb] + [c["ma"] for c in clip]), {}, {}
    da = {PureWindowsPath(c["file"]).stem.upper() for c in clip if not c["ma"]}  # file ngoài kịch bản vẫn giữ tên cũ
    da |= {c["ma"] for c in clip if c["ma"]}
    for c in clip:
        if c["ma"]:
            nhom.setdefault(c["ma"], []).append(c)
    for ma, ds in nhom.items():
        ds.sort(key=lambda c: (not c.get("ngay"), c.get("ngay") or "", khoa(c["file"].lower()), c["id"]))
        xep = [c for c in ds if c.get("so") is None]
        for c in sorted((c for c in ds if c.get("so") is not None), key=lambda c: (c["so"], -c.get("luc", 0))):
            xep.insert(c["so"], c)
        i = 0
        for k, c in enumerate(xep):
            if k:
                i += 1
                while f"{ma}{noi}{i}" in da:
                    i += 1
            ra[c["id"]] = ma if not k else f"{ma}{noi}{i}"
            da.add(ra[c["id"]])
    return ra


def chot(du_an: Path) -> dict:
    """Mã đã thành tên file lúc chuyển source; từ đó không đổi nữa dù AI viết lại bảng."""
    try:
        d = doc_json(Path(du_an) / CHOT, {})
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def ghi_chot(du_an: Path, d: dict | None) -> None:
    if d is None:
        (Path(du_an) / CHOT).unlink(missing_ok=True)
    else:
        ghi_json(Path(du_an) / CHOT, d)
