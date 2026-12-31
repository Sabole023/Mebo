"""Cài đặt và kiểm tra máy."""
import os
import re
import shutil
import winreg
from pathlib import Path

from .tep import doc_json, ghi_chu, ghi_json

def mac_dinh(san: Path = Path("F:/"), nha: Path | None = None) -> dict:
    """Máy đã có ổ F: với _ThuVien thì dùng tiếp; máy khác thì để trong Videos/Mebo."""
    if (san / "_ThuVien").is_dir():
        return {"goc": san.as_posix(), "thu_vien": (san / "_ThuVien").as_posix()}
    goc = (nha or Path.home()) / "Videos/Mebo"
    tv = goc / "_ThuVien"
    if not (tv / "licenses.csv").exists():
        ghi_chu(tv / "licenses.csv", "file,nguon,tac_gia,link,giay_phep,thuong_mai,ghi_cong,ngay\n")
    return {"goc": goc.as_posix(), "thu_vien": tv.as_posix()}


def _duong_windows() -> str:
    """PATH đang lưu của người dùng; phần mềm vừa cài xong có ở đây trước khi app khác thấy."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return str(winreg.QueryValueEx(k, "Path")[0])
    except OSError:
        return ""


def them_duong(goc: Path, may: str | None = None) -> None:
    """Bản cài đặt có Python riêng: để lệnh python của AI dùng đúng bản đó."""
    kem, co = Path(goc) / "python", os.environ.get("PATH", "").split(os.pathsep)
    dau = [str(kem), str(kem / "Scripts")] if (kem / "python.exe").is_file() else []
    thay = {os.path.normcase(x.rstrip("\\/")) for x in co}
    for x in os.path.expandvars(_duong_windows() if may is None else may).split(os.pathsep):
        if x.strip() and (khoa := os.path.normcase(x.rstrip("\\/"))) not in thay:
            thay.add(khoa)
            co.append(x)
    os.environ["PATH"] = os.pathsep.join([*dau, *co])


def tao_ho_so(skill: Path) -> None:
    """Hồ sơ gu dựng của từng người, không đưa lên GitHub."""
    mau, f = Path(skill) / "ho-so-mau.md", Path(skill) / "ho-so-nguoi-dung.md"
    if mau.exists() and not f.exists():
        shutil.copyfile(mau, f)


BO_CUC = ("rap_phim", "ban_dung")
KHO = {"ban": 2, "v": {"xep": "canh", "nguoc": False, "xem": "vua"}, "a": {"xep": "kieu", "nguoc": False, "xem": "ds"}}
_XEP = {"v": ("canh", "ten", "ngay", "giay", "nhom"), "a": ("kieu", "ten", "ngay", "giay")}
_XEM = {"v": ("ds", "nho", "vua", "lon"), "a": ("ds", "vua")}


def kho_hop_le(d) -> dict | None:
    """Cách sắp xếp và kiểu xem của hai tab trong Phân loại; sai chỗ nào thì None."""
    if not isinstance(d, dict) or not all(isinstance(d.get(t), dict) and d[t].get("xep") in _XEP[t] and d[t].get("xem") in _XEM[t] for t in _XEP):
        return None
    ra = {"ban": 2, **{t: {"xep": d[t]["xep"], "nguoc": bool(d[t].get("nguoc")), "xem": d[t]["xem"]} for t in _XEP}}
    if d.get("ban") != 2 and ra["v"]["xep"] == "ten" and not ra["v"]["nguoc"]:  # mặc định cũ; clip chưa có mã thì vẫn xếp theo tên
        ra["v"]["xep"] = "canh"
    return ra


CHE_DO = ("nhe", "tiet_kiem", "chat_luong")
GOI_GEMINI = ("", "mien_phi", "pro", "ultra")
SAP_DAY = 20  # GB
MUC_XEM = ("tu_dong", "nhe", "vua", "net")


def phim_hop_le(d) -> dict | None:
    """{"bo": tên bộ phím, "rieng": {lệnh: phím người dùng đổi}}"""
    if not isinstance(d, dict) or d.get("bo") not in ("mebo", "capcut", "premiere", "davinci") or not isinstance(d.get("rieng"), dict) or len(d["rieng"]) > 200:
        return None
    if any(not re.fullmatch(r"[a-z0-9_]{1,30}", str(k)) or not isinstance(v, str) or len(v) > 40 for k, v in d["rieng"].items()):
        return None
    return {"bo": d["bo"], "rieng": d["rieng"]}


MAC_DINH = {
    "goc": "",
    "thu_vien": "",
    "skill": str(Path(__file__).resolve().parent.parent / "quy-trinh/skills/dung-video"),
    "claude": "",  # để trống: tự tìm
    "ffmpeg": "ffmpeg",
    "python": "python",
    "bo_may": "claude",  # hoặc antigravity
    "agy": "",
    "agy_nhe": "",
    "agy_nang": "",
    "che_do": "tiet_kiem",  # Cân bằng; hoặc nhe, chat_luong
    "goi_gemini": "",  # mien_phi, pro, ultra; để trống là không rõ
    "da_thiet_lap": False,  # đã trả lời màn thiết lập lần đầu
    "bo_cuc": "rap_phim",  # hoặc ban_dung: cách bày màn xem phim
    "ban_cuoi": "nhanh",  # nén bản cuối bằng card NVIDIA nếu có; ky: bằng CPU, chậm hơn, hình nhỉnh hơn một chút
    "kho": KHO,  # cách xem tab Phân loại
    "phim": {"bo": "mebo", "rieng": {}},  # phím tắt của màn Tự chỉnh
    "muc_xem": "tu_dong",  # độ nét lúc xem trong màn Tự chỉnh
    "ngoai": [],  # dự án người dùng lưu ra ngoài folder gốc
}


def doc(path: Path) -> dict:
    path = Path(path)
    try:
        d = doc_json(path, {})
        if not isinstance(d, dict):
            raise ValueError
    except ValueError:
        os.replace(path, path.with_name(path.name + ".hong"))
        d = {}
    d = {**MAC_DINH, **{k: v for k, v in d.items() if k in MAC_DINH}}
    d["ngoai"] = [str(x) for x in d["ngoai"]] if isinstance(d["ngoai"], list) else []
    d["kho"] = kho_hop_le(d["kho"]) or KHO
    d["phim"] = phim_hop_le(d["phim"]) or MAC_DINH["phim"]
    if d["muc_xem"] not in MUC_XEM:
        d["muc_xem"] = "tu_dong"
    if d["goi_gemini"] not in GOI_GEMINI:
        d["goi_gemini"] = ""
    if d["bo_cuc"] not in BO_CUC:
        d["bo_cuc"] = MAC_DINH["bo_cuc"]
    if not d["goc"] or not d["thu_vien"]:
        d = {**d, **{k: v for k, v in mac_dinh().items() if not d[k]}}
    return d


def ghi(path: Path, d: dict) -> None:
    ghi_json(path, d)


def tim_lenh(ten: str) -> str | None:
    """Trong PATH lúc Mebo mở, rồi PATH Windows đang lưu: phần mềm cài khi Mebo đang mở chỉ có ở chỗ sau."""
    return shutil.which(ten) or shutil.which(ten, path=os.path.expandvars(_duong_windows()) or os.devnull)


def chay_duoc(p: str | None) -> bool:
    return bool(p and shutil.which(p))


def tim_claude(local: Path | None = None) -> str | None:
    """Bản cài riêng trong PATH, nếu không thì bản mới nhất đi kèm app Claude desktop."""
    if local is None and (p := tim_lenh("claude")):
        return p
    if local is None and (moi := Path.home() / ".local/bin/claude.exe").is_file():  # vừa cài, app chưa thấy PATH mới
        return str(moi)
    local = Path(local or os.environ["LOCALAPPDATA"])
    ban = [p for p in local.glob("Claude-Data/claude_*/claude-code/*/*/claude.exe")
           if re.fullmatch(r"\d+(\.\d+)*", p.parts[-3])]
    return str(max(ban, key=lambda p: tuple(map(int, p.parts[-3].split("."))))) if ban else None


def duong_claude(d: dict) -> str | None:
    p = d.get("claude")
    return p if chay_duoc(p) else tim_claude() or p  # đường dẫn cũ không được che mất bản vừa cài


def kiem_tra(d: dict) -> list[dict]:
    def lenh(ten, x):
        p = shutil.which(x) if x else None
        return {"ten": ten, "dat": bool(p), "chi_tiet": p or f"Không tìm thấy {x or ten}"}

    def folder(ten, x, can):
        ok = (Path(x) / can).exists()
        return {"ten": ten, "dat": ok, "chi_tiet": x if ok else f"Thiếu {can} trong {x}"}

    return [
        lenh("FFmpeg", d["ffmpeg"]),
        lenh("Python", d["python"]),
        folder("Quy trình dựng", d["skill"], "SKILL.md"),
        folder("Thư viện", d["thu_vien"], "licenses.csv"),
        folder("Ổ gốc dự án", d["goc"], "."),
        *_cho_trong(d["goc"]),
    ]


def _cho_trong(goc: str) -> list[dict]:
    try:
        con = shutil.disk_usage(goc).free // 10**9
    except OSError:  # không thấy folder thì dòng trên đã báo
        return []
    return [{"ten": "Chỗ trống cho dự án", "dat": con >= SAP_DAY, "chi_tiet": f"Còn {con} GB" + ("" if con >= SAP_DAY else ". Dọn bớt, hoặc đổi Folder dự án sang ổ khác")}]
