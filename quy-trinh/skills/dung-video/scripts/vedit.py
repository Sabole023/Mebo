"""vedit.py - scan | soi | prep | convert | card | beat | lut | build | layers | preview | match | export | pace | qc | xong   (Python 3.10+, FFmpeg 5.1+)
pip install opentimelineio otio-fcp-adapter pillow numpy"""
import argparse, csv, hashlib, json, math, os, re, shutil, statistics, subprocess as sp, sys, tempfile, threading, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from fractions import Fraction
from pathlib import Path, PureWindowsPath
from types import SimpleNamespace
from urllib.parse import unquote

VID = {".mp4", ".mov", ".mkv", ".mxf", ".avi", ".mts", ".m4v", ".webm"}
AUD = {".wav", ".mp3", ".m4a", ".aac", ".flac"}
SYNC = "aresample=async=1:first_pts=0"  # tieng bat dau muon hon hinh thi chen lang, khong keo som len
CLEAN = {  # cot clean: lam sach tieng. Moi do bang so, chua co ai nghe xac nhan
    "nhe": "highpass=f=100,afftdn=nr=12:nf=-32:tn=1,lowpass=f=9000,acompressor=threshold=-26dB:ratio=3:attack=5:release=150",
    "san": "highpass=f=150,afftdn=nr=20:nf=-30:tn=1,lowpass=f=4500",
    "xa": "highpass=f=180,afftdn=nr=18:nf=-30:tn=1,lowpass=f=3500,acompressor=threshold=-30dB:ratio=4:attack=5:release=200,aecho=0.8:0.7:70|160:0.35|0.2"}

def run(cmd, cwd=None):
    r = sp.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    if r.returncode: sys.exit(f"LOI: {' '.join(map(str, cmd))[:400]}\n{r.stderr[-1500:]}")
    return r.stdout, r.stderr

def ff(*a, cwd=None): return run(["ffmpeg", "-hide_banner", "-nostdin", "-y", *a], cwd)

MAY = {"f": None, "luc": 0.0}; KHOA = threading.Lock()  # tien do cho app Mebo doc; khong chay trong app thi khong ghi gi

def noi_app(*ds):  # folder rieng cua app trong du an chua plan, hoac chua noi dang dung
    for p in (*ds, Path.cwd()):
        for q in (Path(p).resolve(), *Path(p).resolve().parents):
            if (q / "Project/Docs/app").is_dir(): return q / "Project/Docs/app"

def may(viec, xong, tong):  # khong bao gio lam hong lenh chinh
    with KHOA:
        if not MAY["f"] or time.time() - MAY["luc"] < .3 and xong < tong: return
        try:
            f = MAY["f"]; f.parent.mkdir(exist_ok=True); t = f.with_name(f"{f.stem}.{os.getpid()}.tam")
            t.write_text(json.dumps(dict(lenh=f.stem, viec=viec, xong=round(xong, 2), tong=round(tong, 2), luc=time.time(), pid=os.getpid())), encoding="utf-8"); os.replace(t, f); MAY["luc"] = time.time()
        except OSError: pass

def ff_theo(viec, giay, *a, cwd=None):  # nhu ff, va bao da nen toi giay thu may
    with tempfile.TemporaryFile() as e:
        p = sp.Popen([str(x) for x in ("ffmpeg", "-hide_banner", "-nostdin", "-y", "-progress", "pipe:1", "-stats_period", "0.5", *a)], stdout=sp.PIPE, stderr=e, text=True, encoding="utf-8", errors="replace", cwd=cwd)
        with p.stdout:
            for x in p.stdout:
                if m := re.match(r"out_time_us=(\d+)", x): may(viec, min(giay, int(m[1]) / 1e6), giay)
        if p.wait(): e.seek(0); sys.exit(f"LOI: ffmpeg {viec}\n" + e.read().decode("utf-8", "replace")[-1500:])

# do ngay 27/12/2026 tren 4 loai canh: VMAF tu -0,8 (chuyen dong nhanh) den +2,0 so voi x264 slow cung bitrate; spatial-aq lam canh nhanh kem di
NEN = {"nvidia": ["-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-multipass", "qres", "-temporal-aq", 1, "-rc-lookahead", 32, "-bf", 4, "-b_ref_mode", "middle"],
       "intel": ["-c:v", "h264_qsv", "-preset", "slow", "-look_ahead", 1, "-look_ahead_depth", 40, "-bf", 4],
       "amd": ["-c:v", "h264_amf", "-usage", "transcoding", "-quality", "quality", "-rc", "vbr_peak"]}  # theo thu tu uu tien; amd chua thu tren card that
GIAI = ["-hwaccel", "d3d11va"] if os.name == "nt" else []  # giai ma bang card; may khong co thi FFmpeg tu ve CPU
CARD = []

def co_card():  # nen that vai khung voi tung loai card: co card ma driver tu choi thi cung coi nhu khong co
    thu = lambda c: not sp.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i", "color=s=640x360:r=30:d=0.3", *map(str, c), "-b:v", "1M", "-maxrate", "2M", "-bufsize", "2M", "-pix_fmt", "nv12", "-f", "null", "-"], capture_output=True).returncode
    if not CARD: CARD.append(next((k for k, c in NEN.items() if thu(c)), None))
    return CARD[0]

def do_card(o): print(co_card() or "khong")

