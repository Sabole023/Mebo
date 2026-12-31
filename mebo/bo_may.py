"""Chọn AI. Mỗi bộ máy là một module có: TEN, GOI, lenh, model, vao, dich, mo_dau, chuan_bi, kiem.
Sự kiện của hãng nào cũng được `dich` về dạng stream-json của Claude Code, nên phần còn lại không cần biết đang dùng AI nào."""
from . import antigravity, claude_code

BO_MAY = {"claude": claude_code, "antigravity": antigravity}


def chon(cd: dict):
    return BO_MAY.get(cd.get("bo_may"), claude_code)


def moi_truong(cd: dict) -> dict:
    """Biến môi trường riêng cho lần chạy này, nếu hãng cần."""
    return getattr(chon(cd), "moi_truong", lambda cd: {})(cd)


def soat(cd: dict) -> bool:
    """Chất lượng cao nhất: phim được một AI khác soát rồi sửa một vòng."""
    return cd.get("che_do") == "chat_luong"


def ma(cd: dict) -> str:
    return cd["bo_may"] if cd.get("bo_may") in BO_MAY else "claude"
