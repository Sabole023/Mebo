"""Soát những gì sắp đưa lên GitHub: python cong_cu/kiem_repo.py"""
import re
import sys
from pathlib import Path

CAM = {"caidat.json", "nhap.json", "hieu-ung-rieng.json", "ban-da-xem.txt", "thoi-gian.json", "han-muc.json", "NHAT-KY.md", "ho-so-nguoi-dung.md", ".env"}
BO_FOLDER = {"thu-vien", "bo-sung", "cua-toi", "__pycache__", ".git", ".venv", "python"}  # python: bản riêng do bộ cài đặt vào
MAU = {"email": r"[\w.+-]+@(?!users\.noreply\.github\.com)[\w-]+\.(com|vn|net|org)\b",
       "đường dẫn cá nhân": r"[A-Za-z]:[\\/]+Users[\\/]+(?!<)\w+", "API key": r"sk-[A-Za-z]{2,}-[\w-]{12,}|AIza[\w-]{30,}|gh[pousr]_\w{30,}"}
KEM = ("mebo/kem/", "ui/phong/GIAY-PHEP.txt")  # thư viện và phông nguyên bản của người khác, phải giữ dòng ghi tên tác giả
CHU = {".md", ".py", ".pyw", ".js", ".css", ".html", ".txt", ".json", ".yml", ".bat", ""}


def se_dua_len(goc: Path) -> list[str]:
    goc = Path(goc)
    ds = [p.relative_to(goc) for p in goc.rglob("*") if p.is_file()]
    return [p.as_posix() for p in ds if not BO_FOLDER & set(p.parts) and p.name not in CAM and ".bak" not in p.name and not p.name.startswith("unins")]


def kiem(goc: Path, ds: list[str]) -> list[str]:
    loi = []
    for ten in ds:
        p = Path(goc) / ten
        if p.name in CAM:
            loi.append(f"{ten}: file riêng, không được đưa lên")
        elif p.suffix.lower() in CHU:
            chu = p.read_text(encoding="utf-8", errors="replace")
            loi += [f"{ten}: có {t} ({m[0][:40]})" for t, x in MAU.items() if not (t == "email" and ten.startswith(KEM)) and (m := re.search(x, chu))]
    return loi


if __name__ == "__main__":
    goc = Path(__file__).resolve().parent.parent
    ds = sys.argv[1:] or se_dua_len(goc)
    loi = kiem(goc, ds)
    print("\n".join(loi) or f"Sạch: {len(ds)} file")
    sys.exit(bool(loi))
