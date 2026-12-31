"""Lọc giọng ở bước Dựng phim: nghe thử ba mức ngay tại vạch phát, chọn một mức cho cả phim. vedit.py làm phần lọc."""
import hashlib
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import canh, ghichu, may, phanloai
from .tep import doc_json, ghi_json
from .trangthai import APP

F, CHO = f"{APP}/loc-giong.json", phanloai.XEM
MUC = {"tu_dong": "", "khong": "Lọc giọng: giữ tiếng gốc ở mọi đoạn có lời nói (để trống clean).",
       "giong": "Lọc giọng: mức Rõ giọng cho mọi đoạn có lời nói thu bằng máy quay hay điện thoại (clean=giong, chạy prep).",
       "giong-manh": "Lọc giọng: mức Lọc mạnh cho mọi đoạn có lời nói thu bằng máy quay hay điện thoại (clean=giong-manh, chạy prep)."}


class LoiLoc(Exception):
    pass


def doc(du_an: Path) -> str:
    try:
        m = doc_json(Path(du_an) / F, {}).get("muc")
    except (ValueError, AttributeError):
        m = None
    return m if m in MUC else "tu_dong"


def dat(du_an: Path, muc: str, video: str = "") -> None:
    if muc not in MUC:
        raise LoiLoc("Không có mức lọc này")
    ghi_json(Path(du_an) / F, {"muc": muc})
    for g in ghichu.chua_gui(du_an):  # đổi ý thì chỉ giữ lần chọn sau
        if g["loi"].startswith("Lọc giọng:"):
            ghichu.xoa(du_an, g["id"])
    if video and MUC[muc]:
        ghichu.them(du_an, video, 0, MUC[muc])


def loi_nhan(du_an: Path) -> str:
    return f" {x}" if (x := MUC[doc(du_an)]) else ""


def tim(du_an: Path, plan: str, giay: float) -> tuple[str, float, float]:
    """(file gốc, từ, đến) của lời nói tại giây này trên phim, dài nhất 8 giây."""
    file = {Path(d["file"]).name: d["file"] for d in phanloai.file_goc(du_an).values()}
    nhac = {c["file_nay"] for c in phanloai.kho(du_an) if c["kieu"] in ("music", "sfx")}
    for t, ds in sorted(canh.lop(du_an, plan).items()):
        for c in ds if t[0] == "A" else []:
            if c["dau"] <= giay < c["dau"] + c["dai"] and c["goc"] in file and c["goc"] not in nhac:
                m = re.search(r"_(\d{6,})_[0-9a-f]{6}\.\w+$", c["file"])  # đoạn prep đã cắt sẵn, tên file giữ giây gốc
                dau = int(m[1]) / 1000 if m else c["vao"]
                a = dau + max(0.0, min(giay - c["dau"] - 1, c["dai"] - 8))
                return file[c["goc"]], round(a, 3), round(min(dau + c["dai"], a + 8), 3)
    raise LoiLoc("Chỗ này không có tiếng quay. Đưa vạch phát tới đoạn có người nói rồi mở lại")


def nghe(du_an: Path, plan: str, giay: float, python: str, vedit: Path) -> dict:
    """{mức: đường dẫn trong dự án}, cùng một đoạn nên đổi qua lại nghe được ngay."""
    f, a, b = tim(du_an, plan, giay)
    if not Path(f).is_file():
        raise LoiLoc("Không thấy file gốc. Kiểm tra ổ chứa source")
    khoa = hashlib.md5(f"{f}|{Path(f).stat().st_size}|{a}|{b}|{vedit.stat().st_mtime_ns}".encode()).hexdigest()[:10]
    ra = {m: f"{CHO}/nghe_{khoa}_{m}.wav" for m in ("khong", "giong", "giong-manh")}
    (Path(du_an) / CHO).mkdir(parents=True, exist_ok=True)

    def mot(x):
        m, p = x
        dich = Path(du_an) / p
        if dich.is_file():
            return
        tam = dich.with_name("tam_" + dich.name)
        lenh = (["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(a), "-i", f, "-t", str(b - a), "-map", "0:a:0", "-c:a", "pcm_s16le", "-ar", "48000", str(tam)] if m == "khong"
                else [python, "-X", "utf8", str(vedit), "locgiong", f, str(tam), "--start", str(a), "--end", str(b), "--muc", m])
        try:
            r = subprocess.run(lenh, cwd=du_an, stdin=subprocess.DEVNULL, capture_output=True, timeout=90, creationflags=subprocess.CREATE_NO_WINDOW)
        except (OSError, subprocess.TimeoutExpired):
            raise LoiLoc("Không chạy được bộ lọc trên máy này") from None
        if r.returncode or not tam.is_file():
            tam.unlink(missing_ok=True)
            raise LoiLoc("Máy thiếu numpy nên chưa lọc được" if b"numpy" in r.stderr else "Không lọc được tiếng của đoạn này")
        tam.replace(dich)
    with ThreadPoolExecutor(may.luong(3)) as ex:
        list(ex.map(mot, ra.items()))
    return ra
