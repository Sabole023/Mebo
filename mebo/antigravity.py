"""Gọi Antigravity CLI (agy) nguyên bản ở chế độ headless. Viết theo tài liệu
https://antigravity.google/docs/cli/headless/ và đã chạy thật
trên bản 1.6.4 ngày 28/12/2026 với sáu clip giả: đọc nhanh, G1, G2, chat. G3 mới chạy dở vì hết hạn mức thử.
CHƯA chạy trọn G3 đến G5, CHƯA thử với Gemini API key."""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from . import khotang
from .caidat import chay_duoc, tim_lenh
from .claude_code import _AN, NANG

TEN, GOI, LENH, O = "Antigravity CLI", "Antigravity", "agy.exe", "agy"
TAI = "https://antigravity.google/docs/getting-started/?tab=cli"
LENH_CAI = "irm https://antigravity.google/cli/install.ps1 | iex"  # chép nguyên từ trang trên, tab Windows (PowerShell)
CAI_DAT = Path.home() / ".gemini/antigravity-cli/settings.json"
# Trên Windows agy so khớp cả dòng lệnh. Mẫu này nhận mọi tham số nhưng không nhận ; | & > $ ` ngoài dấu nháy, nên không nối thêm được lệnh khác.
_THAM_SO = r"""( ([^;|&$`"'<>\r\n]|"[^"`$\r\n]*"|'[^'\r\n]*')*)?"""
QUYEN = tuple(f"command(regex:{x}{_THAM_SO})" for x in ("python", "ffmpeg", "ffprobe"))
QUY_TRINH = "Project/Docs/quy-trinh"
LAM_TIEP_KHI_CHAN = 3  # chạy ngầm mà bị chặn một lệnh thì agy kết thúc luôn cả lượt, nên phải mở lại hội thoại


def duong(cd: dict) -> str | None:
    p = cd.get("agy")
    if chay_duoc(p) and not _la_app(p):  # đường dẫn cũ, hoặc chỉ nhầm vào app, không được che mất bản vừa cài
        return p
    if x := tim_lenh("agy"):
        return x
    return str(_mac_dinh()) if _mac_dinh().is_file() else None if _la_app(p or "") else p or None


def _mac_dinh() -> Path:
    """Chỗ trình cài của Google đặt file; nó không phải lúc nào cũng thêm vào PATH."""
    return Path(os.environ.get("LOCALAPPDATA", "")) / "agy/bin/agy.exe"


def _la_app(p: str) -> bool:
    return Path(p).stem.lower() == "antigravity"


def tim(cd: dict) -> dict:
    """Chỉ nhìn file nên trả lời ngay. app: máy có app Antigravity, thứ hay bị nhầm với CLI."""
    p, goc = duong(cd), os.environ.get("LOCALAPPDATA", "")
    return {"co": p if chay_duoc(p) else None, "app": (Path(goc) / "Programs/antigravity/Antigravity.exe").is_file(), "noi": [str(_mac_dinh()), "PATH của Windows"]}


def _hoi(cd: dict, *ts: str) -> str:
    """Hỏi agy những điều không tốn hạn mức."""
    try:
        r = subprocess.run([duong(cd) or "agy", *ts], capture_output=True, timeout=20, stdin=subprocess.DEVNULL, creationflags=_AN)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


_nho: dict[str, tuple[float, list[str]]] = {}


def cac_model(cd: dict) -> list[str]:
    """Model tài khoản này dùng được. Hỏi không được thì một phút sau mới hỏi lại."""
    k = duong(cd) or "agy"
    luc, ds = _nho.get(k, (0, []))
    if not ds and (not luc or time.monotonic() - luc > 60):
        ds = re.findall(r"^([\w.-]+)\t", _hoi(cd, "models"), re.M)
        _nho[k] = (time.monotonic(), ds)
    return ds


def _chon_model(cd: dict, nang: bool) -> str | None:
    """Người dùng đặt thì theo họ; không thì Helium vừa cho việc nhẹ, Helium cao cho dựng và màu. Tài khoản không có thì agy tự chọn."""
    if m := cd.get("agy_nang" if nang else "agy_nhe"):
        return m
    return next((m for m in cac_model(cd) if m.endswith("helium-high" if nang else "helium-medium")), None)


def model(cd: dict, tu: str, den: str) -> str | None:
    return _chon_model(cd, any(tu <= g <= den for g in NANG) and cd.get("che_do") != "nhe" or cd.get("che_do") == "chat_luong")


def doc_han(d) -> dict:
    """Phần đã dùng của hạn mức Gemini, cùng dạng với Claude. Dữ liệu lạ thì coi như không biết."""
    ra = {}
    try:
        for g in d["command"]["data"]["groups"]:
            if "gemini" not in g["name"].lower():
                continue
            for b in g["buckets"]:
                k = "seven_day" if "week" in b["window"] else "five_hour"
                dung = round(1 - float(b["remaining_fraction"]), 4)
                if k not in ra or dung > ra[k]["utilization"]:
                    ra[k] = {"utilization": dung, "resets_at": b.get("reset_time")}
    except (KeyError, TypeError, ValueError, AttributeError):
        return {}
    return ra


