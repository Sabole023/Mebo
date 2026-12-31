"""Kho dùng chung cho mọi phim: âm thanh, sticker đi kèm Mebo, và ngăn Của tôi chỉ nằm trên máy này."""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

KEM = Path(__file__).resolve().parent / "kem"
AM, HINH = (".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac"), (".png", ".gif", ".webp", ".jpg", ".jpeg")
NANG_NHAT, NHIEU_NHAT = 50_000_000, 500  # byte mỗi file, file mỗi lần thêm
CUA_TOI = "Của tôi"
AI_NHAN = 100_000_000  # byte của ngăn Của tôi chép vào mỗi dự án cho AI
_AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _ma(p: Path) -> str:
    return hashlib.md5(str(p).lower().encode()).hexdigest()[:14]


def tat_ca(rieng: Path) -> list[dict]:
    """[{ma, ten, nhom, loai: am | hinh, rieng, tep}]. Của người dùng đứng trước."""
    ra = [{"ma": _ma(p), "ten": p.stem, "nhom": CUA_TOI, "loai": "am" if p.suffix.lower() in AM else "hinh", "rieng": True, "tep": p}
          for p in sorted(Path(rieng).glob("*"), key=lambda p: p.name.lower()) if p.suffix.lower() in AM + HINH] if Path(rieng).is_dir() else []
    for loai, d in (("am", KEM / "am-thanh"), ("hinh", KEM / "sticker")):
        if (d / "danh-sach.json").is_file():
            ds = json.loads((d / "danh-sach.json").read_text("utf-8"))
            ra += [{"ma": _ma(p), "ten": ten, "nhom": nhom, "loai": loai, "rieng": False, "tep": p, **({"giay": giay[0]} if giay else {})} for k, (ten, nhom, *giay) in ds.items() for p in d.glob(f"{k}.*")]
    return ra


def them(rieng: Path, ds: list[str]) -> dict:
    """Chép file, hoặc mọi file dùng được trong folder, vào Của tôi. File gốc còn nguyên."""
    rieng, moi, bo = Path(rieng), 0, 0
    co = {(p.name.lower(), p.stat().st_size) for p in rieng.glob("*")} if rieng.is_dir() else set()
    tep = [f for p in map(Path, ds) for f in (sorted(x for x in p.rglob("*") if x.is_file() and x.suffix.lower() in AM + HINH) if p.is_dir() else [p])]
    rieng.mkdir(parents=True, exist_ok=True)
    for f in tep:
        n = f.stat().st_size if f.is_file() else 0
        if f.suffix.lower() not in AM + HINH or not 0 < n <= NANG_NHAT or moi >= NHIEU_NHAT:
            bo += 1
            continue
        if (f.name.lower(), n) in co:
            continue
        dich, i = rieng / f.name, 2
        while dich.exists():
            dich, i = rieng / f"{f.stem} ({i}){f.suffix}", i + 1
        shutil.copyfile(f, dich)
        co.add((f.name.lower(), n))
        moi += 1
    return {"moi": moi, "bo": bo}


def _gif_dong(p: Path) -> bool:
    """GIF có từ hai khung trở lên."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-read_intervals", "%+#2", "-show_entries", "packet=pts", "-of", "csv=p=0", str(p)], capture_output=True, text=True, errors="replace", creationflags=_AN)
    return len(r.stdout.split()) > 1


def _chep(x: dict, goc: Path) -> Path:
    """Chép một món vào goc, đã có thì dùng lại. GIF động thành clip nền trong lặp 10 giây, vì bản dựng chỉ nhận ảnh đứng yên."""
    f, dong = x["tep"], x["tep"].suffix.lower() == ".gif" and _gif_dong(x["tep"])
    ten = f.name if x["loai"] == "am" or not x["rieng"] else f"{f.stem}_{f.stat().st_size:x}{'.mov' if dong else f.suffix.lower()}"
    goc.mkdir(parents=True, exist_ok=True)
    dich, i = goc / ten, 2
    while x["loai"] == "am" and dich.exists() and dich.stat().st_size != f.stat().st_size:
        dich, i = goc / f"{f.stem} ({i}){f.suffix}", i + 1
    if not dich.exists():
        tam = dich.with_name("tam-" + dich.name)
        if dong:
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(f), "-t", "10", "-an", "-vf", "fps=30,scale='trunc(iw*min(1,640/max(iw,ih))/2)*2':'trunc(ih*min(1,640/max(iw,ih))/2)*2'",
                                "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(tam)], capture_output=True, creationflags=_AN)
            if r.returncode:
                tam.unlink(missing_ok=True)
                raise OSError(f"Không mở được {f.name}")
        else:
            shutil.copyfile(f, tam)
        os.replace(tam, dich)
    return dich


def vao_du_an(du_an: Path, x: dict) -> Path:
    """Chép vào dự án để phim không hỏng khi kho đổi."""
    return _chep(x, Path(du_an) / ("Sound/Soundfx" if x["loai"] == "am" else "Project/Docs/anh/kho"))


def cho_ai(du_an: Path, rieng: Path, hieu_ung: list[dict] = ()) -> None:
    """Đặt cả kho vào Project/Docs/kho kèm danh sách, để AI chỉ việc ghi đường dẫn vào plan."""
    goc, dong, con = Path(du_an) / "Project/Docs/kho", [], AI_NHAN
    for x in tat_ca(rieng):
        if x["rieng"]:
            con -= x["tep"].stat().st_size
            if con < 0:
                continue
        try:
            p = _chep(x, goc / ("am" if x["loai"] == "am" else "sticker"))
        except OSError:  # một file hỏng không được chặn việc dựng
            continue
        dong.append(f"{p.relative_to(goc.parent).as_posix()} | {x['ten']} | {x['nhom']}" + (f" | {x['giay']}s" if x.get("giay") else ""))
    goc.mkdir(parents=True, exist_ok=True)
    (goc / "danh-sach.txt").write_text("đường dẫn ghi vào cột file | tên | nhóm | dài\n" + "\n".join(dong) + "\n" + "".join(f"{x['ma']} | {x['ten']} | {'chuyển cảnh' if x['loai'] == 'n' else 'hiệu ứng'} người dùng tự thêm, ghi vào cột {'chuyen' if x['loai'] == 'n' else 'fx'}\n" for x in hieu_ung), encoding="utf-8")
