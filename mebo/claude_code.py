"""Gọi Claude Code chạy ngầm. Phần duy nhất biết cách gọi Claude."""
import json
import os
import re
import shutil
import subprocess
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import nhom
from .caidat import chay_duoc, duong_claude

# Đủ cho quy trình, chốt sau lượt thử ngày 27/12/2026. Cho chạy python là quyền rộng,
# nên source còn được kiểm dấu vân tay trước và sau mỗi lượt (dieuphoi.py).
TEN, GOI, LENH, O = "Claude Code", "Claude", "claude.exe", "claude"
TAI = "https://code.claude.com/docs/en/setup"
LENH_CAI = "irm https://claude.ai/install.ps1 | iex"  # chép nguyên từ trang trên, tab Windows PowerShell
CONG_CU = "Skill,Read,Glob,Grep,Edit,Write,PowerShell,WebSearch"
QUYEN = ["Skill", "Read", "Glob", "Grep", "WebSearch", "Edit(./**)", "PowerShell(python *)",
         "PowerShell(ffmpeg *)", "PowerShell(ffprobe *)", "PowerShell(Get-ChildItem *)"]
PLUGIN = ("auto-editor-31130", "superpowers")
NANG = ("G3", "G4")  # dựng và màu cần model mạnh nhất
_AN = subprocess.CREATE_NO_WINDOW


def _plugin() -> list[str]:
    tim = {}
    ds = Path(os.environ["LOCALAPPDATA"]).glob("Claude-Data/claude_*/rpm/*/*/plugin_*/.claude-plugin/plugin.json")
    for p in sorted(ds, key=lambda p: p.stat().st_mtime):
        try:
            ten = json.loads(p.read_text(encoding="utf-8-sig"))["name"]
        except (ValueError, KeyError, OSError):
            continue
        if ten in PLUGIN:
            tim[ten] = str(p.parent.parent)
    return list(tim.values())


def _goi_kem(cd: dict) -> Path | None:
    """Quy trình đi kèm Mebo nằm trong một plugin; quy trình riêng của người dùng thì không."""
    g = Path(cd["skill"]).parent.parent
    return g if (g / ".claude-plugin/plugin.json").exists() else None


def ten_skill(cd: dict) -> str:
    return "/mebo:dung-video" if _goi_kem(cd) else "/dung-video"


def _co_luat_rieng() -> bool:
    """Người dùng có quy tắc quyền hoặc hook riêng thì phải nạp, dù tốn thêm token."""
    f = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "settings.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8-sig"))
        return bool(d.get("permissions") or d.get("hooks"))
    except FileNotFoundError:
        return False
    except (ValueError, OSError, AttributeError):
        return True


def model(cd: dict, tu: str, den: str) -> str:
    """Model cho một lượt làm từ giai đoạn `tu` đến hết `den`, chọn theo phần nặng nhất."""
    nang = any(tu <= g <= den for g in NANG) and cd.get("che_do") != "nhe"
    return "opus" if nang or cd.get("che_do") == "chat_luong" else "sonnet"


_nho_muc: dict[tuple, bool] = {}


def co_muc(cd: dict) -> bool:
    """Claude Code trên máy đã có lựa chọn mức suy nghĩ chưa. Hỏi `--help` nên không tốn hạn mức; mỗi bản chỉ hỏi một lần."""
    try:
        p = shutil.which(duong_claude(cd) or "")
        khoa = (p, Path(p).stat().st_mtime_ns) if p else None
        if khoa and khoa not in _nho_muc:
            _nho_muc[khoa] = b"--effort" in subprocess.run([p, "--help"], capture_output=True, timeout=30, stdin=subprocess.DEVNULL, creationflags=_AN).stdout
        return bool(khoa and _nho_muc[khoa])
    except (OSError, subprocess.TimeoutExpired):
        return False


def muc(cd: dict) -> str | None:
    """Mức suy nghĩ. None là để mặc định của Claude Code, như chế độ tiết kiệm vẫn chạy."""
    return "high" if cd.get("che_do") == "chat_luong" and co_muc(cd) else None


def moi_truong(cd: dict) -> dict:
    """Chất lượng cao nhất: tài khoản không dùng được Opus thì dừng và báo, không tự xuống model yếu hơn."""
    return {"CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK": "1"} if cd.get("che_do") == "chat_luong" else {}


def lenh(cd: dict, session_id: str | None, quy_uoc: Path, model: str | None = None, muc: str | None = None) -> list[str]:
    l = [duong_claude(cd) or "claude", "-p", "--output-format", "stream-json", "--verbose",
         "--permission-mode", "dontAsk", "--strict-mcp-config", "--tools", CONG_CU,
         "--append-system-prompt-file", str(quy_uoc), "--add-dir", str(cd["skill"])]
    if g := _goi_kem(cd):
        l += ["--plugin-dir", str(g)]
        if not _co_luat_rieng():  # khỏi nạp mọi skill của tài khoản: bớt khoảng 5.000 token mỗi phiên
            l += ["--setting-sources", "project"]
    for p in _plugin():
        l += ["--plugin-dir", p]
    l += ["--allowedTools", ",".join(QUYEN)]
    return l + (["--model", model] if model else []) + (["--effort", muc] if muc else []) + (["--resume", session_id] if session_id else [])


