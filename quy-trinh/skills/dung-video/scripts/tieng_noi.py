"""tieng_noi.py - lang | nghe | srt | gan: khoảng lặng, chép lời và phụ đề. Chỉ đọc source, không sửa file nào của người dùng.
Auto Editor và faster-whisper nằm ở đâu thì app Mebo ghi trong Project/Docs/app/cong-cu.json; chạy ngoài app thì tự tìm."""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess as sp
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

RA = "tieng-noi"
MUC = {"vua": dict(le=.2, cat=.5), "gat": dict(le=.06, cat=.25)}  # le: chừa quanh lời; cat: lặng ngắn hơn mức này thì giữ


def docs() -> Path:
    for p in (Path.cwd(), *Path.cwd().parents):
        if (p / "Project/Docs").is_dir():
            return p / "Project/Docs"
    sys.exit("LOI: chay tu folder du an (can co Project/Docs)")


def chay(cmd, **k):
    return sp.run([str(x) for x in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=sp.DEVNULL, **k)


def doc_json(p, mac_dinh=None):
    try:
        return json.loads(Path(p).read_text("utf-8-sig"))
    except (OSError, ValueError):
        return mac_dinh


def ghi(p: Path, chu: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name(p.name + ".tam")
    t.write_text(chu, encoding="utf-8", newline="\n")
    os.replace(t, p)


def cong_cu() -> dict:
    return doc_json(docs() / "app/cong-cu.json") or {"auto_editor": shutil.which("auto-editor"), "whisper": None}


def noi_ghi(f: Path, duoi: str) -> Path:
    return docs() / RA / f"{f.stem}-{hashlib.md5(str(f).lower().encode()).hexdigest()[:6]}.{duoi}.json"


def dau(f: Path) -> list:
    s = f.stat()
    return [s.st_size, s.st_mtime_ns]


def files(ds) -> list[Path]:
    ra = [Path(x).resolve() for x in ds]
    if thieu := [str(p) for p in ra if not p.is_file()]:
        sys.exit("LOI: khong thay " + ", ".join(thieu))
    return ra


def thong_tin(f: Path) -> dict:
    r = chay(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,avg_frame_rate", "-of", "json", f])
    j = json.loads(r.stdout or "{}")
    ds = j.get("streams") or []
    v = next((s for s in ds if s.get("codec_type") == "video" and not str(s.get("avg_frame_rate", "0/0")).startswith("0/")), None)
    return dict(dai=float((j.get("format") or {}).get("duration") or 0), tieng=any(s.get("codec_type") == "audio" for s in ds), fps=Fraction(v["avg_frame_rate"]) if v else Fraction(30))


# --- Khoảng lặng ---
def tu_v1(d: dict, fps: Fraction) -> list[list[float]]:
    """Các đoạn giữ lại, theo giây. Tốc độ 0 hoặc 99999 nghĩa là cắt."""
    tb = Fraction(str(d["timebase"])) if d.get("timebase") else fps
    return [[float(a / tb), float(b / tb)] for a, b, v in d["chunks"] if v not in (0, 99999) and b > a]


def bang_auto_editor(exe: str, f: Path, muc: str, fps: Fraction) -> list[list[float]] | None:
    m = MUC[muc]
    with tempfile.TemporaryDirectory() as t:
        ra = Path(t) / "a.v1"
        try:
            chay([exe, f, "--edit", "audio:threshold=4%", "--margin", f"{m['le']}s", "--smooth", f"{m['cat']}s,0.1s", "--export", "v1", "--no-open", "-q", "-o", ra], cwd=t, timeout=900)
            return tu_v1(json.loads(ra.read_text("utf-8")), fps)
        except (OSError, ValueError, KeyError, TypeError, sp.TimeoutExpired) as e:
            print(f"Auto Editor khong chay duoc ({str(e)[:120]}), dung FFmpeg", file=sys.stderr)
            return None


def bang_ffmpeg(f: Path, muc: str, dai: float) -> list[list[float]]:
    m = MUC[muc]
    e = chay(["ffmpeg", "-hide_banner", "-nostdin", "-i", f, "-vn", "-af", "volumedetect", "-f", "null", "-"]).stderr
    tb = re.search(r"mean_volume: (-?[\d.]+)", e)
    nguong = min(-25, max(-50, float(tb[1]) - 10)) if tb else -40
    e = chay(["ffmpeg", "-hide_banner", "-nostdin", "-i", f, "-vn", "-af", f"silencedetect=n={nguong}dB:d={m['cat'] + 2 * m['le']}", "-f", "null", "-"]).stderr
    a = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", e)]
    b = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
    giu, tu = [], 0.0
    for x, y in zip(a, b + [dai]):
        den = min(dai, x + m["le"]) if x > .05 else 0
        if den - tu > .1:
            giu.append([tu, den])
        tu = y - m["le"] if y < dai - .05 else dai
    if dai - tu > .1:
        giu.append([tu, dai])
    return giu


def lang(o):
    exe = cong_cu().get("auto_editor")
    for f in files(o.file):
        tt = thong_tin(f)
        if not tt["tieng"]:
            print(f"{f.name}: khong co tieng, bo qua")
            continue
        giu = bang_auto_editor(exe, f, o.muc, tt["fps"]) if exe else None
        cach = "FFmpeg" if giu is None else "Auto Editor"
        giu = bang_ffmpeg(f, o.muc, tt["dai"]) if giu is None else giu
        giu = [[round(a, 3), round(min(b, tt["dai"] or b), 3)] for a, b in giu]
        ghi(noi_ghi(f, "lang"), json.dumps(dict(file=str(f), muc=o.muc, cach=cach, dai=tt["dai"], giu=giu), ensure_ascii=False))
        con = sum(b - a for a, b in giu)
        print(f"{f.name}: {cach}, giu {len(giu)} doan, {con:.1f}/{tt['dai']:.1f}s: " + " ".join(f"{a:.2f}-{b:.2f}" for a, b in giu))


# --- Chép lời ---
def da_nghe(f: Path) -> dict | None:
    d = doc_json(noi_ghi(f, "loi"))
    return d if d and d.get("dau") == dau(f) else None


def nghe_het(ds: list[Path]) -> None:
    ds = [f for f in dict.fromkeys(ds) if not da_nghe(f) and thong_tin(f)["tieng"]]
    if not ds:
        return
    w = cong_cu().get("whisper")
    if not w:
        sys.exit("LOI: may nay chua co faster-whisper. Nguoi dung bam Tai va cai o tab Kich ban hoac Cai dat; dung tu cai")
    mt = {**os.environ, "HF_HUB_OFFLINE": "1", **({"PYTHONPATH": w["lib"]} if w.get("lib") else {})}
    with tempfile.TemporaryDirectory() as t:
        viec = Path(t) / "viec.json"
        viec.write_text(json.dumps(dict(w=w, ds=[[str(f), str(noi_ghi(f, "loi")), dau(f)] for f in ds])), encoding="utf-8")
        r = sp.run([w["python"], "-X", "utf8", str(Path(__file__).resolve()), "_nghe", str(viec)], env=mt, stdin=sp.DEVNULL)
    if r.returncode:
        sys.exit("LOI: faster-whisper dung giua chung")


def nghe(o):
    fs = files(o.file)
    nghe_het(fs)
    for f in fs:
        d = da_nghe(f)
        print(f"== {f.name}: " + ("khong co tieng" if not d else f"{d['ngon_ngu']}, {len(d['cau'])} cau"))
        for c in (d or {}).get("cau", []):
            print(f"{c['tu']:.2f}-{c['den']:.2f} {c['chu']}")


def _nghe(o):
    """Chạy trong Python có faster-whisper. Từng đoạn một: gộp đoạn nhanh hơn nhưng mất chữ khi lời bị lặp."""
    v = json.loads(Path(o.viec).read_text("utf-8"))
    w = v["w"]
    for p in w.get("dll") or []:
        os.add_dll_directory(p)
        os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
    from faster_whisper import WhisperModel

    def mo(tb):
        return WhisperModel(w["model"], device=tb, compute_type="float16" if tb == "cuda" else "int8", cpu_threads=min(8, os.cpu_count() or 4))

    def mot(m, f, tb):
        k = dict(vad_filter=True, condition_on_previous_text=False, word_timestamps=True, beam_size=5 if tb == "cuda" else 1)
        doan, i = m.transcribe(f, **k)
        if i.language_probability < .6 and i.language != "vi":  # đoán không chắc: người dùng Mebo hầu hết nói tiếng Việt
            doan, i = m.transcribe(f, language="vi", **k)
        return dict(ngon_ngu=i.language, cau=[dict(tu=round(s.start, 3), den=round(s.end, 3), chu=s.text.strip(),
                                                   tung=[[round(x.start, 3), round(x.end, 3), x.word.strip()] for x in s.words or []]) for s in doan])
    tb = w.get("thiet_bi") or "cpu"
    m = None
    for f, ra, d in v["ds"]:
        try:
            m = m or mo(tb)
            kq = mot(m, f, tb)
        except (RuntimeError, ValueError) as e:  # thiếu thư viện CUDA, hoặc app khác đang dùng hết bộ nhớ card
            if tb == "cpu":
                raise
            print(f"Card khong chay duoc ({str(e)[:100]}), dung CPU", file=sys.stderr)
            tb = "cpu"
            m = mo(tb)
            kq = mot(m, f, tb)
        ghi(Path(ra), json.dumps(dict(file=f, dau=d, **kq), ensure_ascii=False))


# --- Phụ đề ---
def moc(t: float) -> str:
    n = max(0, round(t * 1000))
    return f"{n // 3600000:02}:{n // 60000 % 60:02}:{n // 1000 % 60:02},{n % 1000:03}"


def _giay(x: str) -> float:
    h, m, s = x.replace(",", ".").split(":")
    return round(int(h) * 3600 + int(m) * 60 + float(s), 3)


def doc_srt(chu: str) -> list[tuple[float, float, str]]:
    ra = []
    for k in re.split(r"\n\s*\n", chu.replace("\r", "").strip("\ufeff\n ")):
        d = k.split("\n")
        i = next((i for i, x in enumerate(d[:2]) if "-->" in x), None)
        m = re.match(r"\s*(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)", d[i]) if i is not None else None
        if m and (loi := "\n".join(x.strip() for x in d[i + 1:] if x.strip())) and _giay(m[2]) > _giay(m[1]):
            ra.append((_giay(m[1]), _giay(m[2]), loi))
    return sorted(ra)


def viet_srt(ds) -> str:
    return "\n".join(f"{i}\n{moc(a)} --> {moc(b)}\n{c}\n" for i, (a, b, c) in enumerate(ds, 1))


ANH_TRONG = bytes.fromhex("89504e470d0a1a0a0000000d494844520000000200000002080600000072b60d240000000b4944415478da636040070000120001e4558de70000000049454e44ae426082")  # hình 2x2 trong suốt: chữ và lớp hiệu ứng trong plan đều trỏ vào anh/trong.png


def bung(f: Path) -> list[tuple[float, float, str, str]]:
    """Dòng plan có chu=@phu-de.srt: từng câu [đầu, cuối, lời, giây bắt đầu của từng từ]. Mốc từng từ nằm ở file .tu.json cạnh nó, chỉ dùng khi còn khớp lời."""
    f, tu = Path(f), doc_json(Path(f).with_suffix(".tu.json")) or []
    chu, ra = f.read_bytes().decode("utf-8-sig", "replace"), []
    tu = [x for x in tu if isinstance(x, list) and len(x) == 3]
    for a, b, loi in doc_srt(chu):
        t, w = [x for x in tu if a - .05 <= x[0] < b], loi.split()
        ra.append((a, b, loi, ",".join(f"{max(0, x[0] - a):.3f}".rstrip("0").rstrip(".") or "0" for x in t) if [str(x[2]) for x in t] == w else ""))
    return ra


def gom(tu: list[list], dai: int) -> list[tuple[float, float, str]]:
    """Từng từ [đầu, cuối, chữ, số clip] trên phim thành các dòng: ngắt ở cuối câu, chỗ nghỉ, chỗ cắt cảnh hoặc khi đủ dài."""
    ra, nay = [], []

    def co():
        return len(" ".join(y[2] for y in nay))

    def xong():
        if nay:
            ra.append([nay[0][0], nay[-1][1], " ".join(x[2] for x in nay)])
            nay.clear()
    for x in tu:
        if nay and (x[0] - nay[-1][1] > .6 or co() + 1 + len(x[2]) > dai or x[3] != nay[-1][3]):
            xong()
        nay.append(x)
        if re.search(r"[.!?…]$", x[2]) or (x[2].endswith(",") and co() > dai * .6):
            xong()
    xong()
    for i, c in enumerate(ra):  # để kịp đọc, nhưng không đè lên dòng sau
        c[1] = max(c[1], c[0] + .8)
        if i + 1 < len(ra):
            c[1] = min(c[1], ra[i + 1][0])
    return [tuple(c) for c in ra if c[1] - c[0] > .05]


def srt(o):
    plan = Path(o.plan).resolve()
    with open(plan, encoding="utf-8-sig", newline="") as h:
        hang = [{k: (v or "").strip() for k, v in d.items() if isinstance(k, str) and not isinstance(v, list)} for d in csv.DictReader(h)]
    duoi, ds = {}, []
    for i, r in enumerate(hang):  # chỗ đặt tính như vedit.py build
        p, tr = plan.parent / r["file"], [t for t in r["track"].upper().split("+") if t]
        a = float(r.get("in") or 0)
        b = float(r["out"]) if r.get("out") else thong_tin(p)["dai"]
        dat = float(r["start"]) if r.get("start") else duoi.get(tr[0], 0.0)
        toc = float(r.get("toc") or 1)
        for t in tr:
            duoi[t] = dat + (b - a) / abs(toc)
        if o.track.upper() in tr and toc > 0:  # doan tua nguoc khong co loi nghe duoc
            ds.append((p.resolve(), a, b, dat, i, toc))
    if not ds:
        sys.exit(f"LOI: plan khong co clip nao tren {o.track}")
    nghe_het([p for p, *_ in ds])
    tu = []
    for p, a, b, dat, i, toc in ds:
        for c in (da_nghe(p) or {"cau": []})["cau"]:
            for x, y, w in c["tung"] or [[c["tu"], c["den"], c["chu"]]]:
                if w and a <= (x + y) / 2 < b:
                    tu.append([dat + (max(x, a) - a) / toc, dat + (min(y, b) - a) / toc, w, i])
    dong = gom(sorted(tu, key=lambda x: x[0]), o.dai)
    ghi(Path(o.out), viet_srt(dong))
    ghi(Path(o.out).with_suffix(".tu.json"), json.dumps([[round(x[0], 3), round(x[1], 3), x[2]] for x in tu], ensure_ascii=False))
    print(f"{o.out}: {len(dong)} dong. Whisper co the nghe nham hoac bia chu cho chi co nhac: xoa dong vo ly, sua ten rieng theo kich ban, roi de nguoi dung soat")


def nhip(x: str) -> Fraction:
    """29.97 thành 30000/1001, như vedit.py."""
    f = Fraction(x)
    n = round(f)
    return Fraction(n * 1000, 1001) if n and abs(f - Fraction(n * 1000, 1001)) < Fraction(1, 200) else f


def gan(o):
    """Phụ đề thành một lớp hình trong suốt dài bằng phim, đặt trên cùng trong plan."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    app, goc = docs() / "app", Path(o.srt).read_bytes()
    if app.is_dir() and (doc_json(app / "phu-de-soat.json") or {}).get("md5") != hashlib.md5(goc.replace(b"\r\n", b"\n")).hexdigest():
        sys.exit("LOI: nguoi dung chua soat phu de nay trong app. Dung o cong duyet de ho soat, dung lach")
    w, h = map(int, o.size.split("x"))
    fps, ds = nhip(o.fps), doc_srt(goc.decode("utf-8-sig"))
    if not ds:
        sys.exit("LOI: file phu de khong co dong nao")
    px, y, tong = o.px or (w // 17 if h > w else h // 20), o.y or (.76 if h > w else .9), round(Fraction(str(o.sec)) * fps)

    def ngat(loi, f):
        dong = []
        for d in loi.split("\n"):
            nay = ""
            for tu in d.split():
                if nay and f.getlength(f"{nay} {tu}") > w * .84:
                    dong.append(nay)
                    nay = tu
                else:
                    nay = f"{nay} {tu}".strip()
            dong.append(nay)
        return dong

    def hinh(loi, ra):
        co = px
        while len(dong := ngat(loi, f := ImageFont.truetype(o.font, co))) > 2 and co > px * .6:
            co = int(co * .92)
        loi, k, nen = "\n".join(dong), dict(font=f, spacing=co // 4, align="center"), Image.new("RGBA", (w, h), (0, 0, 0, 0))
        b = ImageDraw.Draw(nen).multiline_textbbox((0, 0), loi, **k)
        cho, den = (w / 2 - (b[0] + b[2]) / 2, h * y - b[3]), (0, 0, 0, 210)
        bong = nen.copy()
        ImageDraw.Draw(bong).multiline_text(cho, loi, fill=den, stroke_width=max(1, co // 22), stroke_fill=den, **k)
        im = Image.alpha_composite(nen, bong.filter(ImageFilter.GaussianBlur(max(1, co // 14))))
        ImageDraw.Draw(im).multiline_text(cho, loi, fill="white", stroke_width=max(1, co // 28), stroke_fill=den, **k)
        im.save(ra)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(t / "trong.png")
        dong, cur = [], 0
        for i, (a, b, loi) in enumerate(ds):
            a, b = max(cur, round(a * fps)), min(tong, round(b * fps))
            if b <= a:
                continue
            if a > cur:
                dong.append(("trong.png", a - cur))
            hinh(loi, t / f"{i}.png")
            dong.append((f"{i}.png", b - a))
            cur = b
        if cur < tong:
            dong.append(("trong.png", tong - cur))
        ra = Path(o.out).resolve()
        ra.parent.mkdir(parents=True, exist_ok=True)
        # đẩy từng khung theo đúng số đếm, vì danh sách ghép của FFmpeg làm tròn mốc và lệch khung
        p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                      "-pix_fmt", "yuva444p10le", str(ra)], stdin=sp.PIPE)
        try:
            for ten, n in dong:
                with Image.open(t / ten) as im:
                    khung = im.convert("RGBA").tobytes()
                for _ in range(n):
                    p.stdin.write(khung)
            p.stdin.close()
        except OSError:
            pass
        if p.wait():
            sys.exit("LOI: ffmpeg khong ghi duoc lop phu de")
    print(f"OK {o.out}: {len(ds)} dong. Dat tren track V cao nhat, start 0")


def main():
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(required=True)

    def lenh(f, giup, *ts):
        q = s.add_parser(f.__name__, help=giup)
        q.set_defaults(f=f)
        for a, k in ts:
            q.add_argument(a, **k)
    ds = ("file", dict(nargs="+"))
    lenh(lang, "moc giu lai sau khi bo khoang lang, chi in ra va ghi json", ds, ("--muc", dict(choices=list(MUC), default="vua")))
    lenh(nghe, "chep loi tung clip, co moc giay", ds)
    lenh(srt, "phu de theo plan, tu loi da nghe", ("plan", {}), ("out", {}), ("--track", dict(default="A1", help="track co loi noi")),
         ("--dai", dict(type=int, default=42, help="so chu toi da moi dong; video doc nen 28")))
    lenh(gan, "phu de da soat thanh lop hinh trong suot", ("srt", {}), ("out", {}), ("--font", dict(required=True)), ("--size", dict(default="1920x1080")), ("--fps", dict(default="30")),
         ("--sec", dict(type=float, required=True, help="do dai phim")), ("--px", dict(type=int)), ("--y", dict(type=float, help="0 tren, 1 duoi")))
    lenh(_nghe, "app tu goi", ("viec", {}))
    o = p.parse_args()
    o.f(o)


if __name__ == "__main__":
    main()
