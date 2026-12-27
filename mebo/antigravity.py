"""Gọi Antigravity CLI (agy) nguyên bản ở chế độ headless. Viết theo tài liệu
https://antigravity.google/docs/cli/headless/ ngày 27/12/2026. CHƯA chạy với chương trình thật."""
import json
import shutil
from pathlib import Path

from .claude_code import NANG

TEN, GOI = "Antigravity CLI", "Antigravity"
CAI_DAT = Path.home() / ".gemini/antigravity-cli/settings.json"
QUYEN = ("command(python)", "command(ffmpeg)", "command(ffprobe)")
QUY_TRINH = "Project/Docs/quy-trinh"


def duong(cd: dict) -> str | None:
    return cd.get("agy") or shutil.which("agy")


def model(cd: dict, tu: str, den: str) -> str | None:
    """Tên model của Google đổi thường xuyên nên để người dùng đặt; bỏ trống thì agy tự chọn."""
    nang = any(tu <= g <= den for g in NANG) or cd.get("che_do") == "chat_luong"
    return cd.get("agy_nang" if nang else "agy_nhe") or None


def lenh(cd: dict, phien: str | None, quy_uoc: Path, model: str | None = None) -> list[str]:
    l = [duong(cd) or "agy", "--input-format", "stream-json", "--output-format", "stream-json"]
    return l + (["--model", model] if model else []) + (["--conversation", phien] if phien else [])


def vao(nhan: str) -> bytes:
    return (json.dumps({"event": "user", "message": {"content": nhan}}, ensure_ascii=False) + "\n").encode("utf-8")


def mo_dau(cd: dict) -> str:
    return (f"Đọc trọn {QUY_TRINH}/quy-uoc-app.md rồi {QUY_TRINH}/SKILL.md và làm đúng cả hai. "
            f"Trong đó, ${{CLAUDE_SKILL_DIR}} là {QUY_TRINH}, mọi đường dẫn quy-trinh/, kho-tang/, scripts/ tính từ đó; "
            "công cụ Read, Glob, Grep, PowerShell là công cụ đọc file, tìm file và chạy lệnh của bạn. Không có skill Auto Editor và Superpowers thì bỏ qua. ")


def chuan_bi(cd: dict, du_an: Path, quy_uoc: Path) -> None:
    """Chép quy trình vào dự án: agy đọc file ngoài folder đang mở thì phải hỏi, mà chạy ngầm thì không ai trả lời."""
    dich = Path(du_an) / QUY_TRINH
    shutil.copytree(cd["skill"], dich, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "test_*", "NHAT-KY.md"))
    shutil.copy2(quy_uoc, dich / "quy-uoc-app.md")


class Dich:
    """Đổi sự kiện của agy về dạng của Claude Code."""

    def __init__(self):
        self._chu = {}

    def __call__(self, d: dict) -> list[dict]:
        loai = d.get("event")
        p = d.get(loai) if isinstance(d.get(loai), dict) else {}
        ss = {"session_id": d.get("conversation_id") or p.get("conversation_id") or None}
        if loai == "init":
            return [{"type": "system", "subtype": "init", **ss}]
        if loai == "result":
            loi = p.get("status") != "SUCCESS"
            return [{"type": "result", "is_error": loi, "result": p.get("response") or p.get("error") or str(p.get("status") or ""), **ss}]
        if loai != "step_update":
            return []
        i, xong = p.get("step_index"), p.get("state") == "DONE"
        if p.get("text_delta"):
            self._chu[i] = self._chu.get(i, "") + p["text_delta"]
        if not xong:
            return []
        khoi = []
        if p.get("step_type") == "tool":
            t = p.get("tool_info") or {}
            ts = t.get("parameters") or {}
            khoi.append({"type": "tool_use", "name": "PowerShell", "input": {"command": ts["CommandLine"]}} if ts.get("CommandLine")
                        else {"type": "tool_use", "name": p.get("tool_name") or "Dùng công cụ", "input": {}})
        elif chu := self._chu.pop(i, ""):
            khoi.append({"type": "text", "text": chu})
        u = p.get("usage")
        if not khoi and not u:
            return []
        m = {"id": f"buoc-{i}", "content": khoi}
        if u:
            m["usage"] = {"input_tokens": max(0, (u.get("input_tokens") or 0) - (u.get("cache_read_tokens") or 0)),
                          "cache_read_input_tokens": u.get("cache_read_tokens") or 0, "output_tokens": u.get("output_tokens") or 0}
        return [{"type": "assistant", "message": m, **ss}]


dich = Dich


def quyen_thieu(f: Path = CAI_DAT) -> list[str]:
    try:
        co = json.loads(f.read_text(encoding="utf-8-sig"))["permissions"]["allow"]
    except (OSError, ValueError, KeyError, TypeError):
        co = []
    return [q for q in QUYEN if q not in co]


def kiem(cd: dict) -> list[dict]:
    p = shutil.which(duong(cd) or "agy")
    thieu = quyen_thieu()
    return [{"ten": TEN, "dat": bool(p), "chi_tiet": p or "Chưa cài. Tải tại antigravity.google, mở một lần rồi đăng nhập Google"},
            {"ten": "Quyền chạy lệnh của Antigravity", "dat": not thieu, "chi_tiet": "Đã cho phép python, ffmpeg, ffprobe" if not thieu
             else f"Thêm {', '.join(thieu)} vào permissions.allow trong {CAI_DAT}"}]