def so_luong(n):  # may yeu (duoi 6 nhan hoac duoi 12 GB RAM) thi lam it viec cung luc hon
    if os.name != "nt": return n
    import ctypes
    r = (ctypes.c_ulonglong * 8)(); r[0] = 64; ctypes.windll.kernel32.GlobalMemoryStatusEx(r)
    return max(1, n // 2) if (os.cpu_count() or 1) < 6 or 0 < r[1] / 2**30 < 11.5 else n

def dung_card(o, app):  # Cai dat cua Mebo: "ky" la nen bang CPU nhu cu
    chon = getattr(o, "card", None)
    if not chon:
        try: chon = "khong" if app and (app / "ban-cuoi.txt").read_text("utf-8").strip() == "ky" else "auto"
        except OSError: chon = "auto"
    return co_card() if chon == "auto" else None

def nhin_ro(*ds):  # Mebo dang o "Chat luong cao nhat": bang hinh khung to hon, ton token hon
    try: return (noi_app(*ds) / "che-do.txt").read_text("utf-8").strip() == "chat_luong"
    except (OSError, TypeError): return False

def don_kho(kho, dung, toi_da=10 * 10**9):  # bo doan lau khong dung nhat; doan vua dung trong mot gio co the dang duoc lenh khac doc
    ds = sorted(((p.stat(), p) for p in kho.iterdir() if p.suffix in (".mp4", ".mov", ".wav")), key=lambda x: x[0].st_mtime); tong = sum(a.st_size for a, _ in ds)
    for a, p in ds:
        if time.time() - a.st_mtime < 3600 or p.stem in dung: continue
        if tong > toi_da or p.name.startswith("tam-"):
            try: p.unlink(); tong -= a.st_size
            except OSError: pass

GIONG = {"giong": 18, "giong-manh": 26}  # clean cho loi noi: so dB nen duoc ha, do tu chinh doan do
RO = "equalizer=f=300:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=3,deesser=i=0.3,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.9"

def giam_nen(x, giam, sr=48000, N=1024, H=256):  # x: kenh x mau. Do nen o luc lang nhat trong 4 giay quanh moi giay, roi giam kieu Wiener
    import numpy as np
    w = np.sqrt(np.hanning(N + 1)[:N]); pad = np.pad(x, ((0, 0), (N, 2 * N))); T = (pad.shape[1] - N) // H + 1
    X = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(pad, N, 1)[:, ::H][:, :T] * w, axis=2); P = (np.abs(X) ** 2).mean(0)
    k = 9; c = np.cumsum(np.pad(P, ((k // 2 + 1, k // 2), (0, 0)), "edge"), 0); S = (c[k:] - c[:-k]) / k; L, b = 4 * sr // H, sr // H
    nen = [np.percentile(S[max(0, m - L // 2):m + L // 2 + 1], 12, axis=0) * 1.5 for m in range(0, T, b)]
    nen = np.array([np.convolve(np.pad(r, 2, "edge"), np.ones(5) / 5, "valid") for r in nen])
    i = np.minimum(np.arange(T) / b, len(nen) - 1); a = i.astype(int); f = (i - a)[:, None]; nen = nen[a] * (1 - f) + nen[np.minimum(a + 1, len(nen) - 1)] * f + 1e-12
    G, truoc = np.empty_like(P), np.zeros(P.shape[1])
    for t in range(T): xi = .96 * truoc / nen[t] + .04 * np.maximum(P[t] / nen[t] - 1, 0); G[t] = xi / (1 + xi); truoc = G[t] ** 2 * P[t]
    Y = np.fft.irfft(X * np.maximum(G, 10 ** (-giam / 20)), axis=2) * w; y, tong = np.zeros(pad.shape), np.zeros(pad.shape[1])
    for t in range(T): y[:, t * H:t * H + N] += Y[:, t]; tong[t * H:t * H + N] += w * w
    return (y / np.maximum(tong, 1e-3))[:, N:N + x.shape[1]]

def loc_giong(p, a, b, muc, out):  # doan a-b cua p thanh wav: ha nen, cho giong ro, do to giu nhu cu
    import numpy as np
    kenh = min(2, int((probe(p)["a"] or {}).get("channels") or 1)); dau = max(0.0, a - 4)
    def ong(cmd, vao=None):
        r = sp.run(["ffmpeg", "-v", "error", "-nostdin" if vao is None else "-y", *map(str, cmd)], input=vao, capture_output=True, **({"stdin": sp.DEVNULL} if vao is None else {}))
        if r.returncode: sys.exit("LOI loc giong: " + r.stderr.decode("utf-8", "replace")[-400:])
        return np.frombuffer(r.stdout, np.float32).reshape(-1, kenh).T.astype(float) if r.stdout else None
    tho = ["-f", "f32le", "-ar", 48000, "-ac", kenh]
    x = ong(["-ss", f"{dau:.3f}", "-i", p, "-t", f"{b + 4 - dau:.3f}", "-map", "0:a:0", "-af", SYNC + ",highpass=f=90", *tho, "-"])
    if x is None or x.shape[1] < 4096: sys.exit(f"LOI: {p} khong co tieng o doan nay")
    y = giam_nen(x, GIONG[muc]); z = ong([*tho, "-i", "-", "-af", RO, *tho, "-"], y.T.astype("f4").tobytes())
    def to(v): n = v.shape[1] // 2400 * 2400; return np.percentile(np.sqrt((v[:, :n].reshape(len(v), -1, 2400) ** 2).mean((0, 2))), 95) + 1e-9
    z = z * min(8.0, to(y) / to(z)); z *= min(1.0, .95 / (np.abs(z).max() + 1e-9)); s = round((a - dau) * 48000); n = round((b - a) * 48000)
    z = np.pad(z[:, s:s + n], ((0, 0), (0, max(0, n - max(0, z.shape[1] - s))))); ong([*tho, "-i", "-", "-c:a", "pcm_s16le", out], z.T.astype("f4").tobytes())

def locgiong(o):  # nghe thu mot doan da loc
    loc_giong(o.file, o.start, o.end or probe(o.file)["dur"], o.muc, o.out); print("OK", o.out)

def rate(s):  # 29.97 -> 30000/1001
    f = Fraction(str(s)); n = round(f)
    return Fraction(n * 1000, 1001) if n and abs(f - Fraction(n * 1000, 1001)) < Fraction(1, 200) else f

def probe(p):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p])[0])
    v = next((s for s in j["streams"] if s["codec_type"] == "video" and not s["disposition"].get("attached_pic")), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    d = dict(dur=float(j["format"].get("duration", 0)), v=v, a=a, tc="", fps=None, w=0, h=0, rot=0, vfr=False)
    tags = j["format"].get("tags", {}); m = re.search(r"src_fps=([\d.]+)", tags.get("comment", ""))
    d["src"] = float(m[1]) if m else None; d["made"] = tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time", "")
    for s in [j["format"], *j["streams"]]: d["tc"] = d["tc"] or s.get("tags", {}).get("timecode", "")
    if v:
        avg = Fraction(v["avg_frame_rate"]) if not v["avg_frame_rate"].endswith("/0") else Fraction(0)
        r = Fraction(v["r_frame_rate"])
        d.update(w=v["width"], h=v["height"], fps=rate(avg or r), vfr=bool(avg) and abs(avg - r) / r > 0.001)
        d["rot"] = next((int(x["rotation"]) for x in v.get("side_data_list", []) if "rotation" in x), 0)
        if d["rot"] % 180: d["w"], d["h"] = d["h"], d["w"]
    return d

def tenbit(v): return bool(re.search(r"(10|12)(le|be)", v.get("pix_fmt", "")))

def flags(d, fps=None):
    v, out = d["v"], []
    if not v: return out
    if v["codec_name"] == "h264" and (tenbit(v) or "422" in v["pix_fmt"] or "444" in v["pix_fmt"]): out.append("CONVERT:h264-10bit/422")
    if v["codec_name"] == "hevc" and "420" not in v["pix_fmt"]: out.append("CONVERT:hevc-422/444")
    if v["codec_name"] in ("av1", "vp9"): out.append("CHECK:" + v["codec_name"])
    if d["vfr"]: out.append("CONVERT:vfr")
    if fps and d["fps"] < fps * Fraction(9, 10): out.append("LOWFPS")
    if fps and d["fps"] != fps: out.append(f"CONVERT:fps {float(d['fps']):.3f}")
    if v.get("color_transfer") in ("arib-std-b67", "smpte2084"): out.append("HDR:" + v["color_transfer"])
    if not d["a"]: out.append("no-audio")
    return out

def bang9(p, tu, dai, o, out):
    """Anh 3x3 tu 9 moc trong doan [tu, tu + dai], moi o rong `o`. Tra ve stderr co so do mo."""
    ins = [x for k in range(9) for x in ("-ss", f"{tu + dai * (k + .4) / 9:.3f}", "-i", p)]
    fc = "".join(f"[{k}:v:0]trim=end_frame=1,setpts=PTS-STARTPTS,scale=426:-2,setsar=1,format=yuvj420p[s{k}];" for k in range(9))
    nho = "" if o == 426 else f",scale={3 * o}:-2"  # do blur truoc khi thu nho, de so duoc voi cac lan quet cu
    return ff(*ins, "-filter_complex", fc + "".join(f"[s{k}]" for k in range(9)) + "concat=n=9,blurdetect,tile=3x3" + nho, "-frames:v", 1, out)[1]

def soi(o):
    """Nhin ky mot clip: 9 khung co lon trong doan --tu den --den."""
    d = probe(Path(o.file)); den = o.den or d["dur"]
    if not d["v"] or not 0 <= o.tu < den <= d["dur"] + .1: sys.exit(f"LOI: can 0 <= --tu < --den <= {d['dur']:.2f} va file phai co hinh")
    Path(o.out).parent.mkdir(parents=True, exist_ok=True); bang9(Path(o.file), o.tu, den - o.tu, 426, o.out)
    print("anh:", o.out)

def scan(o):
    out = Path(o.out); (out / "sheets").mkdir(parents=True, exist_ok=True); so, khoa = out / "dau.json", out / "dang-quet"
    def cho():
        try: return time.time() - khoa.stat().st_mtime < 60
        except OSError: return False
    if cho(): print("app dang quet san, cho lay ket qua")
    while cho(): time.sleep(.5)
    files = sorted(x for s in map(Path, o.src) for x in ([s.resolve()] if s.is_file() else s.resolve().rglob("*")) if x.suffix.lower() in VID | AUD and out.resolve() not in x.resolve().parents)
    dau = {str(p): [p.stat().st_size, p.stat().st_mtime_ns, o.o] for p in files}
    try: cu = json.loads(so.read_text("utf-8"))
    except (OSError, ValueError): cu = dict(dau={}, fps=None, anh={})
    if cu["dau"] == dau and cu["fps"] == o.fps and (out / "inventory.csv").exists(): print(f"{len(files)} file, da co san ->", out / "inventory.csv"); nhom(out); khop_tieng(out); return
    xong = []; khoa.touch()
    def one(job):
        r = quet(job); xong.append(1); may("quet", len(xong), len(files))
        try: khoa.touch()
        except OSError: pass
        return r
    def quet(job):
        i, p = job
        try: d = probe(p)
        except SystemExit: return dict(file=p, flags="BROKEN")
        r = dict(file=p, sec=round(d["dur"], 2), w=d["w"], h=d["h"], fps=round(float(d["fps"] or 0), 3), tc=d["tc"], made=d["made"],
                 mb=round(p.stat().st_size / 1e6, 1), flags=" ".join(flags(d, rate(o.fps) if o.fps else None)))
        a = cu["anh"].get(str(p))
        if d["v"] and a and cu["dau"].get(str(p)) == dau[str(p)] and (out / "sheets" / a[0]).exists():
            r.update(codec=d["v"]["codec_name"], pix=d["v"].get("pix_fmt"), transfer=d["v"].get("color_transfer", "?"), sheet=a[0], blur=a[1])
        elif d["v"]:  # nhay toi 9 moc, khong giai ma ca clip
            r.update(codec=d["v"]["codec_name"], pix=d["v"].get("pix_fmt"), transfer=d["v"].get("color_transfer", "?"))
            sheet = out / "sheets" / f"{i:04d}_{p.stem}.jpg"
            if sheet.name in giu: sheet = sheet.with_name(f"{i:04d}_{p.stem}_{hashlib.md5(str(p).encode()).hexdigest()[:4]}.jpg")
            try:
                e = bang9(p, 0, d["dur"], o.o, sheet)
                m = re.findall(r"blur mean: ([\d.]+)", e); r.update(blur=m[-1] if m else "", sheet=sheet.name)
            except SystemExit: r["flags"] += " NO-SHEET"
        return r
    giu = {a[0] for p, a in cu["anh"].items() if cu["dau"].get(p) == dau.get(p)}  # anh con dung cua lan quet truoc
    try:
        with ThreadPoolExecutor(so_luong(4)) as ex: rows = list(ex.map(one, enumerate(files, 1)))
    finally: khoa.unlink(missing_ok=True)
    cols = "file sec w h fps codec pix transfer tc made mb blur flags sheet rotate tag take verdict reason ma ma_phu".split()
    with open(out / "inventory.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    so.write_text(json.dumps(dict(dau=dau, fps=o.fps, anh={str(r["file"]): [r["sheet"], r["blur"]] for r in rows if r.get("sheet")})), encoding="utf-8")
    print(f"{len(rows)} file, {sum(r.get('sec', 0) for r in rows)/60:.1f} phut ->", out / "inventory.csv"); nhom(out, True); khop_tieng(out, True)

def dau_hinh(anh):
    """Khung dau, giua, cuoi cua anh quet, thu nho con 16x9 diem mau."""
    n = sp.run(["ffmpeg", "-v", "error", "-i", str(anh), "-vf", "scale=48:27:flags=area", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, stdin=sp.DEVNULL).stdout
    return [[n[((k // 3 * 9 + y) * 48 + k % 3 * 16) * 3:][:48] for y in range(9)] for k in (0, 4, 8)] if len(n) == 48 * 27 * 3 else []

def khop(a, b, x, y):
    """He so tuong quan cua hai khung khi lech nhau (x, y) o: 1 la giong het, khong phu thuoc sang toi."""
    d, c = max(0, x) * 3, (16 + min(0, x)) * 3
    u = [v for i in range(max(0, y), min(9, 9 + y)) for v in a[i][d:c]]; w = [v for i in range(max(0, y), min(9, 9 + y)) for v in b[i - y][d - x * 3:c - x * 3]]
    m, n = sum(u) / len(u), sum(w) / len(w); u = [v - m for v in u]; w = [v - n for v in w]; s = math.sqrt(math.sumprod(u, u) * math.sumprod(w, w))
    return math.sumprod(u, w) / s if s > 9 * len(u) else 0  # khung tron thi khong ket luan

def giong(a, b):
    """Cung canh, cung goc. Do tren clip gia: cung goc tu 0.76, canh khac cao nhat 0.71; dat 0.8 vi sot thi AI con gop, gom nham thi AI de bo qua."""
    if not a or not b or max(khop(u, w, 0, 0) for u in a for w in b) < .4: return False
    return statistics.median(max(khop(u, w, x, y) for w in b for x in (-1, 0, 1) for y in (-1, 0, 1)) for u in a) >= .8

def nhom(out, lai=False):
    """nhom.csv: may gom clip giong nhau, de AI chi xem ky mot clip dai dien moi nhom. Loi thi thoi, AI xem het nhu cu."""
    f = out / "nhom.csv"
    if f.exists() and not lai: print("nhom clip giong nhau ->", f); return
    try:
        with open(out / "inventory.csv", encoding="utf-8-sig", newline="") as h: rows = [r for r in csv.DictReader(h) if r.get("sheet")]
        with ThreadPoolExecutor(so_luong(4)) as ex: dau = list(ex.map(lambda r: dau_hinh(out / "sheets" / r["sheet"]), rows))
        def xa(a, b):  # khac ngay thi la canh khac
            try: return abs((datetime.fromisoformat(a["made"].replace("Z", "+00:00")).replace(tzinfo=None) - datetime.fromisoformat(b["made"].replace("Z", "+00:00")).replace(tzinfo=None)).total_seconds()) > 43200
            except (ValueError, KeyError, AttributeError): return False
        goc, ra = [], []
        for i, r in enumerate(rows):  # chi so voi dai dien, khong noi day chuyen
            g = next((k for k, j in enumerate(goc) if not xa(rows[j], r) and giong(dau[j], dau[i])), None)
            if g is None: goc.append(i); g = len(goc) - 1
            ra.append(g)
        phu = [i for i, g in enumerate(ra) if goc[g] != i]; (out / "nhom").mkdir(exist_ok=True)
        for x in (out / "nhom").glob("bang-*.jpg"): x.unlink()
        cho = {}
        for k in range(0, len(phu), 24):  # khung giua cua cac clip con lai, co danh so
            t, ten = phu[k:k + 24], out / "nhom" / f"bang-{k // 24 + 1}.jpg"
            fc = "".join(f"[{n}:v]crop=iw/3:ih/3:iw/3:ih/3,scale=236:132:force_original_aspect_ratio=decrease,pad=240:136:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuvj420p,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text={k + n + 1}:fontsize=26:fontcolor=white:box=1:boxcolor=black:boxborderw=5:x=6:y=6[s{n}];" for n in range(len(t)))
            ff(*[x for i in t for x in ("-i", out / "sheets" / rows[i]["sheet"])], "-filter_complex", fc + "".join(f"[s{n}]" for n in range(len(t))) + f"concat=n={len(t)},tile=6x{-(-len(t) // 6)}", "-frames:v", 1, ten)
            cho.update({i: (k + n + 1, f"nhom/{ten.name}") for n, i in enumerate(t)})
        with open(f, "w", newline="", encoding="utf-8-sig") as h:
            w = csv.writer(h); w.writerow(["nhom", "dai_dien", "file", "so", "anh"])
            for g in range(len(goc)): w.writerows([g + 1, "x" if goc[g] == i else "", r["file"], *cho.get(i, ("", "sheets/" + r["sheet"]))] for i, r in enumerate(rows) if ra[i] == g)
        print(f"{len(rows)} clip co hinh, {len(goc)} nhom ->", f)
    except (Exception, SystemExit) as e: f.unlink(missing_ok=True); print("khong gom duoc nhom:", str(e)[:200])

def dac_tieng(p, sr=8000, N=512, H=80):
    """Tieng cua file thanh 16 dai tan, 100 khung moi giay: chi giu cho dang to len hay nho di, nen khong phu thuoc mic, do to va do vang. Khong co tieng thi None."""
    import numpy as np
    x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(p), "-map", "0:a:0", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    if len(x) < sr * 2 or abs(x).max() < 1e-3: return None
    x = np.concatenate([np.zeros(N // 2, np.float32), x, np.zeros(N // 2, np.float32)]); n = (len(x) - N) // H + 1; w = np.hanning(N).astype(np.float32); f = np.fft.rfftfreq(N, 1 / sr)
    b = np.geomspace(200, 3800, 17); B = np.stack([(f >= i) & (f < j) for i, j in zip(b, b[1:])]).astype(np.float32); B /= np.maximum(B.sum(1, keepdims=True), 1); e = []
    for i in range(0, n, 4096): k = np.arange(i, min(n, i + 4096)); e.append(np.abs(np.fft.rfft(x[k[:, None] * H + np.arange(N)] * w, axis=1)).astype(np.float32) ** 2 @ B.T)
    e = np.log(np.concatenate(e) + 1e-7); g = np.zeros_like(e); g[5:] = e[5:] - e[:-5]; g = np.clip(g / (g.std(0) + 1e-6), -3, 3); return g - g.mean(0)

def lech_tieng(v, a, it=300):
    """(lech, khop, hon): giay trong a ung voi giay 0 cua v; do giong 0..1; hon cho giong thu nhi may lan. Do 31/12/2026: cap dung khop 0.38 den 0.69, hon 1.9 lan; cap sai duoi 0.27 va 1.1."""
    import numpy as np
    n = 1 << math.ceil(math.log2(len(v) + len(a))); c = np.zeros(n // 2 + 1, np.complex128)
    for k in range(v.shape[1]): c += np.fft.rfft(a[:, k], n) * np.conj(np.fft.rfft(v[:, k], n))
    c = np.fft.irfft(c, n); c = np.concatenate([c[-(len(v) - 1):], c[:len(a)]]); off = np.arange(-(len(v) - 1), len(a))
    ea, ev = (np.concatenate([[0], np.cumsum((x ** 2).sum(1, dtype=float))]) for x in (a, v)); s, e = np.clip(off, 0, len(a)), np.clip(off + len(v), 0, len(a)); L = e - s
    c = c / np.sqrt(np.maximum(ea[e] - ea[s], ea[-1] / len(a) * L * .3 + 1) * np.maximum(ev[e - off] - ev[s - off], ev[-1] / len(v) * L * .3 + 1)); c[L < min(it, len(v), len(a))] = 0
    i = int(c.argmax()); d = c.copy(); d[max(0, i - 60):i + 61] = 0; m = c[i - 1] - 2 * c[i] + c[i + 1] if 0 < i < len(c) - 1 else 0
    return (off[i] + (.5 * (c[i - 1] - c[i + 1]) / m if m else 0)) / 100, float(c[i]), float(c[i] / max(d.max(), 1e-9))

def khop_tieng(out, lai=False):
    """khop-tieng.csv: file ghi am roi nao thu cung luc voi video nao, va lech bao nhieu. Loi thi thoi, AI tu doi chieu nhu cu."""
    f = out / "khop-tieng.csv"
    if f.exists() and not lai: print("khop tieng thu roi ->", f); return
    try:
        with open(out / "inventory.csv", encoding="utf-8-sig", newline="") as h: rows = [r for r in csv.DictReader(h) if float(r.get("sec") or 0) >= 3]
        A, X = [r for r in rows if Path(r["file"]).suffix.lower() in AUD and float(r["sec"]) >= 5], [r for r in rows if Path(r["file"]).suffix.lower() in VID]
        if not A or not X: f.unlink(missing_ok=True); return
        with ThreadPoolExecutor(so_luong(4)) as ex: am = [(r, d) for r, d in zip(A, ex.map(lambda r: dac_tieng(r["file"]), A)) if d is not None]
        def mot(r):
            v = dac_tieng(r["file"]); ra = []
            for g, d in am if v is not None else []:
                lech, giong_, hon = lech_tieng(v[:60000], d)
                if giong_ < .3 or hon < 1.4: continue
                troi = 0  # hai may chay lech nhip nhau: do lai rieng phan cuoi
                if len(v) > 9000 and (x := lech_tieng(v[-3000:], d))[1] >= .3: troi = x[0] - (len(v) - 3000) / 100 - lech
                dau, cuoi = max(0, -lech), min(float(r["sec"]), float(g["sec"]) - lech)
                if cuoi - dau >= 1: ra.append([r["file"], g["file"], f"{lech:.3f}", f"{dau:.2f}", f"{cuoi:.2f}", f"{giong_:.2f}", f"{troi * 1000:.0f}" if .02 < abs(troi) < 1 else ""])
            return ra
        with ThreadPoolExecutor(so_luong(4)) as ex: ra = [x for ds in ex.map(mot, X) for x in ds]
        with open(f, "w", newline="", encoding="utf-8-sig") as h: w = csv.writer(h); w.writerow(["video", "tieng", "lech", "dau", "cuoi", "khop", "troi_ms"]); w.writerows(ra)
        print(f"{len(ra)} cap video va tieng thu roi khop nhau ->", f)
    except (Exception, SystemExit) as e: f.unlink(missing_ok=True); print("khong khop duoc tieng:", str(e)[:200])

def convert(o):
    d = probe(o.file); fps = rate(o.fps); cut = (["-ss", o.start] if o.start else []) + (["-to", o.end] if o.end else [])
    out = Path(o.out)
    if out.resolve() == Path(o.file).resolve(): sys.exit("LOI: khong ghi de file goc")
    if d["v"] and (tenbit(d["v"]) or o.dnx):
        c = ["-c:v", "dnxhd", "-profile:v", "dnxhr_hqx", "-pix_fmt", "yuv422p10le"]
    else: c = ["-c:v", "libx264", "-crf", 16, "-preset", "fast", "-g", 15, "-pix_fmt", "yuv420p"]
    W, H = map(int, o.fill.split("x")) if o.fill else (d["w"], d["h"]) if not o.rotate % 180 else (d["h"], d["w"])
    f = f"{W}:{H}" if o.fill or o.zoom > 1 else ""; big = f"{round(W * o.zoom)}:{round(H * o.zoom)}"
    crop = f"scale={big}:force_original_aspect_ratio=increase:flags=lanczos,crop={f}:(iw-ow)*{o.cx}:(ih-oh)*{o.cy},setsar=1," if f else ""
    if o.slow > 1:  # du frame thi giu frame that, thieu thi hoa frame ke nhau
        crop += f"setpts={o.slow}*PTS," + (f"minterpolate=fps={fps}:mi_mode=blend," if d["fps"] and d["fps"] / Fraction(str(o.slow)) < fps * Fraction(9, 10) else "")
    push = ""
    if o.push:  # zoom so rat cham, phong to 3 lan truoc de khong rung
        n = max(1, float(((float(o.end) if o.end else d["dur"]) - float(o.start or 0)) * o.slow * float(fps))); z = f"1+{o.push}*min(on/{n:.0f},1)" if o.push > 0 else f"1+{-o.push}*(1-min(on/{n:.0f},1))"
        push = f",scale={W * 3}:{H * 3},zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={fps}"
    if out.suffix.lower() != ".mov": sys.exit("LOI: dau ra phai la .mov")
    sound = ["-map", "0:a:0", "-af", ",".join(x for x in (SYNC, CLEAN.get(o.clean, o.clean)) if x)] if d["a"] and o.slow <= 1 else []
    ff(*cut, "-i", o.file, "-map", "0:v:0", *sound, "-vf", {0: "", 90: "transpose=1,", 180: "hflip,vflip,", 270: "transpose=2,"}[o.rotate] + crop + f"fps={fps}:start_time=0" + push, *c, "-c:a", "pcm_s16le", "-ar", 48000,
       "-map_metadata", "0", "-metadata", "timecode=", "-metadata", f"comment=src_fps={float(d['fps'] or 0) if o.slow <= 1 else float(fps):.3f}", "-write_tmcd", 0, out)
    if not out.name.startswith("tmp_"): print(out, f"{out.stat().st_size/1e6:.0f} MB")

def prep(o):  # doi moi dong trong plan can doi (4 file mot luc), ghi plan moi canh plan cu; file da co thi bo qua
    plan, fps = Path(o.plan).resolve(), rate(o.fps); base, outd = plan.parent, Path(o.outdir); outd.mkdir(parents=True, exist_ok=True)
    new = base / Path(o.newplan).name
    if new == plan: sys.exit("LOI: plan moi phai khac ten plan cu")
    with open(plan, encoding="utf-8-sig", newline="") as f: rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    size, jobs, done, info, err = tuple(map(int, o.fill.split("x"))) if o.fill else None, {}, [], {}, []
    for i, r in enumerate(rows, 2):
        p = Path(r["file"]); p = p if p.is_absolute() else base / p
        if not p.exists(): err.append(f"dong {i}: khong thay {p}"); continue
        d = info[p] = info.get(p) or probe(p); num = lambda k, x: float(r.get(k) or x)
        T = r["track"].upper(); sound = T[0] == "A"; rot, zoom, slow, push = int(num("rotate", 0)), num("zoom", 1), num("slow", 1), num("push", 0)
        wh = (d["h"], d["w"]) if rot % 180 else (d["w"], d["h"]); pic = d["v"] and not sound and "a" not in d["v"].get("pix_fmt", "")[:4]
        giong = r.get("clean") if r.get("clean") in GIONG else None; clean = giong or CLEAN.get(r.get("clean", ""), r.get("clean") or None); a, b = num("in", 0), num("out", d["dur"])
        if clean and not giong and "=" not in clean: err.append(f"dong {i}: clean phai la {', '.join([*GIONG, *CLEAN])} hoac bo loc ffmpeg")
        if not 0 <= a < b <= d["dur"] + .5 / float(fps): err.append(f"dong {i}: in/out {a}-{b} ngoai file (dai {d['dur']:.3f}s)")
        if giong and not d["a"]: err.append(f"dong {i}: file khong co tieng de loc")
        if "A" in T and not d["a"]: err.append(f"dong {i}: file khong co tieng, chi ghi V1")
        if "A" in T and slow > 1: err.append(f"dong {i}: slow lam mat tieng, chi ghi V1 va them dong tieng rieng")
        fill = size and pic and abs(wh[0] / wh[1] - size[0] / size[1]) > .01
        if not (d["v"] or clean if sound else pic and (clean or rot or fill or zoom > 1 or slow > 1 or push or any(x.startswith("CONVERT") for x in flags(d, fps)))): done.append(r); continue
        s0, s1 = max(0, a - 1 / slow), min(d["dur"], b + 1 / slow)
        arg = dict(fps=o.fps, start=f"{s0:.3f}", end=f"{s1:.3f}", dnx=False, rotate=rot, fill=o.fill if fill else None, cx=num("cx", .5), cy=num("cy", .5), zoom=zoom, slow=slow, push=push, clean=clean)
        key = hashlib.md5(repr((str(p), p.stat().st_size, sound, sorted(arg.items(), key=str))).encode()).hexdigest()[:6]
        q = outd / f"{p.stem}_{int(a * 1000):06d}_{key}{'.wav' if sound else '.mov'}"; jobs[q] = (p, sound, arg)
        done.append({**r, "file": os.path.relpath(q.resolve(), base).replace("\\", "/"), "in": f"{(a - s0) * slow:.3f}", "out": f"{(b - s0) * slow:.3f}", **{k: "" for k in "rotate cx cy zoom slow push clean".split() if k in r}})
    def one(q):
        p, sound, arg = jobs[q]; t = q.with_name("tmp_" + q.name)
        if arg["clean"] in GIONG:
            w = t.with_suffix(".giong.wav"); loc_giong(p, float(arg["start"]), float(arg["end"]), arg["clean"], w)
            if sound: w.replace(t)
            else:
                h = t.with_name("tmp_h_" + q.name); convert(SimpleNamespace(file=p, out=h, **{**arg, "clean": None}))
                ff("-i", h, "-i", w, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-map_metadata", "0", "-write_tmcd", 0, t); h.unlink(); w.unlink()
        elif sound: ff("-ss", arg["start"], "-i", p, "-vn", "-af", ",".join(x for x in (SYNC, arg["clean"], "apad") if x), "-t", float(arg["end"]) - float(arg["start"]), "-c:a", "pcm_s16le", "-ar", 48000, t)
        else: convert(SimpleNamespace(file=p, out=t, **arg))
        t.replace(q)
    if err: sys.exit("LOI PLAN (chua doi file nao):\n" + "\n".join(err))
    todo = [q for q in jobs if not q.exists()]
    with ThreadPoolExecutor(so_luong(4)) as ex: list(ex.map(one, todo))
    with open(new, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, list(rows[0]), extrasaction="ignore"); w.writeheader(); w.writerows(done)
    print(f"OK {new}: doi {len(todo)} file, dung lai {len(jobs) - len(todo)}")

def card(o):  # placeholder (nen dac) hoac title (--alpha)
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    w, h = map(int, o.size.split("x")); im = Image.new("RGBA", (w, h), (0, 0, 0, 0) if o.alpha else (40, 40, 40, 255))
    px, g = o.px or h // 18, ImageDraw.Draw(im); parts = [(o.text, 1, o.font)] + ([(o.sub, .45, o.font2 or o.font)] if o.sub else [])
    while True:  # dong lon, roi dong nho ben duoi
        T = [(x.replace("\\n", "\n"), ImageFont.truetype(f, max(8, int(px * k))), dict(spacing=int(px * k) // 3, align="center")) for x, k, f in parts]
        B = [g.multiline_textbbox((0, 0), x, font=f, **k) for x, f, k in T]
        room = 2 * w * min(o.x, 1 - o.x) - w * .15
        if max(b[2] - b[0] for b in B) <= room or px < 12: break
        px = int(px * .9)
    gap = px // 2; y = h * o.y - (sum(b[3] - b[1] for b in B) + gap * (len(B) - 1)) / 2
    def draw(img, color):
        yy = y
        for (x, f, k), b in zip(T, B): ImageDraw.Draw(img).multiline_text((w * o.x - (b[2] + b[0]) / 2, yy - b[1]), x, font=f, fill=color, **k); yy += b[3] - b[1] + gap
    draw(im, "white")
    fade = min(o.fade, o.sec / 3) if o.alpha else 0
    if o.alpha:  # bong mem de doc duoc tren nen sang
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw(sh, (0, 0, 0, 200))
        sh = sh.filter(ImageFilter.GaussianBlur(max(2, px // 6))); im = Image.alpha_composite(Image.alpha_composite(sh, sh), im)
    vf = ["-vf", f"format=yuva444p10le,fade=in:d={fade}:alpha=1,fade=out:st={o.sec - fade}:d={fade}:alpha=1"] if fade else []
    with tempfile.TemporaryDirectory() as t:
        im.save(Path(t) / "c.png")
        c = ["-c:v", "prores_ks", "-profile:v", 4, "-pix_fmt", "yuva444p10le"] if o.alpha else ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
        ff("-loop", 1, "-framerate", rate(o.fps), "-i", Path(t) / "c.png", "-t", o.sec, *vf, *c, o.out)
    print(o.out)

def nhip(file):  # uoc luong nhip: thay doi pho theo thoi gian, roi khop luoi deu. Tra ve (BPM, giay phach dau, do ro, do dai)
    import numpy as np
    raw = sp.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(file), "-ac", "1", "-ar", "11025", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); hop = 110; fr = 11025 / hop; n = (len(x) - 1024) // hop
    if n < fr * 8: raise ValueError("nhac qua ngan de tim nhip")
    S = np.log1p(50 * np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 1024)[::hop][:n] * np.hanning(1024), axis=1)))
    e = np.maximum(0, np.diff(S, axis=0)).sum(1); e = np.maximum(0, e - np.convolve(e, np.ones(int(fr)) / int(fr), "same"))
    t = np.arange(len(e)); z = lambda bpm, k: (e * np.exp(-2j * np.pi * k * t * bpm / 60 / fr)).sum()
    score = lambda bpm: (abs(z(bpm, 1)) + .5 * abs(z(bpm, 2))) * np.exp(-.5 * (np.log2(bpm / 110) / .7) ** 2)
    bpm = max(np.arange(60, 180, .1), key=score); bpm = max(np.arange(bpm - .3, bpm + .3, .01), key=score); sc = score(bpm)
    ph = (-np.angle(z(bpm, 1)) / (2 * np.pi) % 1) * fr * 60 / bpm; T = 60 / bpm; t0 = (ph + 1) / fr + 512 / 11025; t0 -= int(t0 / T) * T; dur = len(x) / 11025
    return float(bpm), float(t0), float(sc / (e.sum() + 1e-9)), dur

def beat(o):
    try: bpm, t0, conf, dur = nhip(o.file)
    except ValueError as e: sys.exit(f"LOI: {e}")
    T = 60 / bpm
    print(f"~{bpm:.1f} BPM, phach dau {t0:.2f}s, moi phach {T:.3f}s, do ro {conf:.2f} ({'on' if conf > .25 else 'YEU: nghe va kiem tra lai'})")
    print("moc 4 phach:", " ".join(f"{t0 + k * T:.2f}" for k in range(0, int((dur - t0) / T), 4)))

def lut(o):  # chinh nhe trong Rec.709; exposure tinh bang stop, con lai -1..1
    n, W, L = 33, 2 ** o.exposure, [f'TITLE "{Path(o.out).stem}"', "LUT_3D_SIZE 33"]
    for b in range(n):
        for g in range(n):
            for r in range(n):
                x = [(c / (n - 1)) ** 2.4 * 2 ** o.exposure for c in (r, g, b)]
                x = [x[0] * (1 + .25 * o.temp + .1 * o.tint), x[1] * (1 - .15 * o.tint), x[2] * (1 - .25 * o.temp + .1 * o.tint)]
                x = [(c if c < .8 or W <= 1 else .8 + .2 * (1 - 2.718281828 ** (-(c - .8) * 5)) / (1 - 2.718281828 ** (-(W - .8) * 5))) ** (1 / 2.4) for c in x]
                x = [c + o.contrast * 1.6 * c * (1 - c) * (c - o.pivot) + .15 * (o.black * (1 - c) ** 3 + o.high * c ** 3) for c in x]
                y = .2126 * x[0] + .7152 * x[1] + .0722 * x[2]
                L.append(" ".join(f"{min(1, max(0, y + (c - y) * (1 + o.sat))):.6f}" for c in x))
    Path(o.out).write_text("\n".join(L) + "\n", encoding="ascii"); print(o.out)

def duong_muc(s):  # cot muc "2:0 2.5:-12": giay tu dau clip va dB cong them vao gain, noi thang giua cac moc
    d = [tuple(map(float, x.split(":"))) for x in s.split()]
    if any(len(x) != 2 for x in d) or any(b[0] <= a[0] for a, b in zip(d, d[1:])) or any(abs(v) > 99 for x in d for v in x[1:]): raise ValueError
    return d

def loc_muc(d):  # bieu thuc cho bo loc volume
    if not d: return ""
    x = f"{d[-1][1]}"
    for (t0, a), (t1, b) in reversed(list(zip(d, d[1:]))): x = f"if(lt(t,{t1}),{a}+(t-{t0})*{(b - a) / (t1 - t0):.6f},{x})"
    return f",volume=volume='pow(10,if(lt(t,{d[0][0]}),{d[0][1]},{x})/20)':eval=frame"

def loc_tieng(c, fps):  # bo loc cho mot dong tieng, dat dung cho tren phim
    d = float(c["n"] / fps); f = min(float(c["fade"] / fps) or .02, d / 2)
    return f"aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,afade=d={f},afade=t=out:st={d - f:.4f}:d={f},volume={c['gain']}dB{loc_muc(c['muc'])},adelay={round(c['at'] / fps * 1000)}:all=1"

def moc_am(c, fps):  # [(frame tu dau clip, dB)]: gain, muc, fade gop lai. Doc lon chia nho de phan mem nao noi moc cung ra gan nhu nhau
    n, d = c["n"], [(t * float(fps), v) for t, v in c["muc"]]
    def muc(x):
        if not d or x <= d[0][0]: return d[0][1] if d else 0
        for (a, u), (b, v) in zip(d, d[1:]):
            if x <= b: return u + (v - u) * (x - a) / (b - a)
        return d[-1][1]
    f = min(c["fade"], n // 2); X = {0, n, *(x for x, _ in d if 0 < x < n)}
    for (a, u), (b, v) in zip(d, d[1:]):
        k = math.ceil(abs(v - u) / 3); X |= {x for i in range(1, k) if 0 < (x := a + (b - a) * i / k) < n}
    X |= {x for i in range(5) for x in (f * i / 4, n - f * i / 4)} if f else set()
    def db(x):
        g = min(1, x / f, (n - x) / f) if f else 1
        return c["gain"] + muc(x) + 20 * math.log10(g) if g > 0 else -math.inf
    ds = sorted({round(x): db(round(x)) for x in X}.items())
    return ds[:1] if len({v for _, v in ds}) == 1 else ds

def tieng_san(L, fps, dir):  # XML chi tang duoc 12 dB: doan can hon thi xuat san thanh wav, khong co cho xuat thi bao
    for c in L:
        if max(v for _, v in moc_am(c, fps)) <= 12: continue
        if not dir: print(f"CANH BAO dong {c['row']}: am luong tren 12 dB, timeline chi giu duoc 12 dB"); continue
        Path(dir).mkdir(parents=True, exist_ok=True); q = Path(dir).resolve() / f"{c['p'].stem}_da chinh am luong_{c['row']}.wav"
        ff("-ss", float(c["a"] / fps), "-t", float(c["n"] / fps), "-i", c["p"], "-vn", "-af", loc_tieng({**c, "at": 0}, fps), "-c:a", "pcm_s24le", q)
        c.update(p=q, d=probe(q), a=0, end=c["n"], gain=0.0, muc=[], fade=0)

def hai_kenh(x):  # track tieng cua FCP7 XML chi co mot kenh: ghi kieu Premiere, hai track mot cap, neu khong nhac stereo thanh mono
    import copy
    from xml.etree import ElementTree as ET
    a = x.find(".//sequence/media/audio"); so = {}
    if a is None: return
    def them(e, *cap):
        for k, v in cap: ET.SubElement(e, k).text = str(v)
    for f in x.iter("file"):
        m = f.find("media/audio")
        if m is not None: so[f.get("id")] = int(m.get("kenh", 1)); m.attrib.clear(); them(ET.SubElement(m, "samplecharacteristics"), ("depth", 16), ("samplerate", 48000)); them(m, ("channelcount", so[f.get("id")]))
    goc = {c.get("id"): c for c in x.findall(".//sequence/media/video//clipitem") if c.find("file") is not None}
    for c in a.iter("clipitem"):  # clip tieng giong het clip hinh thi otio chi ghi lai id: chep day du ra, them id rieng
        if c.find("file") is None and c.get("id") in goc:
            for k, e in enumerate(copy.deepcopy([e for e in goc[c.get("id")] if e.tag not in ("filter", "marker", "link")])):
                if e.tag == "file": [e.remove(z) for z in list(e)]
                c.insert(k, e)
            c.set("id", c.get("id") + "-1")
    T = a.findall("track"); o = ET.Element("outputs")
    for i in (1, 2):
        g = ET.SubElement(o, "group"); them(g, ("index", i), ("numchannels", 1), ("downmix", 0)); them(ET.SubElement(g, "channel"), ("index", i))
    for i, t in enumerate(T):
        u = copy.deepcopy(t); a.insert(list(a).index(t) + 1, u)
        for k, e in enumerate((t, u)):
            e.attrib.update(currentExplodedTrackIndex=str(k), totalExplodedTrackCount="2", premiereTrackType="Stereo"); them(e, ("outputchannelindex", k + 1))
            for c in e.findall("clipitem"):
                f = c.find("file"); n = so.get(f.get("id"), 1); c.set("premiereChannelType", "stereo" if n > 1 else "mono")
                if k: c.set("id", c.get("id") + "-2"); [f.remove(z) for z in list(f)]
                them(ET.SubElement(c, "sourcetrack"), ("mediatype", "audio"), ("trackindex", 2 if k and n > 1 else 1))
        for j, (c, d) in enumerate(zip(t.findall("clipitem"), u.findall("clipitem")), 1):
            for e in (c, d):
                for k, r in enumerate((c, d), 1): them(ET.SubElement(e, "link"), ("linkclipref", r.get("id")), ("mediatype", "audio"), ("trackindex", 2 * i + k), ("clipindex", j), ("groupindex", 1))
    f = ET.Element("format"); them(ET.SubElement(f, "samplecharacteristics"), ("depth", 16), ("samplerate", 48000)); n = ET.Element("numOutputChannels"); n.text = "2"
    for k, e in enumerate((n, f, o)): a.insert(k, e)

def cdl(f):
    """LUT -> (slope, offset, power), do no: thu DaVinci nap duoc theo tung clip. LUT ma cach nay ta sai qua 8/255 thi tra None."""
    import numpy as np
    try:
        t = Path(f).read_text("utf-8", errors="replace"); n = int(re.search(r"(?m)^LUT_3D_SIZE\s+(\d+)", t)[1])
        if any([float(v) for v in m[1].split()] != [x] * 3 for k, x in (("MIN", 0), ("MAX", 1)) for m in [re.search(rf"(?m)^DOMAIN_{k}\s+(.+)$", t)] if m): return None
        L = np.array([x.split() for x in t.splitlines() if re.match(r"\s*[-+.\d]", x)], float).reshape(n, n, n, 3)  # [b][g][r]
    except (OSError, TypeError, ValueError): return None
    g = np.linspace(0, 1, n); k = np.arange(n); sop = []
    for y in L[k, k, k].T:
        m, tot = (y > .02) & (y < .98), None
        if m.sum() < 4: return None
        for p in np.arange(.4, 2.51, .01):
            (s, o), *_ = np.linalg.lstsq(np.c_[g[m], np.ones(m.sum())], y[m] ** (1 / p), rcond=None); e = np.abs(np.clip(g * s + o, 0, 1) ** p - y).max()
            if s > 0 and (tot is None or e < tot[0]): tot = e, s, o, p
        if not tot: return None
        sop.append(tot[1:])
    s, o, p = np.array(sop).T; j = np.unique(np.linspace(n // 8, n - 1 - n // 8, 9).round().astype(int)); b, gr, r = np.meshgrid(g[j], g[j], g[j], indexing="ij")
    Z = np.clip(np.stack([r, gr, b], -1) * s + o, 0, 1) ** p; l = (Z @ [.2126, .7152, .0722])[..., None]; Y = L[np.ix_(j, j, j)]
    lech = lambda v: np.abs(np.clip(l + (Z - l) * v, 0, 1) - Y); no = min(np.arange(0, 2.01, .01), key=lambda v: (lech(v) ** 2).mean())
    return None if lech(no).max() > 8 / 255 else ((s, o, p), float(no))

def ghi_fcpxml(out, ten, tr, fps, khung, where, tc, mau=None):  # cho DaVinci: doc FCP7 XML thi no bien moi track thanh mono, OTIO thi mat khung hinh va fps
    from urllib.parse import quote
    from xml.etree import ElementTree as ET
    g = lambda n: (lambda x: f"{x.numerator}/{x.denominator}s")(Fraction(n) / fps)
    x = ET.Element("fcpxml", version="1.9"); R = ET.SubElement(x, "resources"); co = {}
    dang = lambda i, w, h, f: ET.SubElement(R, "format", id=i, name="FFVideoFormatRateUndefined", frameDuration=f"{f.denominator}/{f.numerator}s", width=str(w), height=str(h))
    dang("r0", *khung, fps); ET.SubElement(R, "effect", id="r1", name="Cross Dissolve", uid="FxPlug:4731E73A-8DAC-4113-9A30-AE85B1761265")
    def nguon(c, cam=False):  # cam: khai rieng mot ban chi co hinh, vi DaVinci bo qua srcEnable va keo ca tieng theo
        ma = (c["p"], cam)
        if ma not in co:
            d, i = c["d"], f"r{len(R)}"; k = dict(id=i, name=c["p"].name, start=g(tc(c)), duration=g(c["end"]))
            if d["v"]: dang(i + "f", d["w"], d["h"], d["fps"]); k.update(hasVideo="1", format=i + "f")
            if d["a"] and not cam: k.update(hasAudio="1", audioSources="1", audioChannels=str(d["a"].get("channels", 1)))
            u = where(c["p"]).as_posix(); ET.SubElement(ET.SubElement(R, "asset", k), "media-rep", kind="original-media", src="file://localhost/" + quote(u.lstrip("/"), safe="/:")); co[ma] = i
        return co[ma]
    def doan(cha, c, loai, cho, **k):
        nhanh = loai == "V" and c["toc"] != 1 and "bien" in c; s, i = tc(c), nguon(c, nhanh)  # doi toc do: DaVinci goi <clip> thanh compound clip, asset-clip thi giu la clip thuong
        e = ET.SubElement(cha, "asset-clip" if nhanh else "clip", {"ref": i, "srcEnable": "video"} if nhanh else {}, name=c["p"].name, offset=g(cho), start=g(s + c["a"]), duration=g(c["n"]), tcFormat="NDF", **({"enabled": "0"} if c.get("tat") else {}), **k)
        if loai == "A":
            n = c["d"]["a"].get("channels", 1)
            ds = [(f, f"{max(-100, v):.4f}") for f, v in moc_am(c, fps)]; m = ET.SubElement(e, "adjust-volume", amount=ds[0][1])
            if len(ds) > 1:
                m = ET.SubElement(ET.SubElement(m, "param", name="amount", value=ds[0][1]), "keyframeAnimation")
                for f, v in ds: ET.SubElement(m, "keyframe", time=g(s + c["a"] + f), value=v)
            ET.SubElement(e, "audio", ref=i, offset=g(s), start=g(s), duration=g(c["end"]), srcCh="1, 2" if n > 1 else "1")
        else:
            k, _, x, y, xoay = doi_bien(c, khung)
            if nhanh:
                m = ET.SubElement(e, "timeMap")
                for t in (0, c["end"]): ET.SubElement(m, "timept", time=g(s + t), value=g(s + t * c["toc"]), interp="linear")
            W, H = map(int, khung); f = min(W / c["d"]["w"], H / c["d"]["h"])  # DaVinci tinh do lech theo co clip khi vua khung, khong theo khung
            if (k, x, y, xoay) != (1, 0, 0, 0): ET.SubElement(e, "adjust-transform", position=f"{x * 100 * W / H * W / (c['d']['w'] * f):.5f} {-y * 100 * H / (c['d']['h'] * f) + 0:.5f}", scale=f"{k:.6f} {k:.6f}", rotation=f"{-xoay + 0:g}")
            if not nhanh: ET.SubElement(e, "video", ref=i, offset=g(s), start=g(s), duration=g(c["end"]))
        return e
    dau = 3600 * round(fps); dai = max(c["at"] + c["n"] for L in tr.values() for c in L)
    q = ET.SubElement(ET.SubElement(ET.SubElement(ET.SubElement(x, "library"), "event", name=ten), "project", name=ten), "sequence", format="r0", tcStart=g(dau), tcFormat="NDF", duration=g(dai))
    sp_, khoi, cur, nho = ET.SubElement(q, "spine"), [], 0, []
    def trong(tu, den): khoi.append((tu, 0, ET.SubElement(sp_, "gap", name="Gap", offset=g(dau + tu), start="0/1s", duration=g(den - tu))))
    for c in tr["V1"]:
        if c["at"] > cur: trong(cur, c["at"])
        if c["fade"]:
            t = ET.SubElement(sp_, "transition", name="Cross Dissolve", offset=g(dau + c["at"] - c["fade"] // 2), duration=g(c["fade"])); ET.SubElement(t, "filter-video", ref="r1", name="Cross Dissolve")
        e = doan(sp_, c, "V", dau + c["at"]); khoi.append((c["at"], tc(c) + c["a"], e)); cur = c["at"] + c["n"]; nho.append((e, c))
    if dai > cur: trong(cur, dai)
    for lop, (n, L) in enumerate(((n, L) for n, L in tr.items() if n != "V1"), 1):
        for c in L:
            tu, s, cha = khoi[0] if n[0] == "A" else [k for k in khoi if k[0] <= c["at"]][-1]; e = doan(cha, c, n[0], s + c["at"] - tu, lane=str(lop)); nho.append((e, c)) if n[0] == "V" else None
    for e, c in nho:  # DTD: ghi chu nam sau cac clip gan kem
        if c["note"]: ET.SubElement(e, "marker", start=g(tc(c) + c["a"]), duration=g(1), value=c["note"])
        if c["lut"] and (m := (mau or {}).get(c["lut"])):  # DaVinci chi doc khi tich "Use color information" luc nhap
            if x.find("resources/effect[@id='r2']") is None: ET.SubElement(R, "effect", id="r2", name="Color Correction", uid="FFColorCorrectionEffect")
            ET.SubElement(ET.SubElement(e, "filter-video", ref="r2", name="Color Correction"), "info-asc-cdl", {k: " ".join(f"{q:.6f}" for q in v) for k, v in zip(("slope", "offset", "power"), m[0])})
    ET.indent(x, "    "); Path(out).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + ET.tostring(x, encoding="unicode") + "\n", encoding="utf-8")

def ghi_am(x, tr, fps):  # bo loc audiolevels cua FCP7 XML: gia tri la he so nhan, when tinh tu dau file nhu in/out
    from xml.etree import ElementTree as ET
    A = [L for n, L in tr.items() if n[0] == "A"]
    for t, L in zip(x.findall(".//sequence/media/audio/track"), A, strict=True):
        for e, c in zip(t.findall("clipitem"), L, strict=True):
            ds = [(c["a"] + f, f"{min(10 ** (v / 20), 3.98107):.6f}") for f, v in moc_am(c, fps)]
            g = ET.SubElement(ET.SubElement(e, "filter"), "effect")
            for k, v in (("name", "Audio Levels"), ("effectid", "audiolevels"), ("effectcategory", "audiolevels"), ("effecttype", "audiolevels"), ("mediatype", "audio")): ET.SubElement(g, k).text = v
            q = ET.SubElement(g, "parameter")
            for k, v in (("name", "Level"), ("parameterid", "level"), ("valuemin", "0"), ("valuemax", "3.98107"), ("value", ds[0][1])): ET.SubElement(q, k).text = v
            for f, v in ds if len(ds) > 1 else []:
                m = ET.SubElement(q, "keyframe"); ET.SubElement(m, "when").text = str(f); ET.SubElement(m, "value").text = v

ANH = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff"}

def doc_toc(s):  # cot toc: 2 la nhanh gap doi, 0.5 la cham mot nua, am la tua nguoc; trong la 1
    t = Fraction(s or "1")
    if not Fraction(1, 10) <= abs(t) <= 10: raise ValueError
    return t

def can_ve(p, c):  # chuyen canh giua hai clip phai ve san: kieu rieng cua Mebo, hoac thieu hinh du hai dau
    h = c["fade"] // 2
    return bool(p and h) and (c["chuyen"] not in ("", "mo") or not c["anh"] and c["a"] < h or p["a"] + p["n"] + h > p["end"])

def danh_dau_sua(L):  # vi tri, co, xoay, toc do deu thi Premiere va DaVinci co san: de nguyen file goc va ghi thong so, nguoi dung con sua duoc
    for i, c in enumerate(L):
        sau = L[i + 1] if i + 1 < len(L) else None; o = dict(x.split(":", 1) for x in c["chinh"].split() if ":" in x)
        if not c["hinh"] or rong(c["p"]) or c["fx"] or c["toc"] < 0 or can_ve(L[i - 1] if i else None, c) or sau and can_ve(c, sau): continue
        try: s = {k: float(o.pop(k, g)) for k, g in (("x", 0), ("y", 0), ("co", 1), ("xoay", 0))}
        except ValueError: continue
        kin = o.pop("vua", "tron") == "kin"
        if o: continue
        if c["chinh"] or c["toc"] != 1: c["bien"] = {**s, "kin": kin}

def doi_bien(c, khung):  # (co so voi vua khung, co so voi diem anh goc, lech ngang, lech doc theo ty le khung, goc xoay)
    b = c.get("bien") or dict(x=0, y=0, co=1, xoay=0, kin=False); W, H = map(int, khung); a, d = W / c["d"]["w"], H / c["d"]["h"]; k = b["co"] * (max(a, d) / min(a, d) if b["kin"] else 1)
    return k, k * min(a, d), b["x"], b["y"], b["xoay"]

def san(c, fps, h0, h1, kho):  # lam san doan doi toc do hoac anh (them h0, h1 frame hinh du hai dau), roi thay vao clip: moi lenh sau do doc nhu clip thuong
    t, hinh, anh, p = abs(c["toc"]), c["hinh"], c["anh"], c["p"]; n = c["n"] + h0 + h1; v0 = c["a"] - h0; st = p.stat()
    trong = anh and bool(re.search(r"^(yuva|gbrap|rgba|argb|bgra|abgr|ya|pal8)", c["d"]["v"].get("pix_fmt", ""))) or hinh and c["d"]["v"].get("pix_fmt", "").startswith(("yuva", "gbrap"))
    k = hashlib.md5(json.dumps(["s2", str(p), st.st_size, st.st_mtime_ns, str(c["toc"]), hinh, v0, n, str(fps)]).encode()).hexdigest()[:20]; q = kho / f"{p.stem[:40]}_{k}{'.mov' if hinh else '.wav'}"
    if not q.exists():
        kho.mkdir(parents=True, exist_ok=True); tam = q.with_name(f"tam-{os.getpid()}-{q.name}"); s = lambda x: f"{float(x):.6f}"
        ma = ["-c:v", "prores_ks", "-profile:v", 4444 if trong else 3, "-pix_fmt", "yuva444p10le" if trong else "yuv422p10le", "-vendor", "apl0", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an"]
        try:
            if anh: ff("-loop", 1, "-framerate", fps, "-i", p, "-vf", "scale='trunc(iw*min(1,3840/max(iw,ih))/2)*2':'trunc(ih*min(1,3840/max(iw,ih))/2)*2':out_color_matrix=bt709:out_range=tv,setsar=1", "-frames:v", n, *ma, tam)
            else:
                K = int(c["d"]["dur"] * fps + Fraction(1, 2)); dai = n * t  # dai: so frame goc can doc
                if c["toc"] > 0: dau = v0 * t; r = dau - int(dau); dau = int(dau)
                else: cuoi = (int(K / t + Fraction(1, 10**6)) - v0) * t; E = math.ceil(cuoi); r = E - cuoi; dau = max(0, E - math.ceil(dai + r) - 1)
                if hinh:
                    v = c["d"]["v"]; g = "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709," if v.get("pix_fmt", "").startswith("yuv") and v.get("color_space", "unknown") in ("unknown", "bt709") else ""  # khong ghi nhan thi FFmpeg doan la 601 va doi mau
                    nhan = f"{g}settb=1/1000000,setpts='max(0,(T-{s(r / fps)})/{s(t)}*1000000-300)',fps={fps}:round=up,settb=1/90000,setpts=N/({fps})/TB,tpad=stop=-1:stop_mode=clone"
                    if c["toc"] > 0: ff("-ss", s(dau / fps), "-i", p, "-map", "0:v:0", "-vf", nhan, "-frames:v", n, *ma, tam)
                    else:  # dao tung doan ngan roi noi lai, de clip dai khong an het RAM
                        with tempfile.TemporaryDirectory(dir=kho) as tm:
                            ds, x, doan = [], E, max(8, int(120 * 921600 / max(921600, c["d"]["w"] * c["d"]["h"])))
                            while x > dau:
                                y = max(dau, x - doan); f = Path(tm) / f"{len(ds):05}.mov"; ff("-ss", s(y / fps), "-t", s((x - y + 2) / fps), "-i", p, "-map", "0:v:0", "-frames:v", x - y, "-vf", f"{g}trim=end_frame={x - y},reverse,setpts=N/({fps})/TB", "-r", fps, *ma, f); ds.append(f); x = y
                            l = Path(tm) / "l.txt"; l.write_text("".join(f"file '{f.name}'\n" for f in ds), encoding="utf-8"); ff("-f", "concat", "-safe", 0, "-i", l, "-vf", nhan, "-frames:v", n, *ma, tam)
                else:
                    x, loc = float(t), []
                    while x < .5: loc.append("atempo=0.5"); x /= .5
                    nguoc = c["toc"] < 0; loc = (["areverse"] if nguoc else []) + (loc + [f"atempo={x:.6f}"] if t != 1 else [])
                    ff("-ss", s((dau if not nguoc else cuoi - dai) / fps), "-t", s(dai / fps), "-i", p, "-map", "0:a:0", "-af", ",".join(["aresample=48000:async=1:first_pts=0", *loc, "apad"]), "-t", s(n / fps), "-c:a", "pcm_s24le", tam)
            try: os.replace(tam, q)
            except PermissionError:
                if not q.exists(): raise
        finally: tam.unlink(missing_ok=True)
    else: os.utime(q)
    c.update(goc=dict(p=p, a=c["a"], d=c["d"], toc=c["toc"]), p=q, d=probe(q), a=h0, end=n)

def ma_mov(trong): return ["-c:v", "prores_ks", "-profile:v", 4444 if trong else 3, "-vendor", "apl0", "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format={'yuva444p10le' if trong else 'yuv422p10le'},setsar=1", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
def lenh_ff(*a): return ["ffmpeg", "-v", "error", "-y", *map(str, a)]
def rong(p): return p.name == "trong.png"  # chu va lop hieu ung khong co file hinh rieng

class MayVe:  # mo Edge khi that su co doan phai ve, dung chung cho moi doan
    def __init__(self, plan): self.plan, self.m, self.khoa = Path(plan).resolve(), None, threading.Lock()
    def rieng(self):  # hieu ung nguoi dung hoc tu link, app ghi san
        app = noi_app(self.plan); f = app / "hieu-ung.json" if app else None
        return json.loads(f.read_text("utf-8")) if f and f.is_file() else []
    def phong(self):  # {ten: [file thuong, file dam]}: app ghi san; dung rieng thi lay bo di kem Mebo, khong co nua thi phong cai trong Windows
        app = noi_app(self.plan)
        for f in (self.plan.parent / "phong.json", app / "phong.json" if app else None):
            if f and f.is_file(): return json.loads(f.read_text("utf-8"))
        return {}
    def __call__(self):
        with self.khoa:
            if not self.m:
                if str(Path(__file__).parent) not in sys.path: sys.path.insert(0, str(Path(__file__).parent))
                import vehinh
                self.m = vehinh.May(self.phong(), self.rieng())
            return self.m
    def dong(self):
        if self.m: self.m.dong(); self.m = None

def dau_js(): return hashlib.md5(b"".join((Path(__file__).parent / t).read_bytes() for t in ("hinhve.js", "hieuung.js", "chuve.js", "dohoa.js", "dohoarieng.js"))).hexdigest()

def hoa_cua(c): return next((x[4:] for x in c["chinh"].split() if x.startswith("hoa:") and x[4:] != "thuong"), "")

def anh_mg(kieu, base):  # muc anh cua motion graphic: [(ten ghi trong plan, file, giay)]; video#giay la lay mot khung cua video, dau cach trong duong dan viet la %20
    ra = []
    for x in next((k[4:] for k in kieu.split() if k.startswith("anh:")), "").split(","):
        if x: f, _, g = x.partition("#"); p = Path(unquote(f)); ra.append((x, p if p.is_absolute() else base / p, float(g or 0) if p.suffix.lower() not in ANH else None))
    return ra

def san_anh(p, giay, lut, kho):  # file anh de may ve doc: anh thi dung thang, video thi lay khung va ap LUT cua dong do
    if giay is None: return p
    lut = Path(lut).read_bytes() if lut else b""; st = p.stat(); q = kho / f"Anh_{hashlib.md5(json.dumps([str(p), st.st_size, st.st_mtime_ns, giay, hashlib.md5(lut).hexdigest()]).encode()).hexdigest()[:20]}.png"
    if not q.exists():
        kho.mkdir(parents=True, exist_ok=True); tam, cube = q.with_name(f"tam-{os.getpid()}-{q.name}"), kho / f"tam-{q.stem}.cube"
        if lut: cube.write_bytes(lut)
        try:
            sp.run(lenh_ff("-nostdin", "-ss", f"{giay:.6f}", "-i", p.resolve(), "-map", "0:v:0", "-frames:v", 1, "-vf", f"scale='min(3840,iw)':-2:in_color_matrix=bt709,{f'format=gbrap10le,lut3d={cube.name},' if lut else ''}format=rgb24", tam.resolve()), cwd=kho, capture_output=True)
            if not tam.is_file(): sys.exit(f"LOI: khong lay duoc khung {giay:g} giay cua {p.name} cho motion graphic")
            os.replace(tam, q)
        finally: tam.unlink(missing_ok=True); cube.unlink(missing_ok=True)
    return q

def san_chu(ds, fps, kho, co, phim, may_ve):  # cac cau chu lien nhau tren mot lop thanh mot doan trong suot, tra ve clip thay cho chung
    W, H = co; d0, n = ds[0]["at"], ds[-1]["at"] + ds[-1]["n"] - ds[0]["at"]; cau = [dict(dau=c["at"] - d0, n=c["n"], chu=c["chu"], kieu=c["kieu"], hinh=c["chinh"]) for c in ds]; fx = ds[0]["fx"]; tep = {}
    for x, c in zip(cau, ds):
        for ten, p, giay in c["mg"]: a = san_anh(p, giay, c["lut"], kho); st = a.stat(); ma = hashlib.md5(f"{a}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest(); tep[ma] = a; x.setdefault("anh", {})[ten] = ma
    k = hashlib.md5(json.dumps(["c1", cau, n, fx, str(fps), W, H, phim, may_ve.phong(), dau_js()], ensure_ascii=False).encode()).hexdigest()[:20]; q = kho / f"Chu_{k}.mov"
    if not q.exists():
        kho.mkdir(parents=True, exist_ok=True); tam = q.with_name(f"tam-{os.getpid()}-{q.name}")
        try:
            may_ve().anh.update(tep); may_ve().ve(None, 0, lenh_ff("-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", fps, "-i", "-", *(["-c:v", "qtrle", "-pix_fmt", "argb"] if phim else ma_mov(True)), tam.resolve()), n, fps, loai="chu", W=W, H=H, cau=cau, fx=fx)
            os.replace(tam, q)
        finally: tam.unlink(missing_ok=True)
    else: os.utime(q)
    return {**ds[0], "p": q, "d": probe(q), "a": 0, "n": n, "end": n, "note": ds[0]["note"] if ds[0]["note"].startswith("CHU") else "CHU " + (ds[0]["note"] or ds[0]["chu"].replace("\\n", " ").replace("|", " ")[:40]), "fx": "", "chu": "", "kieu": "", "chinh": f"hoa:{h}" if (h := hoa_cua(ds[0])) else "", "san_roi": True}

def san_hinh(c, fps, h0, h1, kho, co, nen_mau, may_ve):  # ve san clip co cot hinh thanh khung hinh cua phim, bang dung cong thuc cua man xem
    W, H = co; d, p, n = c["d"], c["p"], c["n"] + h0 + h1; st = p.stat(); hinh, v = c["chinh"], d["v"]; ngoai = c["lop"] != "V1"; lut = Path(c["lut"]).read_bytes() if c["lut"] and nen_mau else b""
    k = hashlib.md5(json.dumps(["h3", c["fx"], str(p), st.st_size, st.st_mtime_ns, hinh, c["a"] - h0, h0, n, str(fps), W, H, ngoai, hashlib.md5(lut).hexdigest(), dau_js()]).encode()).hexdigest()[:20]; q = kho / f"{re.sub('_[0-9a-f]{20}$', '', p.stem)[:40]}_{k}.mov"
    if not q.exists():
        kho.mkdir(parents=True, exist_ok=True); tam = q.with_name(f"tam-{os.getpid()}-{q.name}"); cube = kho / f"tam-{k}.cube"
        to = max([float(x) for m in re.findall(r"(?:^|\s)co:(\S+)", hinh) for x in re.findall(r"(?:^|>)([\d.]+)", m)] or [1]); vua = max if "vua:kin" in hinh.split() else min
        s = min(1, vua(W / d["w"], H / d["h"]) * to); w, h = (max(2, math.ceil(x * s / 2) * 2) for x in (d["w"], d["h"]))
        g = "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709," if v.get("pix_fmt", "").startswith("yuv") and v.get("color_space", "unknown") in ("unknown", "bt709") else ""
        if lut: cube.write_bytes(lut)
        dem = max(0, h0 - c["a"])  # chuyen canh thieu hinh du: dung o khung dau; cuoi file thi trang ve tu giu khung cuoi
        loc = f"{g}{f'tpad=start={dem}:start_mode=clone,' if dem else ''}scale={w}:{h}:flags=bicubic,{f'format=gbrap10le,lut3d={cube.name},' if lut else ''}format=rgba"
        try:
            may_ve().ve(lenh_ff("-nostdin", "-ss", f"{float((c['a'] - h0 + dem) / fps):.6f}", "-i", p.resolve(), "-map", "0:v:0", "-frames:v", n, "-vf", loc, "-pix_fmt", "rgba", "-f", "rawvideo", "-"), w * h * 4,
                        lenh_ff("-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", fps, "-i", "-", *ma_mov(ngoai), tam.resolve()), n, fps, cwd=kho, loai="clip", w=w, h=h, w0=d["w"], h0=d["h"], W=W, H=H, hinh=hinh, fx=c["fx"], t0=-h0 / float(fps), trong=ngoai)
            os.replace(tam, q)
        finally: tam.unlink(missing_ok=True); cube.unlink(missing_ok=True)
    else: os.utime(q)
    c.setdefault("goc", dict(p=p, a=c["a"], d=d, toc=c["toc"])); c.update(p=q, d=probe(q), a=h0, end=n, lut=None if nen_mau else c["lut"])

def load(plan, fps, noi=None, co=None, nen_mau=True, may_ve=None, phim=False, bao_bo=True, sua=False, tho=False):  # may_ve, phim: chi preview dung, giu lai lop hieu ung de ghep sau. plan.csv: track,file,in,out,start,fade,lut,gain,note,muc,toc,hinh; co: khung cua phim, khong co thi bo qua cot hinh; nen_mau: ap LUT luon vao doan ve san   (giay; fade = so frame)
    base, cache, tracks, err = Path(plan).resolve().parent, {}, {}, []
    fr = lambda s: round(Fraction(str(s)) * fps)
    with open(plan, encoding="utf-8-sig", newline="") as f: rows = [(i, {k: (v or "").strip() for k, v in r.items() if k and not isinstance(v, list)}) for i, r in enumerate(csv.DictReader(f), 2)]
    for _, r in rows:
        if r.get("track") and not r["file"] and (r.get("chu") or r.get("fx")): r["file"] = "anh/trong.png"
    rows = bung_chu(rows, base, fps, err)
    for i, r in rows:
        p = Path(r["file"]); p = p if p.is_absolute() else base / p
        if rong(p) and not p.exists(): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tieng().ANH_TRONG)
        if not p.exists(): err.append(f"dong {i}: khong thay {p}"); continue
        if p not in cache: cache[p] = probe(p)
        d = cache[p]; anh = p.suffix.lower() in ANH; a, b = fr(r["in"] or 0), fr(r["out"] or d["dur"] or 5); end = 10**7 if anh else int(d["dur"] * fps + Fraction(1, 2))
        try: toc = Fraction(1) if anh else doc_toc(r.get("toc"))
        except (ValueError, ZeroDivisionError): err.append(f"dong {i}: cot toc phai tu 0.1 den 10, am la tua nguoc"); toc = Fraction(1)
        if toc != 1:  # tu day a, b, end tinh bang frame tren phim
            k = abs(toc); end = int(end / k + Fraction(1, 10**6)); x, y = (Fraction(str(r["in"] or 0)) * fps / k, Fraction(str(r["out"] or d["dur"])) * fps / k); a, b = (round(x), round(y)) if toc > 0 else (end - round(y), end - round(x)); b = min(b, end) if b - end <= 1 else b
        if not 0 <= a < b <= end: err.append(f"dong {i}: in/out {a}-{b} ngoai file ({end} frame)")
        try: muc = duong_muc(r.get("muc") or "")
        except ValueError: err.append(f"dong {i}: cot muc phai dang 'giay:dB giay:dB', giay tang dan"); muc = []
        try: mg = anh_mg(r.get("kieu") or "", base)
        except ValueError: err.append(f"dong {i}: muc anh phai dang duong_dan hoac video#giay"); mg = []
        for x, q, _ in mg:
            if not q.is_file(): err.append(f"dong {i}: khong thay anh {x} cua motion graphic")
        at = None
        for t in r["track"].upper().split("+"):
            L = tracks.setdefault(t, []); prev = L[-1] if L else None; tail = prev["at"] + prev["n"] if prev else 0
            if at is None: at = fr(r["start"]) if r.get("start") else tail
            c = dict(p=p, d=d, a=a, n=b - a, at=at, fade=int(r.get("fade") or 0) if t[0] == "V" or "+" not in r["track"] else 0, end=end, row=i,
                     lut=r.get("lut") and str((base / r["lut"]).resolve()), gain=r.get("gain") or "0", note=r.get("note", ""), muc=muc, toc=toc, anh=anh, hinh=t[0] == "V", lop=t, chinh=r.get("hinh") or "", fx=(r.get("fx") or "") if t[0] == "V" else "", chuyen=(r.get("chuyen") or "").split(":")[0], giu=(r.get("chuyen") or "").endswith(":giu"), chu=r.get("chu") or "", kieu=r.get("kieu") or "", mg=mg if t[0] == "V" else [], lopdb=r.get("lopdb") or "")
            if rong(p) and (t[0] == "A" or t == "V1"): err.append(f"dong {i}: chu va lop hieu ung phai nam tren V2 tro len")
            if at < tail: err.append(f"dong {i}: chong len clip truoc tren {t}")
            if t == "V1" and at > tail: print(f"CANH BAO dong {i}: V1 trong {at - tail} frame")
            if t[0] == "V":
                bad = [x for x in flags(d, fps) if x.startswith("CONVERT")] if not anh else []
                if not d["v"]: err.append(f"dong {i}: file khong co hinh")
                elif bad: err.append(f"dong {i}: {p.name} can chay prep ({', '.join(bad)})")
            elif not d["a"]: err.append(f"dong {i}: file khong co tieng")
            if c["fade"] and t[0] == "V":
                h = c["fade"] = c["fade"] // 2 * 2; h //= 2
                if not prev or at != tail: err.append(f"dong {i}: dissolve can clip lien truoc")
                elif not c["giu"] and (a < h and not anh or prev["a"] + prev["n"] + h > prev["end"]): err.append(f"dong {i}: thieu handle {h} frame cho dissolve")
                elif min(c["n"], prev["n"]) < c["fade"] + prev["fade"] // 2: err.append(f"dong {i}: clip qua ngan so voi dissolve")
            L.append(c)
    if err: sys.exit("LOI PLAN:\n" + "\n".join(err))
    if tho: return tracks
    for L in tracks.values() if sua else (): danh_dau_sua(L)
    lam = [(c, c["fade"] // 2 if c["hinh"] else 0, L[j + 1]["fade"] // 2 if c["hinh"] and j + 1 < len(L) else 0) for L in tracks.values() for j, c in enumerate(L)]
    ve = [x for x in lam if co and x[0]["hinh"] and (x[0]["chinh"] or x[0]["fx"]) and not rong(x[0]["p"]) and "bien" not in x[0]]; lam = [(c, h0 if c["anh"] else min(h0, c["a"]), min(h1, c["end"] - c["a"] - c["n"])) for c, h0, h1 in lam if (c["toc"] != 1 and "bien" not in c or c["anh"]) and not rong(c["p"])]
    chu = [L for L in tracks.values() if any(rong(c["p"]) for c in L)]
    if lam or ve or chu:
        app = noi_app(plan); kho = Path(noi).resolve() if noi else (app or base) / "san"  # noi: folder project dang xuat, doan lam san phai di kem
        with ThreadPoolExecutor(2) as ex: list(ex.map(lambda x: san(x[0], fps, x[1], x[2], kho), lam))
        giu, rieng = {c["p"].stem for c, *_ in lam}, may_ve is None; may_ve = may_ve or MayVe(plan)
        if ve or chu:
            if co == "dau": d = tracks["V1"][0]["d"]; co = (d["w"], d["h"])
            try:
                bo = 0
                for t in [t for t, L in tracks.items() if any(rong(c["p"]) for c in L)]:
                    moi, cho = [], []
                    def day():
                        if cho and co: moi.append(san_chu(cho, fps, kho.resolve(), co, phim, may_ve)); giu.add(moi[-1]["p"].stem)
                        cho.clear()
                    for c in tracks[t]:
                        if not c["chu"]:
                            day()
                            if rong(c["p"]) and not phim: bo += 1
                            else: moi.append(c)
                            continue
                        le = c["fx"] or hoa_cua(c)  # chu co hieu ung rieng thi thanh mot doan rieng; con lai gom chung de FFmpeg khong phai mo hang tram file
                        if cho and (le or cho[-1]["fx"] or hoa_cua(cho[-1]) or c["at"] - cho[-1]["at"] - cho[-1]["n"] > 10 * fps or noi and ("pd:1" in c["kieu"].split()) != ("pd:1" in cho[-1]["kieu"].split()) or noi and "pd:1" not in c["kieu"].split()): day()
                        cho.append(c)
                    day(); tracks[t] = moi
                if bo and co and bao_bo: print(f"CHU Y: {bo} lop hieu ung phu len nhieu canh khong mang theo duoc")
                for t in [t for t, L in tracks.items() if not L]: del tracks[t]
                for i, (c, h0, h1) in enumerate(ve): san_hinh(c, fps, h0, h1, kho.resolve(), co, nen_mau, may_ve); giu.add(c["p"].stem); may("ghep", i + 1, len(ve) + 1)
            finally:
                if rieng: may_ve.dong()
        if noi:  # folder project chi giu ban cuoi cua moi doan
            for q in {c["p"] for c, *_ in lam} | set(kho.glob("*.mov")):
                if q.parent.resolve() == kho.resolve() and re.search("_[0-9a-f]{20}$", q.stem) and q not in {c["p"] for L in tracks.values() for c in L}: q.unlink(missing_ok=True)
        elif kho.is_dir(): don_kho(kho, giu, 20 * 10**9)
    return dict(sorted(tracks.items(), key=lambda t: (t[0][0] != "V", int(t[0][1:]))))

def tieng():  # tieng_noi.py nam canh file nay
    if str(Path(__file__).parent) not in sys.path: sys.path.insert(0, str(Path(__file__).parent))
    import tieng_noi
    return tieng_noi

def bung_chu(rows, base, fps, err):  # dong phu de chu=@file.srt thanh moi cau mot dong, xep theo gio tren lop cua no
    if not any((r.get("chu") or "").startswith("@") for _, r in rows): return rows
    ra, lop = [], set()
    for i, r in rows:
        if not (r.get("chu") or "").startswith("@"): ra.append((i, r)); continue
        f = Path(r["chu"][1:]); f = f if f.is_absolute() else base / f; lop.add(r["track"].upper())
        if not f.is_file(): err.append(f"dong {i}: khong thay phu de {f}"); continue
        d0 = round(Fraction(str(r.get("start") or 0)) * fps); kieu = [x for x in (r.get("kieu") or "").split() if not x.startswith(("gio:", "pd:"))] + ["pd:1"]; het = 0; fr = lambda x: d0 + round(Fraction(str(round(x, 6))) * fps)
        for a, b, loi, gio in tieng().bung(f):
            a, b = max(het, fr(a)), fr(b)
            if b <= a: continue
            het = b; ra.append((i, {**r, "in": "0", "out": str(Fraction(b - a) / fps), "start": str(Fraction(a) / fps), "chu": loi, "kieu": " ".join([*kieu, *([f"gio:{gio}"] if gio else [])])}))
    r2 = [x for x in ra if x[1]["track"].upper() in lop]
    return [x for x in ra if x[1]["track"].upper() not in lop] + sorted(r2, key=lambda x: Fraction(x[1].get("start") or "0"))

def levels(tr, fps):  # gain "=-27": tu do am luong doan do va dua ve -27 dB trung binh (tang toi da 18 dB)
    def one(c):
        if not c["gain"].startswith("="): c["gain"] = float(c["gain"]); return
        _, e = ff("-ss", float(c["a"] / fps), "-t", float(c["n"] / fps), "-i", c["p"], "-vn", "-af", "volumedetect", "-f", "null", "-")
        m = re.search(r"mean_volume: (-?[\d.]+)", e); c["gain"] = round(min(18, float(c["gain"][1:]) - float(m[1])), 1) if m and float(m[1]) > -70 else 0.0
    with ThreadPoolExecutor(so_luong(4)) as ex: list(ex.map(one, [c for n, L in tr.items() if n[0] == "A" for c in L]))
    for L in (L for n, L in tr.items() if n[0] == "A"):  # cot lopdb: am luong chung cua ca lop, dong nao co ghi thi tinh cho moi clip tren lop
        g = next((c["lopdb"] for c in L if c.get("lopdb")), "")
        for c in L if g else []: c["gain"] = -99.0 if g == "tat" else round(c["gain"] + float(g), 2)
    return tr

def goc_du_an(plan):  # folder du an: noi co "Video raw", khong co thi dung folder chua plan
    return next((p for p in (plan, *plan.parents) if (p / "Video raw").is_dir()), plan)

def hieu_ung_xml(e, c, khung):  # vi tri, co, xoay, toc do cua Premiere
    from xml.etree import ElementTree as ET
    def bo(ten, ma, loai, *ds):
        g = ET.SubElement(ET.SubElement(e, "filter"), "effect")
        for k, v in (("name", ten), ("effectid", ma), ("effectcategory", "motion"), ("effecttype", loai), ("mediatype", "video")): ET.SubElement(g, k).text = v
        for m, t, v in ds:
            q = ET.SubElement(g, "parameter"); ET.SubElement(q, "parameterid").text = m; ET.SubElement(q, "name").text = t; x = ET.SubElement(q, "value")
            if isinstance(v, tuple):
                for k, y in zip(("horiz", "vert"), v): ET.SubElement(x, k).text = f"{y:.6f}"
            else: x.text = v
    _, k, x, y, xoay = doi_bien(c, khung)
    if abs(k - 1) > 1e-6 or x or y or xoay: bo("Basic Motion", "basic", "motion", ("scale", "Scale", f"{k * 100:.4f}"), ("rotation", "Rotation", f"{xoay:g}"), ("center", "Center", (x * int(khung[0]) / c["d"]["w"], y * int(khung[1]) / c["d"]["h"])), ("centerOffset", "Anchor Point", (0, 0)))
    if c["toc"] != 1 and "bien" in c: bo("Time Remap", "timeremap", "motion", ("variablespeed", "variablespeed", "0"), ("speed", "speed", f"{float(c['toc']) * 100:g}"), ("reverse", "reverse", "FALSE"), ("frameblending", "frameblending", "FALSE"))

def sua_xml(out, khung, fps, cam, tr, kenh):  # Premiere: can file://localhost/F%3a/, ten file thuong, khung hinh cua sequence, khong khai tieng cho file cam
    from urllib.parse import unquote
    from xml.etree import ElementTree as ET
    x = ET.parse(out)
    for f in x.iter("file"):
        u, n = f.find("pathurl"), f.find("name")
        if u is not None: u.text = re.sub(r"^file:///([A-Za-z]):/", r"file://localhost/\1%3a/", u.text)
        if n is not None: n.text = unquote(n.text)
        m = f.find("media")
        if m is not None and m.find("audio") is not None and u is not None: m.find("audio").set("kenh", str(next((v for k, v in kenh.items() if unquote(u.text).lower().endswith(k)), 1)))
        if m is not None and u is not None and unquote(u.text).lower().endswith(tuple(cam)) and m.find("audio") is not None: m.remove(m.find("audio"))
    for g in x.findall(".//sequence/media/video/format"):
        c = ET.SubElement(g, "samplecharacteristics"); r = ET.SubElement(c, "rate")
        for e, k, v in ((r, "timebase", round(fps)), (r, "ntsc", str(fps.denominator == 1001).upper()), (c, "width", khung[0]), (c, "height", khung[1]),
                        (c, "pixelaspectratio", "square"), (c, "fielddominance", "none")): ET.SubElement(e, k).text = str(v)
    for t, L in zip(x.findall(".//sequence/media/video/track"), (L for n, L in tr.items() if n[0] == "V")):  # clip goc di kem: de tat
        for e, c in zip(t.findall("clipitem"), L):
            hieu_ung_xml(e, c, khung)
            if (v := e.find("file/media/video")) is not None and v.find("samplecharacteristics") is None:  # thieu thi Premiere coi file la 720x480, vi tri lech het
                g = ET.SubElement(v, "samplecharacteristics")
                for k, t in (("width", "w"), ("height", "h")): ET.SubElement(g, k).text = str(c["d"][t])
            if not c.get("tat"): continue
            if (b := e.find("enabled")) is None: b = ET.Element("enabled"); e.insert(1, b)
            b.text = "FALSE"
    ghi_am(x, tr, fps); hai_kenh(x); ET.indent(x, "    "); x.write(out, encoding="UTF-8", xml_declaration=True)

PRORES = ["-c:v", "prores_ks", "-profile:v", 3, "-vendor", "apl0", "-pix_fmt", "yuv422p10le", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]

def mang_theo(o, tr, fps, co, kho):  # Premiere va DaVinci khong co hieu ung cua Mebo: chuyen canh rieng, lop hieu ung, lop hoa thanh clip ve san dat dung cho
    def ve(ten, dau, ds):  # ve cac track ds thanh mot file, da co thi dung lai
        q = kho / f"{ten}_{hashlib.md5(json.dumps([str(fps), co, ds, dau_js(), dau], default=str).encode()).hexdigest()[:20]}.mov"
        if not q.exists():
            kho.mkdir(parents=True, exist_ok=True); tam = q.with_name(f"tam-{os.getpid()}-{q.name}")
            try: preview(SimpleNamespace(plan=o.plan, out=tam, fps=o.fps, size=f"{co[0]}x{co[1]}", crf=12), [PRORES], ds); os.replace(tam, q)
            finally: tam.unlink(missing_ok=True)
        return q
    def clip(mau, q, at, a, n, note, lut=None): d = probe(q); return {**mau, "p": q, "d": d, "a": a, "n": n, "at": at, "end": int(d["dur"] * fps + Fraction(1, 2)), "fade": 0, "lut": lut, "note": note, "chuyen": "", "giu": False, "anh": False, "chinh": "", "fx": "", "toc": Fraction(1)}
    moi = []
    for c in tr["V1"]:
        p, hd = moi[-1] if moi else None, c["fade"] // 2
        if can_ve(p, c):
            chung = p["lut"] == c["lut"]; bo = {"lut": None} if chung else {}  # cung LUT thi de clip mang LUT nhu moi clip khac, khac thi ap luon
            q = ve("ChuyenCanh", "", {"V1": [{**p, **bo, "at": 0, "a": p["a"] + p["n"] - hd, "n": hd, "fade": 0}, {**c, **bo, "at": hd, "n": hd}]})
            p["n"] -= hd; moi += [clip(c, q, c["at"] - hd, 0, 2 * hd, f"CHUYEN CANH {c['chuyen'] or 'mo'}", c["lut"] if chung else None)]; c.update(at=c["at"] + hd, a=c["a"] + hd, n=c["n"] - hd, fade=0)
        moi.append(c)
    tr["V1"] = [c for c in moi if c["n"] > 0]
    with open(o.plan, encoding="utf-8-sig", newline="") as f: can = any((r.get("track") or "")[:1].upper() == "V" and (r.get("fx") and not r.get("file") and not r.get("chu") or "hoa:" in (r.get("hinh") or "")) for r in csv.DictReader(f))
    if can:
        with tempfile.TemporaryDirectory(dir=kho.parent) as t:
            pv = load(o.plan, fps, t, co, phim=True); V1 = pv["V1"]; het = V1[-1]["at"] + V1[-1]["n"]
            moc = sorted({0, het, *(c["at"] for c in V1 if not c["fade"]), *(c["at"] + c["n"] for c, x in zip(V1, V1[1:]) if not x["fade"])})  # cho cat duoc ma khong dut ngang mot lan chuyen canh
            la = lambda c: rong(c["p"]) and not c["chu"]; ten = [n for n in pv if n[0] == "V" and n != "V1"]
            for i, n in enumerate(ten):
                for c in pv[n]:
                    if not la(c) and not hoa_cua(c): continue
                    a, b = c["at"], min(c["at"] + c["n"], het)
                    if b <= a: continue
                    x, y = a, b; duoi = [d for m in ten[:i] for d in pv[m]]
                    while True:  # lop hieu ung ben duoi phai nam tron trong khoang ve, vi do manh doi theo gio cua no
                        x, y = max(k for k in moc if k <= x), min(k for k in moc if k >= y); lo = [d for d in duoi if la(d) and d["at"] < y and min(het, d["at"] + d["n"]) > x and (d["at"] < x or min(het, d["at"] + d["n"]) > y)]
                        if not lo: break
                        x, y = min(x, *(d["at"] for d in lo)), max(y, *(min(het, d["at"] + d["n"]) for d in lo))
                    ds = {"V1": [{**d, "at": d["at"] - x} for d in V1 if x <= d["at"] < y]}
                    for m in ten[:i]:
                        if k := [{**d, "at": max(d["at"], x) - x, "a": d["a"] + max(0, x - d["at"]), "n": min(d["at"] + d["n"], y) - max(d["at"], x)} for d in pv[m] if d["at"] < y and d["at"] + d["n"] > x]: ds[m] = k
                    ds[n] = [{**c, "at": a - x, "n": b - a}]; q = ve("HieuUng", x, ds)
                    r = clip(c, q, a, a - x, b - a, f"HIEU UNG {c['fx'] or 'hoa ' + hoa_cua(c)}"); L = tr.setdefault(n, []); cu = next((d for d in L if d["at"] == a and not la(c)), None)
                    if cu: r["goc"] = cu.get("goc"); L.remove(cu)
                    L.append(r); L.sort(key=lambda d: d["at"])
    # clip goc cua doan da ve san nam o cac lop tat tren cung, bat len la thay lai hinh chua chinh
    tat = []
    for c in sorted((c for n, L in tr.items() if n[0] == "V" for c in L if (g := c.get("goc")) and not c["anh"] and g["d"]["v"]), key=lambda c: c["at"]):
        g = c["goc"]; k = abs(g["toc"]); a = int(g["a"] * k); end = int(g["d"]["dur"] * fps + Fraction(1, 2)); n = min(c["n"], end - a)
        if n <= 0: continue
        x = {**c, "p": g["p"], "d": g["d"], "a": a, "n": n, "end": end, "fade": 0, "tat": True, "note": "GOC" + (f" toc do {float(g['toc']) * 100:g}%" if g["toc"] != 1 else "")}
        L = next((L for L in tat if L[-1]["at"] + L[-1]["n"] <= x["at"]), None)
        if L is None: tat.append(L := [])
        L.append(x)
    so = max(int(n[1:]) for n in tr if n[0] == "V")
    return dict(sorted({**tr, **{f"V{so + i}": L for i, L in enumerate(tat, 1)}}.items(), key=lambda t: (t[0][0] != "V", int(t[0][1:]))))

def build(o):
    import opentimelineio as otio
    S, ot, fps = otio.schema, otio.opentime, rate(o.fps); R = float(fps); T = lambda n: ot.RationalTime(n, R)
    tl = S.Timeline(name=o.name); plan = Path(o.plan).resolve().parent; home = Path(o.home).resolve() if o.home else goc_du_an(plan)
    def where(p):  # --root: folder du an tren may se mo timeline
        p = p.resolve()
        if not o.root: return p
        if home not in p.parents: sys.exit(f"LOI: {p} nam ngoai {home}, khong doi sang --root duoc")
        return (PureWindowsPath if re.match(r"[A-Za-z]:", o.root) else Path)(o.root) / p.relative_to(home).as_posix()
    tr_all = levels(load(o.plan, fps, o.tieng, tuple(map(int, o.size.split("x"))) if o.size else "dau", o.cho != "davinci", bao_bo=False, sua=bool(o.cho)), fps); tieng_san([c for n, L in tr_all.items() if n[0] == "A" for c in L], fps, o.tieng)
    la = {c["p"] for n, L in tr_all.items() if n[0] == "A" for c in L if c["p"].suffix.lower() in (".ogg", ".oga", ".opus")}  # DaVinci va Premiere khong doc duoc
    for p in la:
        q = p.with_suffix(".wav") if o.tieng else ((noi_app(o.plan) or plan) / "san" / f"{p.stem}.wav").resolve(); q.parent.mkdir(parents=True, exist_ok=True); ff("-i", p, "-vn", "-c:a", "pcm_s24le", q); d = probe(q)
        for L in tr_all.values():
            for c in L: c.update(p=q, d=d) if c["p"] == p else None
    d = tr_all["V1"][0]["d"]; tr_all = mang_theo(o, tr_all, fps, tuple(map(int, o.size.split("x"))) if o.size else (d["w"], d["h"]), Path(o.tieng).resolve() if o.tieng else (noi_app(o.plan) or plan) / "san")
    for p in la if o.tieng else (): p.unlink()
    so_tc = lambda c: round(ot.from_timecode(c["d"]["tc"], R).value) if c["d"]["tc"] else 0
    for name, L in tr_all.items():
        tr = S.Track(name=name, kind=S.TrackKind.Video if name[0] == "V" else S.TrackKind.Audio); cur = 0
        for c in L:
            if c["at"] > cur: tr.append(S.Gap(source_range=ot.TimeRange(T(0), T(c["at"] - cur))))
            if c["fade"] and name[0] == "V": tr.append(S.Transition(name="Cross Dissolve", transition_type="SMPTE_Dissolve", in_offset=T(c["fade"] // 2), out_offset=T(c["fade"] // 2)))
            tc = so_tc(c)
            clip = S.Clip(name=c["p"].name, source_range=ot.TimeRange(T(tc + c["a"]), T(c["n"])),
                          media_reference=S.ExternalReference(str(where(c["p"])), ot.TimeRange(T(tc), T(c["end"]))))
            clip.metadata["mebo"] = {"so": f"{name}-{c['at']}"}  # hai clip giong het nhau thi thu vien ghi clip sau thanh the rong, Premiere bo ca file
            if c.get("tat"): clip.enabled = False
            if c["note"] and name[0] == "V":
                clip.markers.append(S.Marker(name=c["note"], color="RED" if "MISSING" in c["note"] else "BLUE", marked_range=ot.TimeRange(T(tc + c["a"]), T(1))))
            tr.append(clip); cur = c["at"] + c["n"]
        tl.tracks.append(tr)
    out = Path(o.out); otio.adapters.write_to_file(tl, str(out.with_suffix(".otio")))
    for c in tl.find_clips():
        u = c.media_reference.target_url; c.media_reference.target_url = (PureWindowsPath if re.match(r"[A-Za-z]:", u) else Path)(u).as_uri()
        for m in c.markers: m.marked_range = ot.TimeRange(m.marked_range.start_time - c.media_reference.available_range.start_time, T(1))
    otio.adapters.write_to_file(tl, str(out.with_suffix(".xml")), adapter_name="fcp_xml")
    dau = next((c["d"] for n, L in tr_all.items() if n[0] == "V" for c in L), dict(w=1920, h=1080)); khung = o.size.split("x") if o.size else (dau["w"], dau["h"])
    if o.cho == "davinci":
        mau = {f: cdl(f) for f in {c["lut"] for n, L in tr_all.items() if n[0] == "V" for c in L if c["lut"]}}
        ghi_fcpxml(out.with_suffix(".fcpxml"), o.name, tr_all, fps, khung, where, so_tc, mau)
        out.with_suffix(".mau.json").write_text(json.dumps({Path(f).name: dict(no=round(50 * m[1]) if m else None) for f, m in mau.items()}, ensure_ascii=False), encoding="utf-8")  # no: so go vao o Saturation; null: phai ap LUT tay
    sua_xml(out.with_suffix(".xml"), khung, fps, {"/" + "/".join(where(c["p"]).parts[1:]).lower() for L in tr_all.values() for c in L if not c["d"]["a"]}, tr_all, {"/" + "/".join(where(c["p"]).parts[1:]).lower(): c["d"]["a"].get("channels", 1) for L in tr_all.values() for c in L if c["d"]["a"]})
    with open(out.with_suffix(".bang.csv"), "w", newline="", encoding="utf-8-sig") as f:  # nhung thu timeline khong mang theo
        w = csv.writer(f); w.writerow("moc_giay track clip gain_dB fade_frame lut ghi_chu muc".split())
        for name, L in tr_all.items():
            for c in L: w.writerow([f"{float(c['at'] / fps):.2f}", name, c["p"].name, c["gain"] if name[0] == "A" else "", c["fade"] or "", Path(c["lut"]).name if c["lut"] else "", c["note"], " ".join(f"{t:g}:{v:g}" for t, v in c["muc"]) if name[0] == "A" else ""])
    print("OK", out.with_suffix(".otio"), "+ .xml + .bang.csv |", f"{tl.duration().value / R:.2f}s")

def preview(o, final=None, tr=None):  # final: tham so hinh cua export, tieng giu nguyen dai dong
    fps = rate(o.fps); w, h = map(int, o.size.split("x")); ve = MayVe(o.plan); sec = lambda n: f"{float(n / fps):.6f}"
    enc = ["-c:v", "libx264", "-crf", o.crf, "-preset", "veryfast" if int(o.crf) > 18 else "medium", "-pix_fmt", "yuv420p", "-video_track_timescale", 90000]
    # moi manh cung mot nhan mau: nhan doi giua chung thi FFmpeg khoi dong lai bo ghep, chu tre dan va tieng lech
    nhan = ["-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0:chroma_sample_loc_type=0"]
    r709 = "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709"
    tmp = ["-c:v", "libx264", "-crf", 12, "-preset", "ultrafast", *enc[6:], *nhan]
    app = noi_app(o.plan); kho = app / "doan" if app and shutil.disk_usage(app).free > 20 * 10**9 else None
    if kho: kho.mkdir(exist_ok=True)
    vua = f"scale={w}:{h}:force_original_aspect_ratio=decrease"; fit = f"{vua}:out_color_matrix=bt709:out_range=tv,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},settb=AVTB,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"
    try: _preview(o, final, tr or levels(load(o.plan, fps, co=(w, h), may_ve=ve, phim=True), fps), fps, w, h, sec, enc, tmp, r709, kho, vua, fit, ve)
    finally: ve.dong()

def _preview(o, final, tr, fps, w, h, sec, enc, tmp, r709, kho, vua, fit, ve):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); parts, jobs, lam, dai = [], {}, [], []
        def look(c):  # thu nho roi moi ap LUT: it diem anh hon bon lan voi source 4K
            v = c["d"]["v"]  # khong ghi nhan mau (hoac chi vo file co ghi): coi la bt709, neu khong FFmpeg doan la 601 va doi mau
            g = r709 + "," if v.get("pix_fmt", "").startswith("yuv") and v.get("color_space", "unknown") in ("unknown", "bt709") else ""
            if not c["lut"]: return g + fit
            b = Path(c["lut"]).read_bytes(); k = hashlib.md5(b).hexdigest(); (t / f"{k}.cube").write_bytes(b); trong = "gbrap10le" if v.get("pix_fmt", "").startswith("yuva") else "gbrp10le"
            return (f"{g}{vua}:in_color_matrix=bt709,format={trong}," if g else vua + ",") + f"lut3d={k}.cube,{fit}"
        def dau(x): return str(x) if not isinstance(x, Path) or re.search("[0-9a-f]{20}$", x.stem) else [str(x), x.stat().st_size, x.stat().st_mtime_ns]  # doan ta tu lam: ten da la dau cua noi dung
        def piece(args):  # ten doan la dau cua moi thu lam ra no: file, moc, noi dung LUT, khung hinh, fps
            k = hashlib.md5(json.dumps(["v1", *map(dau, args), *tmp], default=str).encode()).hexdigest(); jobs[k] = [*args, "-an", *tmp]; parts.append((kho or t) / f"{k}.mp4")
        doc = lambda *a: lenh_ff("-nostdin", *a, "-pix_fmt", "rgba", "-f", "rawvideo", "-"); RGB = "scale=in_color_matrix=bt709:in_range=tv,format=rgba"
        def ghi_ve(q): return lenh_ff("-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", fps, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", *tmp, q.resolve())
        def piece_ve(args, n, he, **viec):  # doan phai ve bang Edge: chuyen canh rieng, lop hieu ung, hoa hai lop
            k = hashlib.md5(json.dumps(["e1", *map(dau, args), n, viec, dau_js(), *tmp], default=str).encode()).hexdigest(); jobs[k] = lambda q: ve().ve(doc(*args), w * h * 4 * he, ghi_ve(q), n, fps, cwd=t, W=w, H=h, **viec); return k
        def mot(k):
            q = (kho or t) / f"{k}.mp4"
            try: os.utime(q); xong(); return
            except OSError: pass
            a, tam = jobs[k], q.with_name(f"tam-{os.getpid()}-{k}.mp4"); card = [] if callable(a) else [y for x in a for y in (*(GIAI if x == "-ss" else []), x)]
            try:
                if callable(a): a(tam)
                else:
                    try: ff(*card, tam, cwd=t)
                    except SystemExit: ff(*a, tam, cwd=t)
                try: os.replace(tam, q)
                except PermissionError:  # lenh khac vua lam xong dung doan nay
                    if not q.exists(): raise
            finally: tam.unlink(missing_ok=True)
            lam.append(k); xong()
        dem = []
        def xong(): dem.append(1); may("ghep", len(dem), len(jobs))
        seg = lambda c, off, n: ["-ss", sec(c["a"] + off), "-t", sec(n), "-i", c["p"].resolve()]
        def bien(c, off, n):  # hinh du khong du thi dung o khung mep: phan doc duoc va bo loc them khung
            d = max(0, -(c["a"] + off)); con = max(1, min(n - d, c["end"] - c["a"] - off - d)); s = n - d - con
            return seg(c, off + d, con), f",tpad=start={d}:start_mode=clone:stop={s}:stop_mode=clone,settb=AVTB" if d or s else ""
        cur, V = 0, tr["V1"]
        for i, c in enumerate(V):
            nx = V[i + 1]["fade"] // 2 if i + 1 < len(V) else 0; hd = c["fade"] // 2
            if c["at"] > cur: dai.append((cur, c["at"])); piece(["-f", "lavfi", "-i", f"color=black:s={w}x{h}:r={fps}:d={sec(c['at'] - cur)}"])
            if hd:
                p, n = V[i - 1], 2 * hd
                (x, lx), (y, ly) = bien(p, p["n"] - hd, n), bien(c, -hd, n); dai.append((c["at"] - hd, c["at"] + hd)); A, B = f"[0:v]{look(p)}{lx}[a];[1:v]{look(c)}{ly}[b]", c.get("chuyen") or "mo"
                if B == "mo": piece([*x, *y, "-filter_complex", f"{A};[a][b]xfade=duration={sec(n)}:offset=0", "-frames:v", n])
                else: parts.append((kho or t) / f"{piece_ve([*x, *y, '-filter_complex', f'{A};[a]{RGB}[c];[b]{RGB}[d];[c][d]vstack', '-frames:v', n], n, 2, loai='chuyen', chuyen=B)}.mp4")
            if c["n"] - hd - nx > 0: dai.append((c["at"] + hd, c["at"] + c["n"] - nx)); piece([*seg(c, hd, c["n"] - hd - nx), "-vf", look(c), "-frames:v", c["n"] - hd - nx])
            cur = c["at"] + c["n"]
        with ThreadPoolExecutor(so_luong(3)) as ex: list(ex.map(mot, jobs))
        lop_ve(tr, parts, dai, cur, look, seg, piece_ve, mot, kho or t, sec, fps, w, h, RGB, t)
        (t / "l.txt").write_text("".join("file '" + p.as_posix().replace("'", "'\\''") + "'\n" for p in parts), encoding="utf-8")
        ins, fc, last, au = ["-f", "concat", "-safe", 0, "-i", "l.txt"], [], "0:v", []
        k = 1
        for name, L in tr.items():
            for c in L if name != "V1" else []:
                ins += seg(c, 0, c["n"]); st = sec(c["at"])
                if name[0] == "V":
                    fc += chong(k, look(c), st, last); last = f"x{k}"
                else:
                    fc.append(f"[{k}:a]{loc_tieng(c, fps)}[a{k}]"); au.append(f"[a{k}]")
                k += 1
        if au: fc.append("".join(au) + f"amix={len(au)}:normalize=0{'' if final else ',alimiter=limit=0.84:level=0'},apad[a]")
        mp = ["-map", f"[{last}]" if last != "0:v" else last] + (["-map", "[a]", *(["-c:a", "pcm_f32le"] if final else ["-c:a", "aac", "-b:a", "384k"])] if au else [])
        d0, d1 = getattr(o, "doan", None) or (0, cur)  # chi xuat mot khuc: van ghep du roi moi cat, de nhac va chuyen canh dung y ban xem
        nen(final or [enc], float((d1 - d0) / fps), [*ins, *(["-filter_complex", ";".join(fc)] if fc else []), *mp], ["-movflags", "+faststart", *(["-ss", sec(d0)] if d0 else []), "-t", sec(d1 - d0), Path(o.out).resolve()], t)
        if kho: don_kho(kho, set(jobs))
    print("OK", o.out, f"| doan: lam {len(lam)}, dung lai {len(jobs) - len(lam)}")

def chong(k, nhin, luc, last):  # bo loc dat hinh thu k len tren hinh last tu giay luc
    return [f"[{k}:v]{nhin},format=yuva420p,setpts=PTS+{luc}/TB[o{k}]".replace("pad=", "format=yuva420p,pad=").replace("(oh-ih)/2,", "(oh-ih)/2:color=black@0,", 1), f"[{last}][o{k}]overlay=eof_action=pass[x{k}]"]

def lop_ve(tr, parts, dai, het, look, seg, piece_ve, mot, noi, sec, fps, w, h, RGB, t):  # lop hieu ung va lop hoa: lay phan hinh nam duoi, ve bang Edge, ra mot doan kin dat thay vao cho do
    duoi = []
    for name, L in tr.items():
        if name[0] != "V" or name == "V1": continue
        moi = []
        for c in L:
            hu, hoa = rong(c["p"]) and not c["chu"], hoa_cua(c)
            if not hu and not hoa: moi.append(c); duoi.append(c); continue
            a, b = c["at"], min(c["at"] + c["n"], het); n = b - a
            if n <= 0: continue
            ds = [(p, x, y) for p, (x, y) in zip(parts, dai) if x < b and y > a]; k0 = hashlib.md5(json.dumps([p.stem for p, *_ in ds]).encode()).hexdigest(); l = t / f"l{k0}.txt"
            l.write_text("".join("file '" + p.resolve().as_posix().replace("'", "'\\''") + "'\n" for p, *_ in ds), encoding="utf-8")
            ins, fc, last, k = ["-f", "concat", "-safe", 0, "-i", l.name], [f"[0:v]trim=start_frame={a - ds[0][1]}:end_frame={b - ds[0][1]},setpts=N/({fps})/TB[n0]"], "n0", 1
            for d in duoi:
                if d["at"] < b and d["at"] + d["n"] > a:
                    x, y = max(a, d["at"]), min(b, d["at"] + d["n"]); ins += seg(d, x - d["at"], y - x); fc += chong(k, look(d), sec(x - a), last); last = f"x{k}"; k += 1
            if hu: fc.append(f"[{last}]{RGB}[r]"); viec = dict(loai="lop", fx=c["fx"])
            else: ins += seg(c, 0, n); s = "scale=in_color_matrix=bt709:in_range=tv," if not c["d"]["v"].get("pix_fmt", "").startswith(("argb", "rgba")) else ""; fc += [f"[{last}]{RGB}[u]", f"[{k}:v]{s}format=rgba,settb=AVTB,setpts=N/({fps})/TB[v]", "[u][v]vstack[r]"]; viec = dict(loai="hoa", hoa=hoa)
            q = piece_ve([*ins, "-filter_complex", ";".join(fc), "-map", "[r]", "-frames:v", n], n, 1 if hu else 2, **viec); mot(q)
            m = {**c, "p": noi / f"{q}.mp4", "a": 0, "n": n, "end": n, "lut": None, "chinh": "", "fx": ""}; m["d"] = probe(m["p"]); moi.append(m); duoi.append(m)
        tr[name] = moi

def nen(cach, giay, vao, ra, cwd=None):  # thu tung cach nen: card dang ban hoac hong thi ve CPU
    for i, c in enumerate(cach):
        try: return ff_theo("nen", giay, *vao, *c, *ra, cwd=cwd)
        except SystemExit:
            if i == len(cach) - 1: raise
            print("card khong nen duoc, chuyen sang CPU")

def layers(o):  # moi track mot file, cung bat dau o giay 0 va dai bang V1, de tha vao CapCut la khop
    fps = rate(o.fps); w, h = o.size.split("x"); tr = levels(load(o.plan, fps, co=(int(w), int(h)), bao_bo=False), fps); out = Path(o.outdir); out.mkdir(parents=True, exist_ok=True)
    tam = tempfile.TemporaryDirectory(dir=out.resolve().parent); tr = {t: L for t, L in mang_theo(o, tr, fps, (int(w), int(h)), Path(tam.name) / "ve").items() if not L[0].get("tat")}
    cuoi = tr["V1"][-1]; n = cuoi["at"] + cuoi["n"]; sec = lambda x: f"{float(x / fps):.6f}"
    def ten(t, L):
        if t[0] == "V": return "Chữ" if t != "V1" and all(re.match(r"T\d+_", c["p"].name) or c["note"].startswith("CHU") for c in L) else "Hình"
        return {"A1": "Tiếng thật", "A2": "Nhạc"}.get(t, "Hiệu ứng")
    for t, L in tr.items():
        q = (out / f"{t} {ten(t, L)}").resolve(); ins = [x for c in L for x in ("-ss", sec(c["a"]), "-t", sec(c["n"]), "-i", c["p"].resolve())]
        if t == "V1": preview(SimpleNamespace(plan=o.plan, out=f"{q}.mp4", fps=o.fps, size=o.size, crf=16), tr={"V1": L}); continue
        if t[0] == "A":
            fc = [f"[{k}:a]{loc_tieng(c, fps)}[a{k}]" for k, c in enumerate(L)] + ["".join(f"[a{k}]" for k in range(len(L))) + f"amix={len(L)}:normalize=0,alimiter=limit=0.98:level=0,apad[a]"]
            ff(*ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", 48000, "-c:a", "pcm_s24le", "-t", sec(n), f"{q}.wav"); continue
        with tempfile.TemporaryDirectory() as d:
            fc, last = [f"color=black@0:s={w}x{h}:r={fps}:d={sec(n)},format=yuva444p10le[x]"], "x"
            for k, c in enumerate(L):
                mau = ""
                if c["lut"]: shutil.copy(c["lut"], Path(d) / f"{k}.cube"); mau = f"lut3d={k}.cube,"
                fc.append(f"[{k}:v]{mau}format=yuva444p10le,scale={w}:{h}:force_original_aspect_ratio=decrease:out_color_matrix=bt709:out_range=tv,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black@0,setsar=1,fps={fps},setpts=PTS+{sec(c['at'])}/TB[o{k}]")
                fc.append(f"[{last}][o{k}]overlay=eof_action=pass:format=auto[x{k}]"); last = f"x{k}"
            ff(*ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-c:v", "prores_ks", "-profile:v", 4444, "-pix_fmt", "yuva444p10le", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-t", sec(n), f"{q}.mov", cwd=d)
    tam.cleanup(); print("OK", out)

def loud(e): return tuple(float(re.findall(k + r":\s+(-?[\d.]+|-?inf) " + u, e)[-1]) for k, u in (("I", "LUFS"), ("Peak", "dBFS")))

def plan_rieng(o, tam):  # ban sao plan bo phu de hoac bo nhac; duong dan tinh tu folder cua plan nen ban sao nam canh no
    with open(o.src, encoding="utf-8-sig", newline="") as f: r = csv.DictReader(f); cot, dong = list(r.fieldnames or []), list(r)
    goc = Path(o.src).resolve().parent
    def nhac(d): q = [x.lower() for x in Path(os.path.normpath(goc / (d.get("file") or "").strip())).parts[:-1]]; return any(a == "sound" and b == "music" for a, b in zip(q, q[1:]))
    pd = lambda d: (d.get("chu") or "").startswith("@") or "pd:1" in (d.get("kieu") or "").split()
    with open(tam, "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, cot, extrasaction="ignore", restval=""); w.writeheader(); w.writerows(d for d in dong if not (o.bo_phu_de and pd(d) or o.bo_nhac and nhac(d)))

def tron_tieng(o, fps, out):  # chi tieng: tron moi lop tieng, khong dung hinh
    tr = levels(load(o.src, fps, bao_bo=False), fps); cuoi = tr["V1"][-1]; d0, d1 = o.doan or (0, cuoi["at"] + cuoi["n"]); sec = lambda x: f"{float(x / fps):.6f}"
    ds = [c for t, L in tr.items() if t[0] == "A" for c in L]
    if not ds: sys.exit("LOI: phim nay khong co tieng")
    ff_theo("nen", float((d1 - d0) / fps), *[x for c in ds for x in ("-ss", sec(c["a"]), "-t", sec(c["n"]), "-i", c["p"].resolve())], "-filter_complex", ";".join([f"[{k}:a]{loc_tieng(c, fps)}[a{k}]" for k, c in enumerate(ds)] + ["".join(f"[a{k}]" for k in range(len(ds))) + f"amix={len(ds)}:normalize=0,apad[a]"]),
            "-map", "[a]", "-c:a", "pcm_f32le", "-ar", 48000, *(["-ss", sec(d0)] if d0 else []), "-t", sec(d1 - d0), out)

def export(o):  # plan.csv hoac master .mov tu Resolve -> ban cuoi dung loudness; hinh chi nen mot lan
    la_plan = o.src.lower().endswith(".csv")
    if la_plan and (o.bo_phu_de or o.bo_nhac):
        tam = Path(o.src).with_name(f".xuat-{os.getpid()}.csv")
        try: plan_rieng(o, tam); return _export(SimpleNamespace(**{**vars(o), "src": str(tam)}))
        finally: tam.unlink(missing_ok=True)
    _export(o)

def _export(o):
    M, out = float(o.mbps), Path(o.out); fps = rate(o.fps); wav, pro = out.suffix.lower() == ".wav", o.prores
    o.doan = (round(o.tu * fps), round(o.den * fps)) if o.den else None
    if o.doan and o.doan[1] <= o.doan[0]: sys.exit("LOI: khuc xuat phai co giay cuoi sau giay dau")
    vc = ["-c:v", "libx265", "-preset", "medium", "-crf", 18, "-tag:v", "hvc1"] if o.h265 else ["-c:v", "libx264", "-preset", "slow", "-b:v", f"{M}M", "-maxrate", f"{M * 1.5}M", "-bufsize", f"{M * 2}M"]
    chung = ["-pix_fmt", "yuv420p", "-video_track_timescale", 90000, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    cach = [[*vc, *chung]]; app = noi_app(*([o.src] if o.src.lower().endswith(".csv") else []), out.parent)
    if pro: cach = [[*PRORES]]
    elif not o.h265 and (loai := dung_card(o, app)): cach.insert(0, [*NEN[loai], *vc[4:], *chung, "-pix_fmt", "nv12"])
    if out.exists(): sys.exit("LOI: file da co, dat ten so tiep theo")
    with tempfile.TemporaryDirectory(dir=out.resolve().parent) as t:
        m = Path(t) / "m.mov"
        if wav: tron_tieng(o, fps, m)
        elif o.src.lower().endswith(".csv"):
            doi = o.fps_ra and rate(o.fps_ra) != fps; n = Path(t) / "n.mov" if doi else m
            preview(SimpleNamespace(plan=o.src, out=n, fps=o.fps, size=o.size, crf=14, doan=o.doan), [[*PRORES]] if doi else cach)
            if doi: nen(cach, probe(n)["dur"], ["-i", n, "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"fps={rate(o.fps_ra)}", "-c:a", "pcm_f32le", "-ar", 48000], [m])  # dung theo fps cua phim roi moi doi, de moi canh giu dung cho so voi nhac
        else: nen(cach, probe(o.src)["dur"], ["-i", o.src, "-map", "0:v:0", "-map", "0:a:0?", "-c:a", "pcm_f32le", "-ar", 48000], [m])
        cuoi = ["-c:a", "pcm_s24le", "-ar", 48000] if wav or pro else ["-c:a", "aac", "-b:a", f"{o.aac}k", "-ar", 48000]; hinh = ["-vn"] if wav else ["-c:v", "copy", *(["-tag:v", "hvc1"] if o.h265 else []), "-movflags", "+faststart"]
        if not probe(m)["a"]: ff("-i", m, "-c", "copy", "-movflags", "+faststart", out); print("OK", out, "(khong co tieng)"); return
        if o.giu_tieng:  # giu nguyen do to, chi chan dinh cho khoi vo tieng
            ff("-i", m, *hinh, "-af", "aresample=192000,alimiter=limit=0.84:level=0,aresample=48000", *cuoi, out); may("tieng", 5, 5); print(f"OK {out}: giu nguyen do lon"); return
        chain = lambda g: f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000"; g, first = 0.0, None
        for k in range(4):  # limiter an bot mot chut nen do lai vai lan
            may("tieng", k, 5)
            I, P = loud(ff("-i", m, "-vn", "-af", (chain(g) if k else "anull") + ",ebur128=peak=true", "-f", "null", "-")[1]); first = first or (I, P)
            if I < -70 or k and abs(I - o.lufs) < .2: break
            g += o.lufs - I
        ff("-i", m, *hinh, "-af", chain(g), *cuoi, out); may("tieng", 5, 5)
    print(f"OK {out}: tieng goc {first[0]} LUFS, dinh {first[1]} dB, da chinh {g:+.1f} dB")
    if first[1] + g > 5: print(f"XEM LAI: limiter phai ep {first[1] + g + 1.5:.0f} dB o dinh, nen ha tieng dot ngot trong plan")

def match(o):  # bang khung giua moi shot tren V1 (da ap LUT) + so do, de tim shot lech mau
    import numpy as np
    from PIL import Image, ImageDraw
    fps = rate(o.fps); V = load(o.plan, fps)["V1"]; H, C, T = 240, *((6, 30) if nhin_ro(o.plan) else (8, 10**6)); xem = []
    def grab(c):
        with tempfile.TemporaryDirectory() as t:
            use = c["lut"] and not o.raw
            if use: shutil.copy(c["lut"], Path(t) / "a.cube")
            ff("-ss", f"{float((c['a'] + c['n'] // 2) / fps):.3f}", "-i", c["p"].resolve(), "-frames:v", 1, "-vf", ("lut3d=a.cube," if use else "") + f"scale=-2:{H}", "a.png", cwd=t)
            xem.append(1); may("do mau", len(xem), len(V)); return Image.open(Path(t) / "a.png").convert("RGB")
    with ThreadPoolExecutor(so_luong(4)) as ex: A = list(ex.map(grab, V))
    W = max(a.width for a in A); trang = [Image.new("RGB", (C * W, -(-min(T, len(A) - i) // C) * (H + 30))) for i in range(0, len(A), T)]; S = []; ra = Path(o.out)
    for i, (a, c) in enumerate(zip(A, V)):
        f = np.asarray(a, "f4"); y = f @ np.array([.2126, .7152, .0722], "f4"); lo, p85, p97, hi = np.percentile(y, [2, 85, 97, 98]); z = f[(y >= p85) & (y <= p97)].mean(0)
        S.append((float(y.mean()), float(z[0] - z[2]), float(lo), float(hi))); im = trang[i // T]; g = ImageDraw.Draw(im); x, q = i % C * W, i % T // C * (H + 30); im.paste(a, (x, q + 30))
        g.text((x + 2, q + 2), f"{i + 1}  {float(c['at'] / fps):.1f}s\nY{y.mean():.0f} {lo:.0f}-{hi:.0f} RB{z[0] - z[2]:+.0f}", fill="yellow")
    ten = [ra.with_name(f"{ra.stem}-{k}{ra.suffix}") if k > 1 else ra for k in range(1, len(trang) + 1)]
    for f, im in zip(ten, trang): im.save(f, quality=88)
    print(f"{', '.join(map(str, ten))}: {len(A)} shot. Y sang trung binh, khoang 2-98%, RB do tru xanh o vung sang (duong la am)")
    if o.hero:  # so voi shot chuan: chan den, dinh trang truoc, mau sau
        h = S[o.hero - 1]
        for i in [int(k) for k in o.shots.split(",")] if o.shots else range(1, len(S) + 1):
            x = S[i - 1]; print(f"shot {i} so voi {o.hero}: den {x[2] - h[2]:+.0f}, trang {x[3] - h[3]:+.0f}, trung binh {x[0] - h[0]:+.0f}, am {x[1] - h[1]:+.0f}")
        return
    for i in range(1, len(S)):
        dy, db = S[i][0] - S[i - 1][0], S[i][1] - S[i - 1][1]
        if abs(dy) > 45 or abs(db) > 35: print(f"XEM LAI shot {i} -> {i + 1} ({float(V[i]['at'] / fps):.1f}s): sang {dy:+.0f}, am {db:+.0f}")

def pace(o):  # do nhip dung cua plan.csv, hoac cua video mau (chi thay cat thang, khong thay dissolve)
    if o.src.lower().endswith(".csv"):
        fps = rate(o.fps); V = load(o.src, fps, tho=True)["V1"]; L = [float(c["n"] / fps) for c in V]; F = [c["fade"] for c in V if c["fade"]]
    else:
        d = probe(o.src); _, e = ff("-i", o.src, "-an", "-vf", "scale=320:-2,scdet=t=10", "-f", "null", "-")
        T = [0.0] + [float(x) for x in re.findall(r"lavfi.scd.time: ([\d.]+)", e)] + [d["dur"]]; L = [b - a for a, b in zip(T, T[1:]) if b - a > .1]; F = []
    tot, med = sum(L), statistics.median(L); at, sec = 0, [[] for _ in range(5)]
    for x in L: sec[min(4, int((at + x / 2) / tot * 5))].append(x); at += x
    print(f"{len(L)} shot, {tot:.1f}s | trung vi {med:.2f}s | ngan nhat {min(L):.2f}s, dai nhat {max(L):.2f}s")
    print("tung phan 20%:", " | ".join(f"{len(x)} shot, tv {statistics.median(x):.2f}s" if x else "-" for x in sec))
    mid = sorted(L[1:-1] or L); q1, q3 = mid[len(mid) // 4], mid[len(mid) * 3 // 4]; meds = [statistics.median(x) for x in sec if x]
    if len(L) > 7 and q3 / q1 < 1.8: print(f"XEM LAI nhip deu: nua so shot nam trong {q1:.1f}-{q3:.1f}s (dung neu co y: recap theo phach, vlog yen tinh)")
    if len(L) > 7 and max(meds) / min(meds) < 1.5: print("XEM LAI cac phan cung mot toc do, chua co doan don nhip hoac doan nghi")
    if len(F) > 3 and max(set(F), key=F.count) and F.count(max(set(F), key=F.count)) / len(F) > .8: print(f"XEM LAI {len(F)} dissolve gan nhu cung do dai {max(set(F), key=F.count)} frame")
    if o.src.lower().endswith(".csv"): xem_hai(o.src, fps)

def la_hai(plan):  # nguoi dung chon the loai Hai trong brief.md canh plan
    try: x = unicodedata.normalize("NFC", (Path(plan).resolve().parent / "brief.md").read_text(encoding="utf-8-sig"))
    except OSError: return False
    return bool(re.search(r"(?im)^[-*\s]*(?:thể loại|kiểu video)\b.*\bhài\b", x))

def soat_hai(plan, fps):  # doc dau [gài 1: kiểu] [nghỉ 1: 2-3] [chốt 1] [phản ứng 1] trong note, tra ve cac cho nen xem lai
    T = load(plan, fps, tho=True); M, ra, thay, tat = {}, [], set(), {t for t, L in T.items() if any(c.get("lopdb") == "tat" for c in L)}; s = lambda n: float(n / fps)
    for L in T.values():
        for c in L:
            for loai, so, them in re.findall(r"\[(gài|nghỉ|chốt|phản ứng) (\d+)(?::\s*([^\]]*))?\]", unicodedata.normalize("NFC", c["note"]).lower()):
                if (c["row"], loai, so) in thay: continue
                thay.add((c["row"], loai, so)); a, b = c["at"], c["at"] + c["n"]
                if loai == "nghỉ" and (m := re.match(r"([\d.]+)\s*-\s*([\d.]+)", them)): a, b = a + round(float(m[1]) * fps), a + round(float(m[2]) * fps)
                M.setdefault(int(so), {}).setdefault(loai, []).append((a, b, them.strip()))
    if not M: return ["chua danh dau mieng hai nao trong cot note"]
    for n, m in sorted(M.items()):
        if x := [ten for k, ten in (("gài", "gai"), ("chốt", "chot"), ("phản ứng", "phan ung")) if k not in m]: ra.append(f"mieng {n} thieu {', '.join(x)}")
        elif min(x[0] for x in m["chốt"]) < min(x[0] for x in m["gài"]): ra.append(f"mieng {n} chot truoc khi gai")
        for a, b, _ in m.get("nghỉ", []):
            de = [f"dong {c['row']}" for t, L in T.items() for c in L if t not in ("V1", "A1") and t not in tat and (c["chu"] and a <= c["at"] < b or t[0] == "A" and c["at"] < b and c["at"] + c["n"] > a and not im_o(c, (a + b) / 2, fps))]
            if de: ra.append(f"mieng {n} cho nghi {s(a):.1f}-{s(b):.1f}s bi de boi {', '.join(de)}")
    kieu = [next((x[2] for k in ("gài", "chốt") for x in m.get(k, []) if x[2]), "") for m in M.values()]
    ra += [f"kieu '{k}' dung {kieu.count(k)} lan, tu lan thu ba phai doi" for k in dict.fromkeys(kieu) if k and kieu.count(k) >= 3]
    at = sorted(min(x[0] for x in m["chốt"]) for m in M.values() if "chốt" in m); g = [b - a for a, b in zip(at, at[1:])]
    if len(g) >= 3 and statistics.pstdev(g) < .15 * statistics.mean(g): ra.append(f"{len(at)} mieng roi cach deu {s(statistics.mean(g)):.1f}s, nguoi xem doan duoc")
    return ra

def im_o(c, t, fps):  # tieng nay da ha tu 20 dB o khung t khong
    M, x = c["muc"], float((t - c["at"]) / fps)
    if not M: return False
    if x <= M[0][0] or x >= M[-1][0]: return (M[0] if x <= M[0][0] else M[-1])[1] <= -20
    (a, p), (b, q) = next(z for z in zip(M, M[1:]) if z[0][0] <= x <= z[1][0])
    return p + (q - p) * (x - a) / (b - a or 1) <= -20

def xem_hai(plan, fps):
    if la_hai(plan):
        for x in soat_hai(plan, fps): print("XEM LAI hai:", x)

def qc(o):
    d, bad, warn = probe(o.file), [], []; v, a = d["v"], d["a"]
    if not v: bad.append("KHONG CO HINH")
    if not a: bad.append("khong co tieng")
    if not v: return print("FAIL", bad)
    if v["codec_name"] == "h264" and v["pix_fmt"] != "yuv420p": bad.append(f"H.264 {v['pix_fmt']}: nhieu may chi nghe tieng, khong thay hinh")
    if v["codec_name"] == "hevc" and v.get("codec_tag_string") != "hvc1" and Path(o.file).suffix.lower() != ".mkv": warn.append("HEVC khong co tag hvc1 (Apple khong mo)")
    if d["vfr"]: bad.append("fps khong deu (VFR)")
    if o.fps and d["fps"] != rate(o.fps): bad.append(f"fps {float(d['fps']):.3f}, can {o.fps}")
    if o.size and o.size != f"{d['w']}x{d['h']}": bad.append(f"khung {d['w']}x{d['h']}, can {o.size}")
    if a and abs(float(v.get("duration", d["dur"])) - float(a.get("duration", d["dur"]))) > .15: bad.append("do dai hinh va tieng lech nhau")
    ex = ThreadPoolExecutor(1); loi = ex.submit(ff, "-v", "error", "-i", o.file, "-f", "null", "-"); may("kiem", 0, 1)
    out, e = ff("-i", o.file, "-filter_complex", "[0:v:0]scale=320:-2,format=yuv420p,split[p][q];[p]blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.001:d=1.5,nullsink;"
        "[q]tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-[z]" + (";[0:a:0]silencedetect=n=-50dB:d=2,ebur128=peak=true[s]" if a else ""),
        "-map", "[z]", *(["-map", "[s]"] if a else []), "-f", "null", "-")
    ex.shutdown()
    if (x := loi.result()[1].strip()): bad.append("loi giai ma: " + x[:200])
    D = [float(x) for x in re.findall(r"YAVG=([\d.]+)", out)]; fps = float(d["fps"]); tc = lambda n: f"{int(n / fps // 60)}:{n / fps % 60:05.2f}"
    near = lambda i: statistics.median(D[max(0, i - 6):i] + D[i + 1:i + 7] or [0])
    cuts = [i for i in range(len(D)) if D[i] > 12 and D[i] > 4 * near(i)]
    dup = [i for i in range(3, len(D) - 3) if near(i) > .8 and D[i] < .12 * near(i)]
    still, runs = [], []  # tu 4 frame lap lien nhau la dung hinh (title tinh, freeze), khong phai giat
    for i in range(1, len(D)):
        if D[i] < .3 and D[i - 1] < .3 and runs and runs[-1][1] == i - 1: runs[-1][1] = i
        elif D[i] < .3: runs.append([i, i])
    for x, y in runs:
        if y - x >= 3:
            if any(x <= i <= y for i in dup): still.append(x)
            dup = [i for i in dup if not x <= i <= y]
    if still: warn.append(f"dung hinh ngan (title tinh thi bo qua): {[tc(i) for i in still[:20]]}")
    tr = load(o.plan, d["fps"]) if o.plan else {}; V = tr.get("V1", []); found = cuts
    low = [(c["at"], c["at"] + c["n"]) for c in V if c["d"]["src"] and c["d"]["src"] < fps * .95]
    soft = [i for i in dup if any(x <= i <= y for x, y in low)]; dup = [i for i in dup if i not in soft]
    if soft: warn.append(f"{len(soft)} frame lap do source quay fps thap, can xem bang mat")
    if V:  # cut lay tu plan; cut do duoc ma plan khong co thi bao rieng
        edge = {c["at"] + k for n, L in tr.items() if n[0] == "V" for c in L for k in (0, c["n"])}
        odd = [i for i in found if min(abs(i - x) for x in edge) > 1 and not any(x <= i <= y for x, y in low)]
        if odd: warn.append(f"{len(odd)} cho hinh doi dot ngot khong co trong plan (frame thua, cut san trong source, den chop?): {[tc(i) for i in odd[:20]]}")
        cuts = sorted({c["at"] for c in V if c["at"]} | set(odd))
    flash = [tc(b) for x, b in zip([0, *cuts], cuts) if 0 < b - x < 7]
    if flash: warn.append(f"shot duoi 7 frame (flash/jump cut?): {flash[:20]}")
    if dup: (bad if len(dup) > len(D) * .01 else warn).append(f"{len(dup)} frame lap (giat): {[tc(i) for i in dup[:20]]}")
    for k, rx in dict(den=r"black_start:([\d.]+) black_end:([\d.]+)", dung_hinh=r"freeze_start: ([\d.]+)", im_lang=r"silence_start: ([\d.]+)").items():
        if m := re.findall(rx, e): warn.append(f"{k}: {m[:15]}")
    if a:
        I, P = loud(e)
        print(f"am thanh: {I} LUFS, true peak {P} dBTP")
        if P > -1: bad.append(f"true peak {P} > -1 dBTP")
        if abs(I - o.lufs) > 1.5: warn.append(f"loudness {I}, muc tieu {o.lufs}")
    total = len(D) + 1  # storyboard: dau, giua, cuoi moi shot, 2 shot mot hang, 12 shot mot trang
    pick = sorted({min(n, total - 1) for x, y in zip([0, *cuts], [*cuts, total]) for n in (x, (x + y) // 2, y - 1)}); base = Path(o.file).with_suffix("")
    for old in base.parent.glob(base.name + ".board*.jpg"): old.unlink()
    cot, co = (9, "240:-2") if nhin_ro(o.file) and d["h"] > d["w"] else (6, "-2:240")  # phim doc: khung rong 135 thi AI de nhin nham
    for g in range(0, len(pick), 36):
        P = pick[g:g + 36]; sel = "+".join(f"eq(n,{n - P[0]})" for n in P)
        ff("-ss", f"{max(0, (P[0] - .5) / fps):.4f}", "-i", o.file, "-vf", f"select='{sel}',scale={co},tile={cot}x{-(-len(P) // cot)}", "-frames:v", 1, "-fps_mode", "vfr", f"{base}.board{g // 36 + 1:02d}.jpg")
    if nhin_ro(o.file):
        for g in range(0, len(pick), 36): print(f"khung trang {g // 36 + 1}:", " ".join(tc(n) for n in pick[g:g + 36]))
    print("storyboard:", f"{base}.board01.jpg ... {(len(pick) + 35) // 36} trang")
    print(f"{d['w']}x{d['h']} {fps:.3f}fps {v['codec_name']} {v['pix_fmt']} {d['dur']:.2f}s {int(v.get('bit_rate', 0)) / 1e6:.1f}Mbps, {len(cuts)} cut")
    for x in bad: print("FAIL", x)
    for x in warn: print("XEM LAI", x)
    print("KET QUA:", "KHONG DAT" if bad else "DAT PHAN TU DONG, con phai xem bang mat")

def xong(o):  # mot lenh thay cho build, preview, qc va match; hai buoc kiem chay cung luc
    out = Path(o.out); out.parent.mkdir(parents=True, exist_ok=True)
    if o.timeline: Path(o.timeline).parent.mkdir(parents=True, exist_ok=True); build(SimpleNamespace(plan=o.plan, out=o.timeline, fps=o.fps, name=o.name or Path(o.timeline).stem, root=None, home=None, cho=o.cho, size=None, tieng=None))
    preview(SimpleNamespace(plan=o.plan, out=o.out, fps=o.fps, size=o.size, crf=20))
    goi = lambda *a: sp.run([sys.executable, "-X", "utf8", __file__, *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    with ThreadPoolExecutor(2) as ex: ds = list(ex.map(lambda a: goi(*a), (("match", o.plan, out.with_suffix(".mau.jpg"), "--fps", o.fps), ("qc", out, "--fps", o.fps, "--size", o.size, "--plan", o.plan))))
    for r in ds: print(r.stdout, r.stderr, sep="")
    xem_hai(o.plan, rate(o.fps))
    if any(r.returncode for r in ds): sys.exit("LOI: buoc kiem khong chay het")

A = argparse.ArgumentParser(); s = A.add_subparsers(required=True)
def cmd(f, *args):
    p = s.add_parser(f.__name__); p.set_defaults(f=f)
    for n, kw in args: p.add_argument(n, **kw)
r, FPS, SIZE = dict(required=True), ("--fps", dict(required=True)), ("--size", dict(default="1920x1080"))
num = lambda n, d: (n, dict(type=float, default=d))
cmd(scan, ("src", dict(nargs="+")), ("out", {}), ("--fps", {}), ("--o", dict(type=int, default=240)))
cmd(do_card)
cmd(soi, ("file", {}), ("out", {}), num("--tu", 0), num("--den", 0))
cmd(convert, ("file", {}), ("out", {}), FPS, ("--start", {}), ("--end", {}), ("--dnx", dict(action="store_true")), ("--rotate", dict(type=int, default=0, choices=[0, 90, 180, 270])), ("--fill", {}), num("--cx", .5), num("--cy", .5), num("--zoom", 1), num("--slow", 1), num("--push", 0), ("--clean", {}))
cmd(prep, ("plan", {}), ("outdir", {}), ("newplan", {}), FPS, ("--fill", {}))
cmd(locgiong, ("file", {}), ("out", {}), num("--start", 0), num("--end", 0), ("--muc", dict(default="giong", choices=list(GIONG))))
cmd(beat, ("file", {}))
cmd(card, ("text", {}), ("out", {}), FPS, SIZE, ("--font", r), num("--sec", 3), num("--x", .5), num("--y", .5), ("--sub", {}), ("--font2", {}), ("--px", dict(type=int)), num("--fade", .4), ("--alpha", dict(action="store_true")))
cmd(lut, ("out", {}), *[num("--" + n, 0) for n in "exposure temp tint contrast sat black high".split()], num("--pivot", .5))
cmd(build, ("plan", {}), ("out", {}), FPS, ("--name", r), ("--root", {}), ("--home", {}), ("--cho", dict(default="premiere", choices=["premiere", "davinci"])), ("--size", {}), ("--tieng", {}))
cmd(layers, ("plan", {}), ("outdir", {}), FPS, SIZE)
cmd(preview, ("plan", {}), ("out", {}), FPS, ("--size", dict(default="960x540")), ("--crf", dict(default=20)))
cmd(match, ("plan", {}), ("out", {}), FPS, ("--raw", dict(action="store_true")), ("--hero", dict(type=int)), ("--shots", {}))
cmd(export, ("src", {}), ("out", {}), ("--fps", dict(default="30")), SIZE, num("--mbps", 16), num("--lufs", -14), ("--h265", dict(action="store_true")), ("--card", dict(choices=["auto", "khong"])), ("--prores", dict(action="store_true")), ("--aac", dict(type=int, default=384)),
    ("--giu-tieng", dict(action="store_true")), ("--bo-phu-de", dict(action="store_true")), ("--bo-nhac", dict(action="store_true")), num("--tu", 0), num("--den", 0), ("--fps-ra", dict(default="", help="fps cua file ra khi khac fps cua phim")))
cmd(pace, ("src", {}), ("--fps", dict(default="30")))
cmd(qc, ("file", {}), ("--fps", {}), ("--size", {}), ("--plan", {}), num("--lufs", -14))
cmd(xong, ("plan", {}), ("out", {}), FPS, ("--size", dict(default="960x540")), ("--timeline", {}), ("--name", {}), ("--cho", dict(default="premiere", choices=["premiere", "davinci"])))
if __name__ == "__main__":
    for st in (sys.stdout, sys.stderr): st.reconfigure(encoding="utf-8")
    o = A.parse_args(); goc = noi_app(*[x for x in (getattr(o, k, None) for k in ("plan", "src", "file", "out")) if isinstance(x, str)])
    if goc and o.f in (scan, preview, export, match, qc, xong): MAY["f"] = goc / f"may/{o.f.__name__}.json"
    try: may("bat dau", 0, 1); o.f(o)
    except BaseException as e:
        if not isinstance(e, SystemExit) or e.code: MAY["luc"] = 0; may("loi", 1, 1)
        raise
    may("xong", 1, 1)
