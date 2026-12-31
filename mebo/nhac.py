"""Nhạc của dự án: nhận file người dùng đưa, đọc và kiểm những gì AI viết ra.

Mebo không tải nhạc. Phần ra mạng ở đây chỉ hỏi xem link nghe thử còn mở được không, và chỉ hỏi các trang trong TRANG."""
import hashlib
import math
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote, urlsplit

from .tep import doc_json, ghi_json

THU_MUC, NGHE, NHAC = "Project/Docs/nhac", "Export/Preview/nhac", "Sound/Music"
DUOI = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}
IT_NHAT = 20
TRANG = {"youtube.com", "youtu.be", "music.youtube.com", "open.spotify.com", "music.apple.com", "soundcloud.com", "mixkit.co", "pixabay.com", "incompetech.com"}
AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class LoiNhac(Exception):
    pass


# --- File người dùng đưa vào ---
def _giai_ma_duoc(p: Path) -> bool:
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-t", "5", "-i", str(p), "-map", "0:a:0", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                       capture_output=True, creationflags=AN)
    return r.returncode == 0 and len(r.stdout) > 8000


def _bam(p: Path) -> str:
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _chep(p: Path, kho: Path) -> str:
    """Tên file trong kho. Cùng nội dung thì dùng lại, khác nội dung mà trùng tên thì đánh số."""
    co = p.stat().st_size
    for q in kho.iterdir():
        if q.is_file() and q.stat().st_size == co and _bam(q) == _bam(p):
            return q.name
    den, i = kho / p.name, 2
    while den.exists():
        den, i = kho / f"{p.stem} ({i}){p.suffix}", i + 1
    tam = den.with_name(den.name + ".tam")
    try:
        shutil.copyfile(p, tam)
        os.replace(tam, den)
    finally:
        tam.unlink(missing_ok=True)
    return den.name


def them(du_an: Path, files: list[str]) -> dict:
    kho = Path(du_an) / NHAC
    kho.mkdir(parents=True, exist_ok=True)
    xong, loi = [], []
    for p in map(Path, files):
        try:
            if not p.is_file():
                loi.append([p.name, "không thấy file"])
            elif p.suffix.lower() not in DUOI:
                loi.append([p.name, "không phải file nhạc Mebo đọc được"])
            elif not _giai_ma_duoc(p):
                loi.append([p.name, "file bị hỏng hoặc bị khóa bản quyền"])
            else:
                xong.append(_chep(p, kho))
        except OSError as e:
            loi.append([p.name, f"không chép được: {e.strerror or e}"])
    return {"xong": list(dict.fromkeys(xong)), "loi": loi}


def trong_brief(chu) -> list[str]:
    """File nhạc có thật mà người dùng ghi ở ô Nhạc của brief, mỗi dòng một file hoặc folder."""
    ra = []
    for x in str(chu or "").splitlines():
        p = Path(x.strip().strip('"'))
        try:
            if p.is_absolute():
                ra += [p] if p.is_file() else sorted(p.iterdir()) if p.is_dir() else []
        except OSError:
            continue
    return [str(p) for p in ra if p.suffix.lower() in DUOI]


@lru_cache(maxsize=512)
def _dai(p: str, co: int, luc: int) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True, creationflags=AN)
    try:
        return round(float(r.stdout), 1)
    except ValueError:
        return 0


def cac_file(du_an: Path) -> list[dict]:
    kho = Path(du_an) / NHAC
    ds = sorted((p for p in kho.iterdir() if p.is_file() and p.suffix.lower() in DUOI), key=lambda p: p.name.lower()) if kho.is_dir() else []
    return [{"file": f"{NHAC}/{p.name}", "ten": p.stem, "dai": _dai(str(p), s.st_size, s.st_mtime_ns)} for p in ds for s in [p.stat()]]


# --- Những gì AI viết ra ---
def _so(x) -> float:
    x = float(x)
    if not math.isfinite(x):
        raise ValueError
    return x


def _json(du_an: Path, ten: str):
    try:
        return doc_json(Path(du_an) / THU_MUC / ten, None)
    except (ValueError, OSError):
        return None


def _thu(ham, mac_dinh):
    try:
        return ham()
    except (ValueError, TypeError, KeyError, AttributeError):
        return mac_dinh