def model_nhe(cd: dict) -> str:
    return "sonnet" if cd.get("che_do") == "chat_luong" else "haiku"


def lenh_nhe(cd: dict) -> list[str]:
    """Bước đọc nhanh."""
    return _chi_doc("Bạn giúp chuẩn bị dựng video. Chỉ đọc những file được chỉ ra, rồi trả lời đúng mẫu được yêu cầu.", model_nhe(cd), muc(cd) and "medium", cd)


def model_soat(cd: dict) -> str:
    return "opus"


def lenh_soat(cd: dict) -> list[str]:
    """Soát phim: một phiên mới, không biết gì về người đã dựng."""
    return _chi_doc("Bạn là người soát phim độc lập. Chỉ đọc những file được chỉ ra, rồi trả lời đúng mẫu được yêu cầu.", model_soat(cd), muc(cd), cd)


def _chi_doc(vai: str, model: str, muc: str | None, cd: dict) -> list[str]:
    """Chỉ được đọc trong folder đang mở, không có công cụ ghi file hay chạy lệnh."""
    l = [duong_claude(cd) or "claude", "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "dontAsk", "--strict-mcp-config",
         "--tools", "Read", "--allowedTools", "Read(./**)", "--system-prompt", vai,
         "--model", model, *(["--effort", muc] if muc else [])]
    return l if _co_luat_rieng() else l + ["--setting-sources", "project"]


def vao(nhan: str) -> bytes:
    return nhan.encode("utf-8")


def dich():
    return lambda d: [d]


PHIEN_LON = 120_000  # token: mở phiên mới ở bước dựng cũng đã cần gần 100.000


def mo_dau(cd: dict) -> str:
    return ten_skill(cd) + " "


def chuan_bi(cd: dict, du_an: Path, quy_uoc: Path) -> None:
    pass


def lenh_dang_nhap(cd: dict) -> list[str] | None:
    """Mở chính Claude Code: người dùng tự chọn loại tài khoản trong đó, Mebo không thấy và không giữ gì."""
    p = duong_claude(cd)
    return [p] if p else None


def lenh_dang_xuat(cd: dict) -> list[str] | None:
    p = duong_claude(cd)
    return [p, "auth", "logout"] if p else None


def tim(cd: dict) -> dict:
    p = duong_claude(cd)
    return {"co": p if chay_duoc(p) else None, "app": False, "noi": [str(Path.home() / ".local/bin/claude.exe"), "PATH của Windows"]}


_nho_goi: dict[str, tuple[float, str]] = {}


def _doc_goi(ra: bytes) -> str:
    """Chỉ lấy tên gói; email và tên tổ chức nằm cùng chỗ nhưng bỏ hết. API key thì trả "api"."""
    try:
        d = json.loads(ra.decode("utf-8", "replace"))
        if not d.get("loggedIn"):
            return ""
        g = str(d.get("subscriptionType") or "").lower()
        return g if re.fullmatch(r"[a-z_]{2,20}", g) else "" if d.get("authMethod") == "claude.ai" else "api"
    except (ValueError, AttributeError):
        return ""


def goi(cd: dict) -> str:
    """Tên gói đã biết từ lần kiểm đăng nhập gần nhất, không hỏi lại nên trả lời ngay."""
    return _nho_goi.get(duong_claude(cd) or "", (0, ""))[1]


def hoi_goi(cd: dict) -> str:
    kiem(cd)
    return goi(cd)


def kiem(cd: dict) -> list[dict]:
    c = duong_claude(cd)
    p = shutil.which(c) if c else None
    kq = [{"ten": TEN, "dat": bool(p), "viec": "tai", "link": TAI, "lenh": LENH_CAI, "chi_tiet": p or "Chưa cài. Xem code.claude.com/docs"}]
    if p and cd.get("che_do") == "chat_luong" and not co_muc(cd):
        kq[0]["chi_tiet"] += ". Bản này đã cũ nên AI chưa nghĩ kỹ hơn được. Gõ claude update trong PowerShell để cập nhật"
    if p:
        try:
            ra = subprocess.run([p, "auth", "status"], capture_output=True, timeout=30, creationflags=_AN).stdout
        except (OSError, subprocess.TimeoutExpired):
            ra = b""
        co = b'"loggedIn": true' in ra or b'"loggedIn":true' in ra
        _nho_goi[c] = (time.time(), _doc_goi(ra))
        kq.append({"ten": "Đăng nhập Claude", "dat": co, "viec": "dang_nhap", "chi_tiet": "Đã sẵn sàng" if co else "Chưa có. Đặt biến môi trường ANTHROPIC_API_KEY, hoặc mở claude trong terminal rồi làm theo hướng dẫn"})
    return kq


