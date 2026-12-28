"""Tạo thư mục dự án và di chuyển source vào đúng roll.

  python tao_du_an.py tao --ten "Chuyến đi Huế" [--to-chuc RICE] [--so 1] [--goc F:\\]
  python tao_du_an.py nhap bang.csv "F:\\001_ChuyenDiHue_RICE_271226"

bang.csv có cột: file,loai,the  (loai: A roll | B roll | C roll | SoundMic; the: tùy chọn, tên thẻ nhớ;
  ten: tùy chọn, tên file mới khi vào dự án)
Tên file máy quay giữ nguyên. Mỗi lần di chuyển ghi vào Project/Docs/nhat-ky-nhap.csv để đưa về chỗ cũ được.
"""
import argparse
import csv
import hashlib
import re
import shutil
import sys
import unicodedata
from datetime import date
from pathlib import Path

LOAI = ("A roll", "B roll", "C roll", "SoundMic")
CAY = [f"Video raw/{x}" for x in LOAI] + [
    "Sound/Soundfx", "Sound/Music",
    "Graphics/Fonts", "Graphics/Images", "Graphics/Others",
    "Project/PR", "Project/DR", "Project/Docs",
    "Converted", "Export/Preview", "Export/Final",
]


def _gon(chu: str) -> str:
    chu = chu.replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu).encode("ascii", "ignore").decode()
    tu = re.findall(r"[A-Za-z0-9]+", chu)
    if not tu:
        raise ValueError("Tên phải có ít nhất một chữ hoặc số")
    return "".join(t[0].upper() + t[1:] for t in tu)


def ten_du_an(so: int, ten: str, to_chuc: str | None, ngay: date) -> str:
    phan = [f"{so:03d}", _gon(ten)] + ([_gon(to_chuc)] if to_chuc else [])
    return "_".join(phan + [ngay.strftime("%d%m%y")])


def so_tiep(goc: Path) -> int:
    so = [int(m[1]) for p in Path(goc).iterdir()
          if p.is_dir() and (m := re.match(r"(\d{3,})_.*_\d{6}$", p.name))]
    return max(so, default=0) + 1


def tao_cay(goc: Path, ten: str) -> Path:
    du_an = Path(goc) / ten
    du_an.mkdir()
    for p in CAY:
        (du_an / p).mkdir(parents=True)
    return du_an


def cung_o(a: Path, b: Path) -> bool:
    return Path(a).stat().st_dev == Path(b).stat().st_dev


def _bam(p: Path) -> str:
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _lap_ke_hoach(dong, du_an: Path) -> list[tuple[Path, Path]]:
    """Kiểm tra hết mọi dòng trước khi động vào file nào."""
    ke_hoach, dich_da_dung = [], set()
    for tu, loai, the, *ten in dong:
        tu = Path(tu)
        ten = (ten[0] if ten else "") or tu.name
        if ten != Path(ten).name or Path(ten).suffix.lower() != tu.suffix.lower():
            raise ValueError(f"Tên mới không hợp lệ: {ten!r}")
        if loai not in LOAI:
            raise ValueError(f"Loại không hợp lệ: {loai!r}. Dùng: {', '.join(LOAI)}")
        if not tu.is_file():
            raise FileNotFoundError(tu)
        den = du_an / "Video raw" / loai / (_gon(the) if the else "") / ten
        khoa = str(den).lower()
        if den.exists() or khoa in dich_da_dung:
            raise FileExistsError(f"Trùng tên: {den}. Điền cột 'the' (tên thẻ nhớ) để tách riêng")
        dich_da_dung.add(khoa)
        ke_hoach.append((tu, den))
    can = sum(tu.stat().st_size for tu, _ in ke_hoach if not cung_o(tu, du_an))
    trong = shutil.disk_usage(du_an)[2]
    if can > trong:
        raise OSError(f"Ổ đích không đủ chỗ: cần {can / 1e9:.2f} GB, còn {trong / 1e9:.2f} GB")
    return ke_hoach


def _chuyen(tu: Path, den: Path) -> None:
    if cung_o(tu, den.parent):
        tu.rename(den)
        return
    try:
        shutil.copy2(tu, den)
        if _bam(tu) != _bam(den):
            raise OSError(f"Bản chép không khớp, giữ nguyên file gốc: {tu}")
    except BaseException:
        den.unlink(missing_ok=True)
        raise
    tu.unlink()


def _sua_inventory(du_an: Path, doi: dict[str, str]) -> None:
    """Bảng quét lập trước khi di chuyển vẫn trỏ đúng file sau khi di chuyển."""
    bang = du_an / "Project/Docs/scan/inventory.csv"
    if not bang.exists():
        return
    with open(bang, encoding="utf-8-sig", newline="") as f:
        doc = csv.DictReader(f)
        cot, dong = doc.fieldnames, list(doc)
    for d in dong:
        d["file"] = doi.get(str(Path(d["file"])), d["file"])
    with open(bang, "w", encoding="utf-8-sig", newline="") as f:
        ghi = csv.DictWriter(f, cot)
        ghi.writeheader()
        ghi.writerows(dong)


def _thuc_hien(ke_hoach, du_an: Path) -> list[Path]:
    nhat_ky = du_an / "Project/Docs/nhat-ky-nhap.csv"
    moi = not nhat_ky.exists()
    with open(nhat_ky, "a", encoding="utf-8-sig" if moi else "utf-8", newline="") as f:
        ghi = csv.writer(f)
        if moi:
            ghi.writerow(["tu", "den"])
        for tu, den in ke_hoach:
            den.parent.mkdir(exist_ok=True)
            _chuyen(tu, den)
            ghi.writerow([tu, den])
            f.flush()
    _sua_inventory(du_an, {str(tu): str(den) for tu, den in ke_hoach})
    return [den for _, den in ke_hoach]


def nhap(files: list[Path], du_an: Path, loai: str, the: str | None = None) -> list[Path]:
    du_an = Path(du_an).resolve()
    return _thuc_hien(_lap_ke_hoach([(f, loai, the) for f in files], du_an), du_an)


def nhap_bang(bang: Path, du_an: Path) -> list[Path]:
    du_an = Path(du_an).resolve()
    with open(bang, encoding="utf-8-sig", newline="") as f:
        dong = [(d["file"], d["loai"], d.get("the"), d.get("ten")) for d in csv.DictReader(f)]
    return _thuc_hien(_lap_ke_hoach(dong, du_an), du_an)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="lenh", required=True)
    t = s.add_parser("tao")
    t.add_argument("--ten", required=True)
    t.add_argument("--to-chuc")
    t.add_argument("--so", type=int, help="bỏ trống thì lấy số tiếp theo")
    t.add_argument("--goc", type=Path, default=Path("F:/"))
    n = s.add_parser("nhap")
    n.add_argument("bang", type=Path)
    n.add_argument("du_an", type=Path)
    a = p.parse_args()
    if a.lenh == "tao":
        so = a.so if a.so is not None else so_tiep(a.goc)
        print(tao_cay(a.goc, ten_du_an(so, a.ten, a.to_chuc, date.today())))
    else:
        print(f"Đã di chuyển {len(nhap_bang(a.bang, a.du_an))} file")


if __name__ == "__main__":
    main()