def _cam_xuc(d) -> dict | None:
    doan = [{"tu": _so(x["tu"]), "den": _so(x["den"]), "ten": str(x.get("ten") or ""), "cam_giac": str(x.get("cam_giac") or ""),
             "muc": min(5, max(1, _so(x["muc"]))), "lang": bool(x.get("lang"))} for x in d["doan"]]
    dai = _so(d["dai"])
    return {"dai": dai, "dinh": _so(d["dinh"]), "chuong": [_so(x) for x in d.get("chuong") or []], "doan": doan} if doan and dai > 0 else None


def _la_https(u: str) -> bool:
    try:
        p = urlsplit(u)
        return p.scheme == "https" and bool(p.hostname) and "@" not in p.netloc and not any(c.isspace() for c in u)
    except ValueError:
        return False


def _bai(d) -> list[dict]:
    """Bài có tên, bỏ bài trùng."""
    ra = {}
    for x in d["bai"]:
        b = {k: str(x.get(k) or "").strip() for k in ("ten", "nguoi", "nhom", "hop", "link", "giay_phep")}
        if b["ten"]:
            ra.setdefault((b["ten"].casefold(), b["nguoi"].casefold()), {**b, "link": b["link"] if _la_https(b["link"]) else ""})
    return list(ra.values())


def _phuong_an(du_an: Path, d, duong, do=None) -> list[dict]:
    do = do if isinstance(do, dict) else {}
    duong, ra = duong if isinstance(duong, dict) else {}, []
    for x in d["phuong_an"]:
        i = str(x["id"])
        if not re.fullmatch(r"[a-z0-9]{1,12}", i) or not x["dat"]:
            raise ValueError
        v = f"{NGHE}/{i}.mp4"
        ra.append({"id": i, "ten": str(x.get("ten") or i), "ghi": str(x.get("ghi") or ""), "bai": list(dict.fromkeys(Path(str(y["file"])).stem for y in x["dat"])),
                   "deu": list(dict.fromkeys(Path(str(y["file"])).stem for y in x["dat"] if isinstance(do.get(str(y["file"])), dict) and do[str(y["file"])].get("phang"))),
                   "video": v if (Path(du_an) / v).is_file() else None, "duong": _thu(lambda: [_so(z) for z in duong.get(i) or []], [])})
    return ra


def doc(du_an: Path) -> dict:
    hong = _json(du_an, "link-hong.json")
    hong = {x for x in hong if isinstance(x, str)} if isinstance(hong, list) else set()
    return {"cam_xuc": _thu(lambda: _cam_xuc(_json(du_an, "cam-xuc.json")), None),
            "goi_y": [{**b, "link": "" if b["link"] in hong else b["link"]} for b in _thu(lambda: _bai(_json(du_an, "goi-y.json")), [])],
            "file": cac_file(du_an), "gan": _thu(lambda: {str(k): [str(x) for x in v] for k, v in (_json(du_an, "gan.json") or {}).items()}, {}),
            "phuong_an": _thu(lambda: _phuong_an(du_an, _json(du_an, "phuong-an.json"), _json(du_an, "duong.json"), _json(du_an, "do.json")), [])}


def gan(du_an: Path, files: list[str], chon: dict, phan: list[dict]) -> str:
    """Ghi bài nào dùng cho phần nào, trả lời nhắn cho AI. Bài không chọn phần thì AI tự chọn."""
    co = {p["ten"]: p["canh"] for p in phan}
    d = {f: [t for t in co if t in (chon or {}).get(f, [])] for f in files}
    ghi_json(Path(du_an) / THU_MUC / "gan.json", d)
    dong = [f"- {f}" + (": dùng cho " + "; ".join(f"phần «{t}» ({', '.join(co[t])})" for t in d[f]) if d[f] else ": bạn tự chọn phần hợp" if any(d.values()) else "") for f in files]
    return "\n".join(dong) + ("\nPhần người dùng đã chọn cho bài nào là quyết định: cả 3 phương án đều đặt bài đó ở đúng phần đó, chỉ khác đoạn lấy trong bài, chỗ vào và cách nối. "
                              "Một phần có nhiều bài thì mỗi phương án thử một bài. Phần chưa có bài thì bạn chọn trong các bài còn lại." if any(d.values()) else "")