def goi(cd: dict) -> str:
    """Google không cho biết gói, nên người dùng tự chọn ở màn thiết lập."""
    return cd.get("goi_gemini") or ""


def han_muc(cd: dict) -> dict:
    try:
        return doc_han(json.loads(_hoi(cd, "usage", "--json")))
    except ValueError:
        return {}


def doan_loi(chu: str, han: dict) -> str | None:
    """Tài liệu không nêu mã lỗi, nên nhìn cả câu báo lẫn hạn mức còn lại."""
    if any(x.get("utilization", 0) >= .995 for x in han.values()) or re.search(r"quota|rate.?limit|(weekly|usage|5.hour) limit|resource.?exhausted|\b429\b", chu, re.I):
        return "het_han_muc"
    return "chua_dang_nhap" if re.search(r"authenticat|not (signed|logged) in|sign in|log in|unauthori[sz]ed", chu, re.I) else None


def quyen_mot_lan() -> str:
    """Quyền chỉ cho lần chạy này, không ghi vào máy. Giữ mọi điều người dùng đã cho hoặc đã cấm."""
    try:
        co = json.loads(CAI_DAT.read_text(encoding="utf-8-sig")).get("permissions")
    except (OSError, ValueError, AttributeError):
        co = None
    co = co if isinstance(co, dict) else {}
    allow = co["allow"] if isinstance(co.get("allow"), list) else []
    return json.dumps({"permissions": {**co, "allow": [*(q for q in allow if q not in QUYEN), *QUYEN]}}, ensure_ascii=False)


def lenh(cd: dict, phien: str | None, quy_uoc: Path, model: str | None = None) -> list[str]:
    # accept-edits: được ghi file trong folder dự án; lệnh ngoài QUYEN và file ngoài dự án vẫn bị chặn
    l = [duong(cd) or "agy", "--mode", "accept-edits", "--input-format", "stream-json", "--output-format", "stream-json", "--settings", quyen_mot_lan()]
    return l + (["--model", model] if model else []) + (["--conversation", phien] if phien else [])


def model_nhe(cd: dict) -> str | None:
    return _chon_model(cd, cd.get("che_do") == "chat_luong")


def model_soat(cd: dict) -> str | None:
    return _chon_model(cd, True)


DAU_NHE = "Trả lời ngay, không lập kế hoạch, không ghi file, không chạy lệnh.\n"


def lenh_nhe(cd: dict) -> list[str]:
    return _chi_doc(cd, model_nhe(cd))


def lenh_soat(cd: dict) -> list[str]:
    return _chi_doc(cd, model_soat(cd))


def _chi_doc(cd: dict, m: str | None) -> list[str]:
    """plan: chỉ đọc, không ghi file."""
    return [duong(cd) or "agy", "--mode", "plan", "--input-format", "stream-json", "--output-format", "stream-json"] + (["--model", m] if m else [])


def vao(nhan: str) -> bytes:
    return (json.dumps({"event": "user", "message": {"content": nhan}}, ensure_ascii=False) + "\n").encode("utf-8")


PHIEN_LON = 60_000


def gon(cd: dict) -> bool:
    """Tiết kiệm token: Mebo lọc sẵn quy trình và kho tàng. Kho tàng riêng khác bản đi kèm thì để AI tự đọc đủ."""
    return cd.get("che_do") != "chat_luong" and not khotang.thieu(cd["skill"])


def mo_dau(cd: dict) -> str:
    dau = ("Làm đúng bản Hướng dẫn cho lượt này trong lời giao; mọi quy trình và kho tàng bắt buộc đã nằm trong đó. " if gon(cd) else
           f"Đọc trọn {QUY_TRINH}/quy-uoc-app.md rồi {QUY_TRINH}/SKILL.md và làm đúng cả hai. ")
    return (dau + f"Trong đó, ${{CLAUDE_SKILL_DIR}} là {QUY_TRINH}, mọi đường dẫn quy-trinh/, kho-tang/, scripts/ tính từ đó; "
            "công cụ Read, Glob, Grep, PowerShell, WebSearch là công cụ đọc file, tìm file, chạy lệnh và tìm web của bạn. Read cũng mở được ảnh. "
            "Khác với quy ước: chỉ lệnh python, ffmpeg, ffprobe được phép, Get-ChildItem KHÔNG được phép. Một lệnh bị chặn là cả lượt dừng. "
            "Công cụ đọc, tìm và ghi file chỉ dùng trong folder dự án; source và thư viện nằm ngoài thì xem bằng vedit.py hoặc ffprobe. Không có skill Auto Editor và Superpowers thì bỏ qua. "
            "Hạn mức có hạn: mỗi file chỉ đọc một lần, chỉ mở file quy trình và kho tàng của giai đoạn đang làm, xem nhiều ảnh thì mở cùng lúc. "
            "Tìm nhạc: link trong kết quả tìm kiếm là link chuyển hướng của Google, cứ chép nguyên vào `link`, app tự đổi ra trang thật. ")


