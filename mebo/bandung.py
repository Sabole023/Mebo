"""Bản dựng cho màn Tự chỉnh: đọc plan.csv thành các clip theo khung hình, và ghi ngược lại. Không gọi AI, không đụng source."""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path, PureWindowsPath
from urllib.parse import unquote

from . import canh, may, phude, source
from .tep import doc_json, ghi_chu, ghi_json

APP = f"{canh.DOCS}/app"
NHAP, TAY = f"{APP}/dung-nhap.json", f"{APP}/tu-chinh.json"
COT = ["track", "file", "in", "out", "start", "fade", "lut", "gain", "note", "muc"]
THEM = ["toc", "hinh", "lopdb", "fx", "chuyen", "chu", "kieu"]  # chỉ ghi khi có clip dùng tới, để plan cũ giữ nguyên dạng
ANH = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff"}
_AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_LOP = re.compile(r"[VA][1-9]\d?")


class LoiDung(Exception):
    pass


def soi(p: Path) -> dict | None:
    """Thông tin một file: có hình, có tiếng, dài bao nhiêu giây, có nền trong không."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,pix_fmt,color_space,duration,r_frame_rate:stream_disposition=attached_pic:stream_side_data=rotation:format=duration", "-of", "json", str(p)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, creationflags=_AN)
        d = json.loads(r.stdout or "{}")
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    st = [s for s in d.get("streams", []) if not (s.get("disposition") or {}).get("attached_pic")]
    v, a = next((s for s in st if s.get("codec_type") == "video"), None), next((s for s in st if s.get("codec_type") == "audio"), None)
    if not v and not a:
        return None
    anh = p.suffix.lower() in ANH
    giay = 3600.0 if anh else canh._so((v or a).get("duration")) or canh._so(d.get("format", {}).get("duration"))
    w, h = (int(v.get("width") or 0), int(v.get("height") or 0)) if v else (0, 0)
    if v and any(int(canh._so(x.get("rotation"))) % 180 for x in v.get("side_data_list", [])):
        w, h = h, w
    return {"hinh": bool(v), "tieng": bool(a), "giay": giay, "w": w, "h": h, "trong": bool(v and re.search(r"^(yuva|gbrap|rgba|argb|bgra|abgr|ya|pal8)", v.get("pix_fmt") or "")), "fps": (v or {}).get("r_frame_rate", ""), **({"mau709": True} if v and not anh and (v.get("pix_fmt") or "").startswith("yuv") and v.get("color_space", "unknown") in ("unknown", "bt709") else {}), **({"anh": True} if anh else {})}


def _nhip(fps: str) -> Fraction:
    try:
        x = Fraction(fps)
    except (ValueError, ZeroDivisionError):
        raise LoiDung("Không đọc được tốc độ khung hình của bản này") from None
    if not 1 <= x <= 240:
        raise LoiDung("Tốc độ khung hình của bản này không hợp lệ")
    return x


def tao_trong(du_an: Path) -> None:
    p = Path(du_an) / canh.DOCS / canh.TRONG
    if not p.is_file():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(source._nap(str(phude._T)).ANH_TRONG)


def _tim(docs: Path, tep: str) -> Path:
    return (docs / tep).resolve()


def thong_tin(du_an: Path, tep: list[str], fps: Fraction) -> dict[str, dict]:
    """{đường dẫn như trong plan: tên, số khung, có hình, có tiếng}. File mất thì "mat"."""
    docs = Path(du_an) / canh.DOCS

    def mot(t):
        p = _tim(docs, t)
        d = soi(p) if p.is_file() else None
        co = {"ten": PureWindowsPath(t).name}
        return {**co, "mat": True, "khung": 0, "hinh": False, "tieng": False} if d is None else {**co, **d, "khung": int(Fraction(d["giay"]).limit_denominator(10**6) * fps + Fraction(1, 2))}
    with ThreadPoolExecutor(may.luong(4)) as ex:
        return dict(zip(tep, ex.map(mot, tep)))


def nhap_anh(du_an: Path, f: Path, giay: float | None = None, lut: Path | None = None) -> Path | None:
    """Chép ảnh vào dự án, xoay sẵn cho đúng chiều. Có giay thì f là video, lấy khung ở giây đó, áp lut nếu có."""
    dich = Path(du_an) / canh.DOCS / "anh"
    dich.mkdir(parents=True, exist_ok=True)
    goc = re.sub(r"[^\w-]+", "_", f.stem).strip("_")[:60] or "anh"
    p, i = dich / f"{goc}{'' if giay is None else f'_{round(giay * 1000)}_{hashlib.md5(str(f.resolve()).lower().encode()).hexdigest()[:5]}'}{f'_{hashlib.md5(lut.read_bytes()).hexdigest()[:6]}' if lut else ''}.png", 1
    if giay is not None and p.is_file():
        return p
    while p.exists():
        i += 1
        p = dich / f"{goc}_{i}.png"
    d, tam = soi(f) if f.is_file() else None, p.with_name(f"tam-{p.name}")
    if not d or not d["hinh"]:
        return None
    vf = f"scale='min(7680,iw)':-2{'' if d['trong'] or giay is None or f.suffix.lower() in ANH else ':in_color_matrix=bt709'},{'format=gbrap10le,lut3d=mau.cube,' if lut else ''}format={'rgba' if d['trong'] else 'rgb24'}"
    with tempfile.TemporaryDirectory() as cho:
        if lut:
            shutil.copyfile(lut, Path(cho) / "mau.cube")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-ss", f"{giay:.6f}"] if giay is not None else []), "-i", str(f.resolve()), "-map", "0:v:0", "-frames:v", "1", "-vf", vf, str(tam.resolve())], capture_output=True, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=120, cwd=cho)
    if r.returncode or not tam.is_file():
        tam.unlink(missing_ok=True)
        return None
    tam.replace(p)
    return p


def _db(docs: Path, d: dict) -> float:
    """gain "=-27" nghĩa là tự đo rồi đưa về mức đó, đúng như vedit.py levels."""
    g = d.get("gain") or "0"
    if not g.startswith("="):
        return canh._so(g)
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-ss", str(canh._so(d.get("in"))), "-t", str(canh._so(d.get("out")) - canh._so(d.get("in"))), "-i", str(_tim(docs, d["file"])), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, creationflags=_AN)
    except (OSError, subprocess.SubprocessError):
        return 0.0
    m = re.search(r"mean_volume: (-?[\d.]+)", r.stderr)
    return round(min(18, canh._so(g[1:]) - float(m[1])), 1) if m and float(m[1]) > -70 else 0.0


def _anh_mg(du_an: Path, d: dict) -> str:
    """Ảnh trong motion graphic do AI ghi, kể cả khung lấy từ video (video#giây), thành ảnh nằm trong dự án để màn xem mở được."""
    docs, ra = Path(du_an) / canh.DOCS, []
    for k in (d.get("kieu") or "").split():
        if k.startswith("anh:"):
            moi = []
            for x in filter(None, k[4:].split(",")):
                tep, _, giay = x.partition("#")
                f, video = docs / unquote(tep), Path(unquote(tep)).suffix.lower() not in ANH
                if f.is_file() and (video or not tep.startswith("anh/")):
                    lut = docs / d["lut"] if video and d.get("lut") and (docs / d["lut"]).is_file() else None
                    p = nhap_anh(du_an, f, max(0.0, canh._so(giay)), lut)
                    x = f"anh/{p.name}" if p else x
                moi.append(x)
            k = "anh:" + ",".join(moi)
        ra.append(k)
    return " ".join(ra)


def doc_plan(du_an: Path, plan: str, fps: Fraction) -> dict:
    """{"clip": [...], "tep": {...}}. Dòng "V1+A1" thành hai clip nối nhau (cùng noi)."""
    docs = Path(du_an) / canh.DOCS
    tao_trong(du_an)
    dong = canh.bung(docs, [d for d in canh._doc(docs / plan) if d.get("track") and d.get("file")])
    dong = [{**d, "file": canh.TRONG, **({"kieu": _anh_mg(du_an, d)} if "anh:" in (d.get("kieu") or "") else {})} if canh.loai_lop(d) else d for d in dong]
    tep = thong_tin(du_an, list(dict.fromkeys(d["file"] for d in dong)), fps)
    with ThreadPoolExecutor(may.luong(4)) as ex:
        db = list(ex.map(lambda d: _db(docs, d) if "A" in d["track"].upper() else 0.0, dong))

    def fr(s):
        try:
            return round(Fraction(str(s)) * fps)
        except (ValueError, ZeroDivisionError):
            raise LoiDung("Kế hoạch dựng của bản này có mốc giờ không đọc được") from None
    clip, cuoi, n, chung = [], {}, 0, {}

    def moc(d):  # vao, ra tính bằng khung trên phim, đã chia tốc độ; tua ngược thì đếm từ cuối file. Giống load của vedit.py
        t, k = Fraction(1), tep[d["file"]]["khung"]
        if d.get("toc") and not tep[d["file"]].get("anh"):
            try:
                t = Fraction(d["toc"])
            except (ValueError, ZeroDivisionError):
                t = Fraction(0)
            if not Fraction(1, 10) <= abs(t) <= 10:
                raise LoiDung("Kế hoạch dựng của bản này có tốc độ không đọc được")
        if t == 1:
            return fr(d.get("in") or 0), fr(d["out"]) if d.get("out") else k, 1
        k = int(k / abs(t) + Fraction(1, 10**6))
        a, b = (round(Fraction(str(x)) * fps / abs(t)) for x in (canh._so(d.get("in")), canh._so(d["out"]) if d.get("out") else tep[d["file"]]["giay"]))
        a, b = (a, min(b, k) if b - k <= 1 else b) if t > 0 else (max(0, k - b) if b - k <= 1 else k - b, k - a)
        return a, b, int(t) if t.denominator == 1 else float(t)
    for i, d in enumerate(dong):
        lop = [t for t in d["track"].upper().split("+") if _LOP.fullmatch(t)]
        a, b, toc = moc(d)
        if not lop or b <= a:
            continue
        dau = fr(d["start"]) if d.get("start") else cuoi.get(lop[0], 0)
        for t in lop:
            n += 1
            if t[0] == "A" and d.get("lopdb") and t not in chung:
                chung[t] = {"db": 0 if d["lopdb"] == "tat" else max(-60, min(18, canh._so(d["lopdb"]))), "tat": d["lopdb"] == "tat"}
            clip.append({"id": n, "lop": t, "tep": d["file"], "vao": a, "ra": b, "dau": dau, "toc": toc, **{k: (d.get(k) or "") if t[0] == "V" else "" for k in ("hinh", "fx", "chuyen", "kieu")}, "chu": (d.get("chu") or "").replace("\\n", "\n") if t[0] == "V" else "", "fade": int(canh._so(d.get("fade"))) if t[0] == "V" or len(lop) == 1 else 0,
                         "gain": d.get("gain") or "0", "db": db[i] if t[0] == "A" else 0, "muc": d.get("muc") or "", "lut": d.get("lut") or "", "note": d.get("note") or "", "noi": i + 1 if len(lop) > 1 else 10**6 + int(d["noi"]) if (d.get("noi") or "").isdigit() else 0,
                         "giu": bool(d.get("giu")), "cot": {k: v for k, v in d.items() if k not in COT and k not in THEM and k not in ("giu", "noi") and v}})
            cuoi[t] = dau + b - a
    return {"clip": clip, "tep": tep, "lop": chung}


def mo(du_an: Path, video: str) -> dict:
    du_an = Path(du_an)
    if not (plan := canh.plan_cua(du_an, video)):
        raise LoiDung("Không rõ kế hoạch dựng của bản này nên chưa chỉnh được. Chọn bản mới nhất, hoặc nhờ AI dựng lại bản này")
    if not (v := soi(du_an / video)) or not v["hinh"]:
        raise LoiDung("Không mở được bản xem thử này")
    fps = _nhip(v["fps"])
    ban = {"nguon": video, "plan": plan, "fps": [fps.numerator, fps.denominator], "w": v["w"], "h": v["h"], **doc_plan(du_an, plan, fps)}
    if not any(c["lop"] == "V1" for c in ban["clip"]):
        raise LoiDung("Kế hoạch dựng của bản này không đọc được")
    return ban


def kiem(ban: dict) -> str:
    """Lý do bản này chưa tạo phim được; rỗng là được. vedit.py sẽ dừng ở đúng các lỗi này."""
    lop = {}
    for c in ban["clip"]:
        if not _LOP.fullmatch(c["lop"]) or not 0 <= c["vao"] < c["ra"] or c["dau"] < 0:
            return "Có clip nằm sai chỗ trên timeline"
        if ban["tep"].get(c["tep"], {}).get("mat"):
            return f"Không còn thấy file {PureWindowsPath(c['tep']).name}"
        lop.setdefault(c["lop"], []).append(c)
    if not lop.get("V1"):
        return "Lớp Hình đang trống"
    for ds in lop.values():
        ds.sort(key=lambda c: c["dau"])
        if any(canh.loai_lop({**c, "file": c["tep"]}) for c in ds) and ds[0]["lop"] == "V1":
            return "Chữ và lớp hiệu ứng không nằm trên lớp Hình được"
        if any(a["dau"] + a["ra"] - a["vao"] > b["dau"] for a, b in zip(ds, ds[1:])):
            return "Có hai clip đè lên nhau"
    return ""


def la_pd(c: dict) -> bool:
    return bool(c.get("chu")) and "pd:1" in (c.get("kieu") or "").split()


def _bo_gio(kieu: str) -> str:
    return " ".join(x for x in kieu.split() if not x.startswith("gio:"))


def cau_pd(ban: dict, ds: list[dict] | None = None) -> tuple[list, list]:
    """Các câu phụ đề theo giây trên phim, và mốc từng từ đã nghe được."""
    fps, cau, tu = Fraction(*ban["fps"]), [], []
    for c in sorted(filter(la_pd, ban["clip"]) if ds is None else ds, key=lambda c: c["dau"]):
        a, b = float(c["dau"] / fps), float((c["dau"] + c["ra"] - c["vao"]) / fps)
        cau.append([a, b, c["chu"]])
        gio = next((x[4:].split(",") for x in c["kieu"].split() if x.startswith("gio:")), [])
        w = c["chu"].split()
        if len(gio) == len(w):
            m = [round(a + canh._so(x), 3) for x in gio]
            tu += [[x, y, z] for x, y, z in zip(m, [*m[1:], round(b, 3)], w)]
    return cau, tu


def dong_plan(ban: dict, srt: str = "") -> tuple[list[str], list[dict]]:
    """srt: tên file để gom các câu phụ đề cùng kiểu vào; rỗng thì mỗi câu một dòng. Câu gom được nằm ở ban["_srt"]."""
    fps, gom = Fraction(*ban["fps"]), {}
    if srt:
        nhom = {}
        for c in ban["clip"]:
            if la_pd(c) and not c.get("hinh") and not c.get("fx"):
                nhom.setdefault((c["lop"], _bo_gio(c["kieu"])), []).append(c)
        if nhom and len(lon := max(nhom.values(), key=len)) > 1:
            gom = {"lop": lon[0]["lop"], "kieu": _bo_gio(lon[0]["kieu"]), "id": {c["id"] for c in lon}, "ds": lon, "giu": any(c["giu"] for c in lon), "den": max(c["dau"] + c["ra"] - c["vao"] for c in lon)}

    def s(n):
        return f"{float(n / fps):.6f}".rstrip("0").rstrip(".")

    def vr(c):  # về lại giây trong file gốc
        t = Fraction(str(c.get("toc") or 1))
        if t == 1:
            return s(c["vao"]), s(c["ra"])
        k = int(ban["tep"][c["tep"]]["khung"] / abs(t) + Fraction(1, 10**6))
        a, b = (c["vao"], c["ra"]) if t > 0 else (k - c["ra"], k - c["vao"])
        return s(a * abs(t)), s(b * abs(t))
    ds = sorted((c for c in ban["clip"] if not gom or c["id"] not in gom["id"]), key=lambda c: (c["dau"], c["lop"][0] != "V", int(c["lop"][1:])))
    ra, da = [], set()
    if gom:
        ra.append({"track": gom["lop"], "file": canh.TRONG, "in": "0", "out": s(gom["den"]), "start": "0", "note": "Phụ đề", "chu": f"@{srt}", "kieu": gom["kieu"], "giu": "x" if gom["giu"] else ""})

    def lopdb(t):  # tắt thì mức đang đặt không giữ, bật lại là 0
        x = (ban.get("lop") or {}).get(t) or {}
        return "tat" if x.get("tat") else f"{canh._so(x.get('db')):g}" if canh._so(x.get("db")) else ""
    for c in ds:
        if c["id"] in da:
            continue
        cap = next((x for x in ds if c["noi"] and x["noi"] == c["noi"] and x["id"] != c["id"] and x["id"] not in da and x["lop"][0] != c["lop"][0]
                    and not x["fade"] and all(x[k] == c[k] for k in ("tep", "vao", "ra", "dau")) and (x.get("toc") or 1) == (c.get("toc") or 1)), None) if c["lop"][0] == "V" else None
        tieng = cap or c
        da |= {c["id"], *([cap["id"]] if cap else [])}
        ra.append({"track": f"{c['lop']}+{cap['lop']}" if cap else c["lop"], "file": c["tep"], "in": vr(c)[0], "out": vr(c)[1], "start": s(c["dau"]), "fade": c["fade"] or "", "lut": c["lut"],
                   "gain": tieng["gain"] if tieng["gain"] != "0" else "", "note": c["note"], "muc": tieng["muc"], **c["cot"], **({"toc": f"{c['toc']:g}"} if (c.get("toc") or 1) != 1 else {}), **{k: c[k].replace("\n", "\\n") for k in ("hinh", "fx", "chuyen", "chu", "kieu") if c.get(k)}, **({"lopdb": g} if tieng["lop"][0] == "A" and (g := lopdb(tieng["lop"])) else {}), "giu": "x" if c["giu"] or (cap and cap["giu"]) else "", **({"noi": str(c["noi"])} if c["noi"] and not cap else {})})
    them = list(dict.fromkeys(k for d in ra for k in d if k not in COT and k != "giu"))
    return [*COT, *them, "giu"], ra


def ghi_plan(ban: dict, f: Path) -> None:
    f = Path(f)
    srt = f"phu-de_{f.stem.removeprefix('plan_')}.srt"
    cot, dong = dong_plan(ban, srt)
    if dong and (dong[0].get("chu") or "") == f"@{srt}":
        kieu, lop = dong[0]["kieu"], dong[0]["track"]
        cau, tu = cau_pd(ban, [c for c in ban["clip"] if la_pd(c) and not c.get("hinh") and not c.get("fx") and c["lop"] == lop and _bo_gio(c["kieu"]) == kieu])
        ghi_chu(f.parent / srt, source._nap(str(phude._T)).viet_srt(cau))
        if tu:
            ghi_json(f.parent / srt.replace(".srt", ".tu.json"), tu)
        else:
            (f.parent / srt.replace(".srt", ".tu.json")).unlink(missing_ok=True)
    tam = Path(f).with_suffix(".tam")
    with open(tam, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, cot, restval="")
        w.writeheader()
        w.writerows(dong)
    os.replace(tam, f)


# --- Bản nháp: tự lưu sau mỗi thao tác ---
def doc_nhap(du_an: Path) -> dict | None:
    try:
        d = doc_json(Path(du_an) / NHAP, {})
    except ValueError:
        return None
    return d if isinstance(d, dict) and isinstance(d.get("ban"), dict) and d["ban"].get("clip") else None


def luu_nhap(du_an: Path, nhap: dict) -> None:
    if not isinstance(nhap, dict) or not isinstance(nhap.get("ban"), dict) or not isinstance(nhap["ban"].get("clip"), list):
        raise LoiDung("Bản nháp không hợp lệ")
    ghi_json(Path(du_an) / NHAP, {**nhap, "luc": time.time()})


def bo_nhap(du_an: Path) -> None:
    (Path(du_an) / NHAP).unlink(missing_ok=True)


# --- Bản người dùng tự chỉnh ---
def ten_moi(du_an: Path) -> str:
    """Edit_004 nếu đã có tới Edit_003, tính cả kế hoạch của bản đã xóa phim."""
    du_an = Path(du_an)
    so = [int(m[1]) for p in [*(du_an / "Export/Preview").glob("*.mp4"), *(du_an / canh.DOCS).glob("plan_*.csv")] if (m := re.search(r"Edit_(\d+)", p.stem, re.I))]
    return f"Edit_{max(so, default=0) + 1:03d}"


def ghi_tay(du_an: Path, ten: str, ban: dict, truoc: list[dict]) -> None:
    """truoc: các clip của bản nguồn, để biết người dùng đã bỏ clip nào."""
    con = {c["tep"] for c in ban["clip"]}
    ghi_json(Path(du_an) / TAY, {"video": f"Export/Preview/{ten}.mp4", "plan": f"plan_{ten}.csv", "nguon": ban["nguon"],
                                 "bo": list(dict.fromkeys(PureWindowsPath(c["tep"]).name for c in truoc if c["tep"] not in con))})


def tu_chinh(du_an: Path) -> dict | None:
    try:
        d = doc_json(Path(du_an) / TAY, {})
    except ValueError:
        return None
    return d if isinstance(d, dict) and d.get("plan") and (Path(du_an) / canh.DOCS / d["plan"]).is_file() else None


def loi_nhan(du_an: Path) -> str:
    if not (d := tu_chinh(du_an)):
        return ""
    bo = f" Người dùng đã bỏ: {', '.join(d['bo'][:12])}; đừng đưa lại." if d.get("bo") else ""
    return (f"\nNgười dùng đã tự chỉnh bản dựng trong Mebo: {d['video']}, kế hoạch Project/Docs/{d['plan']}. Nếu chưa có bản nào mới hơn thì plan.csv chính là nó: làm tiếp từ đó, đừng dựng lại từ bản cũ. "
            f"Dòng có giu=x là người dùng đã chỉnh: giữ nguyên track, file, in, out, toc, hinh, fx, chuyen, chu, kieu, trừ khi ghi chú của họ nói tới. Giữ cột giu, lopdb và mọi cột khác. Chỉnh màu thì chỉ đổi cột lut, và chỉnh cả đoạn mới thêm chưa có lut.{bo}")


def chua_mau(du_an: Path, plan: str) -> list[str]:
    """Clip người dùng tự thêm sau khi AI đã làm màu: phim có màu mà riêng clip đó thì chưa."""
    ds = [d for d in canh._doc(Path(du_an) / canh.DOCS / plan) if d["track"].upper().startswith("V1")]
    return [Path(d["file"]).stem for d in ds if (d.get("giu") or "").strip() and not (d.get("lut") or "").strip()] if any((d.get("lut") or "").strip() for d in ds) else []


def mat(du_an: Path, plan: str) -> list[str]:
    """Tên các đoạn người dùng đã chỉnh mà bản mới hơn của AI không còn giữ đúng."""
    d, docs = tu_chinh(du_an), Path(du_an) / canh.DOCS
    if not d or d["plan"] == plan:
        return []

    def loi(x):  # phụ đề gom trong file: so theo lời, để AI đổi tên file thì không bị coi là mất
        c = x.get("chu") or ""
        return (docs / c[1:]).read_text("utf-8-sig", "replace").replace("\r", "") if c.startswith("@") and (docs / c[1:]).is_file() else c

    def khoa(x):
        return {(t, _tim(docs, x["file"]), round(canh._so(x.get("in")), 2), round(canh._so(x.get("out")), 2), round(canh._so(x.get("toc"), 1), 3), *((*(" ".join(sorted((x.get(k) or "").split())) for k in ("hinh", "fx", "kieu")), x.get("chuyen") or "", loi(x)) if t[0] == "V" else ())) for t in x["track"].upper().split("+")}

    def lop(p):  # âm lượng cả lớp, mỗi lớp lấy ở dòng đầu có ghi
        ra = {}
        for x in canh._doc(docs / p):
            for t in (x.get("track") or "").upper().split("+"):
                if t[:1] == "A" and x.get("lopdb"):
                    ra.setdefault(t, x["lopdb"])
        return ra
    moi = set().union(*[khoa(x) for x in canh._doc(docs / plan) if x.get("track") and x.get("file")])
    sau = lop(plan)
    return [f"âm lượng lớp {t}" for t, v in lop(d["plan"]).items() if sau.get(t) != v] + [canh._ten(x.get("note") or "") or PureWindowsPath(x["file"]).stem for x in canh._doc(docs / d["plan"]) if x.get("giu") and x.get("track") and x.get("file") and not khoa(x) <= moi]


def doc_lut(du_an: Path, lut: str) -> dict | None:
    """{"n": cỡ, "so": [r, g, b...]} từ file .cube, để màn xem hiện đúng màu của bản dựng."""
    try:
        chu = _tim(Path(du_an) / canh.DOCS, lut).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    n = re.search(r"^\s*LUT_3D_SIZE\s+(\d+)", chu, re.M)
    so = [x for d in chu.splitlines() if re.match(r"\s*[-+.\d]", d) for x in d.split()]
    try:
        so = [round(float(x), 5) for x in so]
    except ValueError:
        return None
    return {"n": int(n[1]), "so": so} if n and 2 <= int(n[1]) <= 65 and len(so) == int(n[1]) ** 3 * 3 else None


# --- Tạo phim từ bản đã chỉnh ---
def tao_phim(du_an: Path, ban: dict, lenh, huy) -> str:
    """Ra bản mới Edit_00N, bản cũ còn nguyên. plan.csv chỉ đổi khi phim đã xong. lenh(plan, ra, fps, cỡ) chạy tới khi xong."""
    du_an = Path(du_an)
    if loi := kiem(ban):
        raise LoiDung(loi)
    docs, ten = du_an / canh.DOCS, ten_moi(du_an)
    if thieu := [t for t in dict.fromkeys(c["tep"] for c in ban["clip"]) if t not in ban["tep"]]:
        ban = {**ban, "tep": {**ban["tep"], **thong_tin(du_an, thieu, Fraction(*ban["fps"]))}}
    truoc = doc_plan(du_an, ban["plan"], Fraction(*ban["fps"]))["clip"]
    plan, tam = docs / f"plan_{ten}.csv", du_an / APP / "dang-dung.mp4"
    ghi_plan(ban, plan)
    try:
        lenh(plan, tam, f"{ban['fps'][0]}/{ban['fps'][1]}", f"{ban['w']}x{ban['h']}")
        if huy() or not tam.is_file():
            raise LoiDung("Đã hủy, bản nháp vẫn còn")
        (du_an / "Export/Preview").mkdir(parents=True, exist_ok=True)
        ghi_tay(du_an, ten, ban, truoc)
        os.replace(tam, du_an / f"Export/Preview/{ten}.mp4")
    except BaseException:
        plan.unlink(missing_ok=True)
        for d in (".srt", ".tu.json"):
            (docs / f"phu-de_{ten}{d}").unlink(missing_ok=True)
        tam.unlink(missing_ok=True)
        raise
    goc = Path(ban["nguon"]).stem
    if ban["plan"] == "plan.csv" and goc.lower().startswith("edit_") and not (docs / f"plan_{goc}.csv").exists():  # bản cũ chưa có kế hoạch riêng thì giữ cho nó một bản
        (docs / f"plan_{goc}.csv").write_bytes((docs / "plan.csv").read_bytes())
    nhap = docs / "plan.csv.tam"
    nhap.write_bytes(plan.read_bytes())
    os.replace(nhap, docs / "plan.csv")
    if any(la_pd(c) for c in ban["clip"]):  # phụ đề người dùng vừa sửa trong màn dựng là bản đã soát
        phude.luu(du_an, cau_pd(ban)[0])
    bo_nhap(du_an)
    return f"Export/Preview/{ten}.mp4"