def kiem(du_an: Path, buoc: str, thuong_mai: bool) -> None:
    """Kết quả AI gửi về đã đủ để người dùng chọn chưa."""
    if not _thu(lambda: _cam_xuc(_json(du_an, "cam-xuc.json")), None):
        raise LoiNhac("chưa có đường cảm xúc của phim")
    if buoc == "goi_y":
        if cac_file(du_an) and not (Path(du_an) / THU_MUC / "goi-y.json").exists():
            return  # người dùng có nhạc sẵn thì không cần tìm bài
        ds = [b for b in _thu(lambda: _bai(_json(du_an, "goi-y.json")), []) if b["link"]]
        if len(ds) < IT_NHAT:
            raise LoiNhac(f"mới có {len(ds)} bài gợi ý khác nhau có link, cần ít nhất {IT_NHAT}")
        if thuong_mai and any(not b["giay_phep"] for b in ds):
            raise LoiNhac("dự án thương mại nhưng có bài chưa ghi giấy phép")
        return
    pa = _thu(lambda: _phuong_an(du_an, _json(du_an, "phuong-an.json"), None), [])
    if len(pa) != 3 or len({x["id"] for x in pa}) != 3:
        raise LoiNhac("chưa đủ 3 phương án nhạc")
    tu = (Path(du_an) / THU_MUC / "phuong-an.json").stat().st_mtime
    if any(not x["video"] or (Path(du_an) / x["video"]).stat().st_mtime < tu - 1 for x in pa):
        raise LoiNhac("chưa ghép xong 3 bản nghe thử")


# --- Link nghe thử ---
CHUYEN = "vertexaisearch.cloud.google.com"  # Gemini chỉ thấy link chuyển hướng của Google, không thấy địa chỉ thật


class _DungLai(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def _toi_dau(u: str) -> str:
    """Google bảo link này dẫn tới đâu. Không mở trang đó."""
    try:
        with urllib.request.build_opener(_DungLai).open(u, timeout=8):
            return ""
    except urllib.error.HTTPError as e:
        return e.headers.get("Location") or "" if 300 <= e.code < 400 else ""


def giai_link(du_an: Path, mo=_toi_dau) -> None:
    d = _json(du_an, "goi-y.json")
    ds = _thu(lambda: [b for b in d["bai"] if _la_https(str(b.get("link") or "")) and urlsplit(b["link"]).hostname == CHUYEN], [])
    if not ds:
        return

    def that(u):
        try:
            den = mo(u)
        except (OSError, ValueError):
            return ""
        return den if _la_https(den) and urlsplit(den).hostname != CHUYEN else ""
    with ThreadPoolExecutor(8) as ex:
        for b, u in zip(ds, list(ex.map(that, [b["link"] for b in ds]))):
            b["link"] = u
    ghi_json(Path(du_an) / THU_MUC / "goi-y.json", d)


def _trang(u: str) -> str | None:
    if not _la_https(u):
        return None
    try:
        p = urlsplit(u)
        ten = re.sub(r"^(www|m)\.", "", p.hostname.lower())
        return ten if ten in TRANG and p.port in (None, 443) else None
    except ValueError:
        return None


class _ChiTrangQuen(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, newurl) if _trang(newurl) else None


def _mo(u: str) -> int:
    try:
        with urllib.request.build_opener(_ChiTrangQuen).open(u, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def kiem_link(ds: list[str], mo=_mo) -> set[str]:
    """Những link chắc chắn đã hỏng. Không hỏi được thì coi như còn dùng được."""
    def hong(u):
        yt = _trang(u) in ("youtube.com", "youtu.be", "music.youtube.com")
        try:
            return mo(f"https://www.youtube.com/oembed?format=json&url={quote(u, safe='')}" if yt else u) in ((400, 404) if yt else (404, 410))
        except (OSError, ValueError):
            return False
    ds = [u for u in dict.fromkeys(ds) if _trang(u)]
    with ThreadPoolExecutor(8) as ex:
        return {u for u, h in zip(ds, ex.map(hong, ds)) if h}