def chuan_bi(cd: dict, du_an: Path, quy_uoc: Path) -> None:
    """Chép quy trình vào dự án: agy đọc file ngoài folder đang mở thì phải hỏi, mà chạy ngầm thì không ai trả lời."""
    dich = Path(du_an) / QUY_TRINH
    shutil.copytree(cd["skill"], dich, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "test_*", "NHAT-KY.md"))
    shutil.copy2(quy_uoc, dich / "quy-uoc-app.md")


def _cong_cu(ten: str | None, ts: dict) -> dict:
    """Tên công cụ của Gemini về tên app đã biết, để nhật ký và thanh tiến độ hiểu được."""
    t = (ten or "").lower()
    if ts.get("CommandLine"):
        return {"name": "PowerShell", "input": {"command": ts["CommandLine"]}}
    if t == "search_web":
        return {"name": "WebSearch", "input": {"query": str(ts.get("query") or "")}}
    f = next((v for k, v in ts.items() if isinstance(v, str) and k.lower() in ("path", "file_path", "filepath", "absolutepath", "targetfile")), None)
    loai = next((n for n, tu in (("Read", ("read_file", "view_file")), ("Write", ("write", "create")), ("Edit", ("edit", "replace"))) if any(x in t for x in tu)), None)
    return {"name": loai, "input": {"file_path": f}} if loai and f else {"name": ten or "Dùng công cụ", "input": {}}


class Dich:
    """Đổi sự kiện của agy về dạng của Claude Code."""

    def __init__(self):
        self._chu, self._chan = {}, []

    def __call__(self, d: dict) -> list[dict]:
        loai = d.get("event")
        p = d.get(loai) if isinstance(d.get(loai), dict) else {}
        ss = {"session_id": d.get("conversation_id") or p.get("conversation_id") or None}
        if loai == "init":
            return [{"type": "system", "subtype": "init", **ss}]
        if loai == "result":
            loi = p.get("status") != "SUCCESS"
            return [{"type": "result", "is_error": loi, "result": p.get("response") or p.get("error") or str(p.get("status") or ""),
                     "permission_denials": self._chan, **ss}]
        if loai != "step_update":
            return []
        i, xong = p.get("step_index"), p.get("state") in ("DONE", "ERROR")
        if p.get("text_delta"):
            self._chu[i] = self._chu.get(i, "") + p["text_delta"]
        if not xong:
            return []
        khoi = []
        if p.get("step_type") == "tool":
            t = p.get("tool_info") or {}
            ts = t.get("parameters") or {}
            if "permission check failed" in str((t.get("error") or {}).get("message")):
                self._chan.append({"tool_name": p.get("tool_name"), "tool_input": ts})
            khoi.append({"type": "tool_use", **_cong_cu(p.get("tool_name"), ts)})
        elif chu := self._chu.pop(i, ""):
            khoi.append({"type": "text", "text": chu})
        u = p.get("usage")
        if not khoi and not u:
            return []
        m = {"id": f"buoc-{i}", "content": khoi}
        if u:
            m["usage"] = {"input_tokens": u.get("input_tokens") or 0,
                          "cache_read_input_tokens": u.get("cache_read_tokens") or 0, "output_tokens": u.get("output_tokens") or 0}
        return [{"type": "assistant", "message": m, **ss}]


dich = Dich


def lenh_dang_nhap(cd: dict) -> list[str] | None:
    """Trình đăng nhập của chính Google: agy tự mở trình duyệt và tự giữ phiên, Mebo không thấy tài khoản hay mật khẩu."""
    p = duong(cd)
    return [p, "login"] if p else None


def lenh_dang_xuat(cd: dict) -> list[str] | None:
    p = duong(cd)
    return [p, "logout"] if p else None


def da_dang_nhap(cd: dict) -> bool:
    try:
        r = subprocess.run([duong(cd) or "agy", "login", "--status"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=60, stdin=subprocess.DEVNULL, creationflags=_AN)
    except (OSError, subprocess.TimeoutExpired):  # lần chạy đầu Windows quét file mới nên có thể rất lâu; lần hỏi sau sẽ nhanh
        return False
    return r.returncode == 0 or bool(han_muc(cd))  # dùng API key thì không có phiên Google


def kiem(cd: dict) -> list[dict]:
    p = tim(cd)["co"]
    kq = [{"ten": TEN, "dat": bool(p), "viec": "tai", "link": TAI, "lenh": LENH_CAI, "chi_tiet": p or "Chưa cài trên máy này"}]
    if p:
        co = da_dang_nhap(cd)
        kq.append({"ten": "Đăng nhập Google", "dat": co, "viec": "dang_nhap",
                   "chi_tiet": "Đã sẵn sàng. Mebo tự cho phép python, ffmpeg, ffprobe theo từng lần chạy" if co else "Chưa đăng nhập"})
    return kq