@dataclass
class KetQua:
    ma: int
    session_id: str | None = None
    loi: str | None = None  # chua_dang_nhap | het_han_muc | bi_dung | khong_mo_duoc | mat_phien | khac
    van_ban: str = ""
    bi_tu_choi: list = field(default_factory=list)
    han_muc: dict = field(default_factory=dict)


class Luot:
    """Một lượt chạy. Lời nhắn đi qua stdin nên dấu, ngoặc và xuống dòng còn nguyên."""

    def __init__(self, lenh: list[str], du_an: Path, loi_nhan: str, khi_co_su_kien: Callable[[dict], None],
                 vao=vao, dich=dich, moi_truong: dict | None = None):
        self._moi_truong = {**os.environ, **moi_truong} if moi_truong else None
        self._lenh, self._du_an, self._nhan, self._bao = lenh, du_an, loi_nhan, khi_co_su_kien
        self._vao, self._dich = vao, dich()
        self._p, self._bi_dung, self._loi_mo = None, False, ""
        self._phien, self._cuoi, self._han_muc, self._tu_choi = None, None, {}, False
        self._err = deque(maxlen=20)
        self._luong = []

    def bat_dau(self) -> None:
        try:
            self._p = subprocess.Popen(self._lenh, cwd=self._du_an, env=self._moi_truong, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE, creationflags=_AN)
            self._nhom = nhom.ganh(self._p)
        except OSError as e:
            self._loi_mo = str(e)
            return
        for ham in (self._doc_ra, self._doc_loi):
            t = threading.Thread(target=ham, daemon=True)
            t.start()
            self._luong.append(t)
        try:
            self._p.stdin.write(self._vao(self._nhan))
            self._p.stdin.close()
        except OSError:
            pass  # chương trình thoát sớm; lỗi thật nằm ở kết quả

    def _doc_loi(self):
        for b in self._p.stderr:
            self._err.append(b.decode("utf-8", "replace").strip())

    def _doc_ra(self):
        for b in self._p.stdout:
            try:
                d = json.loads(b.decode("utf-8", "replace"))
            except ValueError:
                continue
            for x in self._dich(d) if isinstance(d, dict) else ():
                self._nhan_su_kien(x)

    def _nhan_su_kien(self, d: dict) -> None:
        self._phien = d.get("session_id") or self._phien
        if d.get("type") == "rate_limit_event":
            i = d.get("rate_limit_info") or {}
            self._han_muc = i.get("unifiedWindows") or self._han_muc
            self._tu_choi = i.get("status") == "rejected"
        elif d.get("type") == "result":
            self._cuoi = d
        try:
            self._bao(d)
        except Exception:  # giao diện lỗi không được làm hỏng lượt chạy
            pass

    def dung(self) -> None:
        if self._p and self._p.poll() is None:
            self._bi_dung = True
            nhom.tat(self._nhom)

    def cho(self) -> KetQua:
        if not self._p:
            return KetQua(-1, loi="khong_mo_duoc", van_ban=self._loi_mo)
        ma = self._p.wait()
        nhom.dong(self._nhom)
        for t in self._luong:
            t.join(5)
        for ong in (self._p.stdout, self._p.stderr):
            ong.close()
        c = self._cuoi or {}
        chu = str(c.get("result") or "") or "\n".join(self._err)
        if self._bi_dung:
            loi = "bi_dung"
        elif c and not c.get("is_error"):
            loi = None
        elif c.get("startup_failure_reason") == "resume_target_not_found":
            loi = "mat_phien"
        elif c.get("api_error") == "no_credential":
            loi = "chua_dang_nhap"
        elif self._tu_choi:
            loi = "het_han_muc"
        else:
            loi = "khac"
        return KetQua(ma, self._phien, loi, chu, c.get("permission_denials") or [], self._han_muc)


def mo_ta(d: dict) -> str | None:
    """Một dòng nhật ký dễ đọc cho người dùng; None nếu không đáng hiện."""
    if d.get("type") != "assistant":
        return None
    dong = []
    for c in (d.get("message") or {}).get("content") or []:
        if c.get("type") == "text" and c.get("text", "").strip():
            dong.append(c["text"].strip())
        elif c.get("type") == "tool_use":
            i, t = c.get("input") or {}, c.get("name")
            ten = Path(str(i.get("file_path") or "")).name
            dong.append({"Read": f"Đọc {ten}", "Write": f"Ghi {ten}", "Edit": f"Sửa {ten}",
                         "PowerShell": str(i.get("description") or i.get("command") or "Chạy lệnh"),
                         "Skill": f"Nạp skill {i.get('skill', '')}", "WebSearch": f"Tìm: {i.get('query', '')}",
                         "Glob": "Tìm file", "Grep": "Tìm trong file"}.get(t, str(t)))
    return "\n".join(dong) or None
