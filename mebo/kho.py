"""Kho dùng chung cho mọi phim: âm thanh, sticker đi kèm Mebo, và ngăn Của tôi chỉ nằm trên máy này."""
import hashlib
import json
import os
import shutil
from pathlib import Path

KEM = Path(__file__).resolve().parent / "kem"
AM, HINH = (".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac"), (".png", ".gif", ".webp", ".jpg", ".jpeg")
NANG_NHAT, NHIEU_NHAT = 50_000_000, 500  # byte mỗi file, file mỗi lần thêm
CUA_TOI = "Của tôi"


def _ma(p: Path) -> str:
    return hashlib.md5(str(p).lower().encode()).hexdigest()[:14]


def tat_ca(rieng: Path) -> list[dict]:
    """[{ma, ten, nhom, loai: am | hinh, rieng, tep}]. Của người dùng đứng trước."""
    ra = [{"ma": _ma(p), "ten": p.stem, "nhom": CUA_TOI, "loai": "am" if p.suffix.lower() in AM else "hinh", "rieng": True, "tep": p}
          for p in sorted(Path(rieng).glob("*"), key=lambda p: p.name.lower()) if p.suffix.lower() in AM + HINH] if Path(rieng).is_dir() else []
    for loai, d in (("am", KEM / "am-thanh"), ("hinh", KEM / "sticker")):
        if (d / "danh-sach.json").is_file():
            ds = json.loads((d / "danh-sach.json").read_text("utf-8"))
            ra += [{"ma": _ma(p), "ten": ten, "nhom": nhom, "loai": loai, "rieng": False, "tep": p} for k, (ten, nhom) in ds.items() for p in d.glob(f"{k}.*")]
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


def vao_du_an(du_an: Path, x: dict) -> Path:
    """Chép vào dự án để phim không hỏng khi kho đổi; đã có thì dùng lại."""
    goc = Path(du_an) / ("Sound/SFX" if x["loai"] == "am" else "Project/Docs/anh/kho")
    goc.mkdir(parents=True, exist_ok=True)
    dich, i = goc / x["tep"].name, 2
    while dich.exists() and dich.stat().st_size != x["tep"].stat().st_size:
        dich, i = goc / f"{x['tep'].stem} ({i}){x['tep'].suffix}", i + 1
    if not dich.exists():
        tam = dich.with_name(dich.name + ".tam")
        shutil.copyfile(x["tep"], tam)
        os.replace(tam, dich)
    return dich
