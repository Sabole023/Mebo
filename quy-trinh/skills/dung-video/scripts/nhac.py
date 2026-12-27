"""nhac.py - do | duoi | ghep | soi | tach | moc   (chạy từ gốc dự án, nằm cạnh vedit.py)
do    đo nhịp, chỗ dâng, đỉnh, đoạn lắng và đoạn kết của từng bài
duoi  tạo phần đuôi ngân để đặt sau chỗ nhạc dừng
ghep  ghép các phương án trong phuong-an.json vào bản dựng thô để người dùng nghe thử
soi   bắt lỗi nhạc trong plan: tắt ngoài ý muốn, vụn, đổi sai chỗ, phẳng, lệch đỉnh, kết cụt
tach  plan không có dòng nhạc, để xuất bản không nhạc
moc   ghi bài nào vào ở giây nào, để gắn lại nhạc khi đăng
Công cụ chỉ đo số. Nhạc có hợp cảm xúc hay không là do người nghe quyết."""
import argparse, csv, json, os, re, subprocess as sp, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import vedit

IM = 1.0           # giây: im lâu hơn mà không có chủ ý là lỗi
VUN = 20.0         # giây: đoạn nhạc ngắn hơn là vụn
QUANH_DINH = 8.0   # giây: không đổi bài trong khoảng này quanh đỉnh
CHENH = 4.0        # dB: nhạc ở đỉnh phải to hơn đoạn mở ít nhất từng này
LECH_DINH = 2.0    # giây
NGAN = 60.0        # giây: phim ngắn hơn thì không xét đoạn vụn
DUOI_EM = 3.0      # giây: nhạc đã tắt êm thì phần im cuối phim được dài tới đây
LECH_CHUONG = 3.0  # giây: đổi bài phải gần chỗ sang chương
SR, BUOC = 8000, .5
NHAC = Path("Project/Docs/nhac")


def loi(chu): sys.exit("LOI: " + chu)
def so_bai_toi_da(dai): return 1 if dai < 90 else 2 if dai <= 150 else 3 if dai <= 240 else 3 + int(-(-(dai - 240) // 90))
def phut(t): return f"{int(t // 60)}:{t % 60:04.1f}"


def doc(ten):
    try: return json.loads((NHAC / ten).read_text(encoding="utf-8-sig"))
    except FileNotFoundError: loi(f"chưa có {(NHAC / ten).as_posix()}")
    except ValueError as e: loi(f"{(NHAC / ten).as_posix()} sai định dạng: {e}")


def ghi(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_name(p.name + ".tam")
    t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, p)


def giai_ma(p, tu=None, dai=None, sr=SR, kenh=1):
    r = sp.run(["ffmpeg", "-v", "error", "-nostdin", *(["-ss", f"{tu:.6f}"] if tu else []), *(["-t", f"{dai:.6f}"] if dai else []), "-i", str(p), "-map", "0:a:0", "-ac", str(kenh), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout[:len(r.stdout) // 4 * 4], np.float32)
    if r.returncode or not len(x): loi(f"không đọc được tiếng của {p}")
    return x


# --- Đo ---
def cong_suat(x, buoc=BUOC):
    k = int(SR * buoc); n = -(-len(x) // k)
    return (np.pad(x, (0, n * k - len(x))).reshape(n, k).astype(float) ** 2).mean(1)


def db(p): return 10 * np.log10(np.maximum(p, 1e-9))


def muot(p, giay, buoc=BUOC):  # trung bình trượt, hai đầu chia đúng số ô có thật
    k = min(len(p), max(1, round(giay / buoc))); o = np.ones(k)
    return np.convolve(p, o, "same") / np.convolve(np.ones(len(p)), o, "same")


def cua_so(p, giay=8.0):  # (giây ở giữa, công suất) của mọi cửa sổ dài `giay`
    k = min(len(p), round(giay / BUOC)); c = np.concatenate([[0], np.cumsum(p)])
    return (np.arange(len(p) - k + 1) + k / 2) * BUOC, (c[k:] - c[:-k]) / k


def khoang(dung, buoc=BUOC):  # các khoảng liền nhau mà điều kiện đúng
    d = np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(dung, int), [0]])))
    return [(a * buoc, b * buoc) for a, b in zip(d[::2], d[1::2])]


def ket_em(x):  # tiếng cuối có tắt dần không, hay bị cắt ngang
    L = db(cong_suat(x, .05)); L = L[:max(1, int(np.flatnonzero(L > L.max() - 45)[-1]) + 1)]
    nen = db(cong_suat(x[-SR * 60:], .05)); nen = np.median(nen[nen > nen.max() - 30]) if len(nen) else -90
    to, con = np.flatnonzero(L > nen - 8), np.flatnonzero(L > nen - 26)
    return bool(len(to) and (con[-1] - to[-1]) * .05 >= .5)


def cho_dang(L):  # tăng ít nhất 4 dB trong tối đa 16 giây
    ra, i, xa = [], 0, round(16 / BUOC)
    while i < len(L) - 1:
        v = L[i:i + xa + 1]; j = i + int(np.argmax(v))
        if L[j] - L[i] >= 4 and L[i] <= v[:j - i + 1].min() + .01:
            d = i + int(np.flatnonzero(L[i:j + 1] <= L[i] + .5)[-1]); c = d + int(np.flatnonzero(L[d:j + 1] >= L[j] - .5)[0])
            if ra and d * BUOC - ra[-1][1] <= 2: ra[-1][1] = c * BUOC
            else: ra.append([d * BUOC, c * BUOC])
            i = max(c, i + 1)
        else: i += 1
    return ra


def do_bai(p):
    x = giai_ma(p); P = cong_suat(x); L = db(muot(P, 4)); t, W = cua_so(P)
    giua = L[8:-8] if len(L) > 32 else L
    try: bpm, dau, ro, _ = vedit.nhip(p)
    except ValueError: bpm, dau, ro = 0, 0, 0
    dinh = db(W).max()
    return {"dai": round(len(x) / SR, 2), "bpm": round(bpm, 2), "phach_dau": round(dau, 3), "chac": bool(ro > .25),
            "muc": [[round(i * BUOC, 1), round(float(v), 1)] for i, v in enumerate(L)], "dang": cho_dang(L), "dinh": float(t[int(np.argmax(W))]),
            "lang": [[a, b] for a, b in khoang(L <= dinh - 8) if b - a >= 4], "ket_that": ket_em(x),
            "phang": bool(np.percentile(giua, 90) - np.percentile(giua, 10) < 4)}


def do(o):
    try: d = json.loads(Path(o.ra).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError): d = {}
    for f in o.file:
        p = Path(f); k = p.as_posix(); dau = [p.stat().st_size, p.stat().st_mtime_ns] if p.is_file() else loi(f"không thấy {f}")
        if d.get(k, {}).get("dau_file") != dau: d[k] = {**do_bai(p), "dau_file": dau}
        b = d[k]; doan = lambda L: ", ".join(f"{phut(a)}-{phut(c)}" for a, c in L) or "không có"
        print(f"{k}: dài {phut(b['dai'])}, {b['bpm']:.1f} BPM{'' if b['chac'] else ' (KHÔNG CHẮC)'}, phách đầu {b['phach_dau']:.2f}s | dâng {doan(b['dang'])} | đỉnh {phut(b['dinh'])} | lắng {doan(b['lang'])} | "
              f"{'có kết thật' if b['ket_that'] else 'KHÔNG có kết, bị cắt ngang'}{' | ĐỀU từ đầu tới cuối, khó đẩy cảm xúc' if b['phang'] else ''}")
    ghi(o.ra, d)


def duoi(o):  # đuôi vang của tiếng ngay trước chỗ dừng; không chép lại bài
    sr = 48000; tu = max(0, o.tai - 1.2); x = giai_ma(o.file, tu, o.tai - tu, sr, 2).reshape(-1, 2).astype(float); n, m = len(x), round(o.dai * sr)
    t = np.arange(m) / sr; N = 2 ** int(np.ceil(np.log2(n + m))); f = np.fft.rfftfreq(N, 1 / sr); loc = (f / 300) ** 2 / (1 + (f / 300) ** 2) / (1 + (f / 4000) ** 2)
    r = np.random.default_rng(7); y = np.zeros((m, 2)); k = sr // 5
    for c in (0, 1):
        w = np.fft.irfft(np.fft.rfft(x[:, c], N) * np.fft.rfft(r.standard_normal(m) * np.exp(-6.9 * t / (o.dai * .9)), N) * loc, N)[n:n + m]
        y[:, c] = w * .8 * np.sqrt((x[-k:, c] ** 2).mean()) / (np.sqrt((w[:k] ** 2).mean()) + 1e-9)
    y[-sr // 4:] *= np.linspace(1, 0, len(y[-sr // 4:]))[:, None]
    Path(o.ra).parent.mkdir(parents=True, exist_ok=True)
    sp.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", str(o.ra)], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True)
    print("OK", o.ra)


# --- Plan ---
def la_nhac(p):  # file nằm trong Sound/Music
    q = [x.lower() for x in Path(os.path.normpath(p)).parts[:-1]]
    return any(a == "sound" and b == "music" for a, b in zip(q, q[1:]))


def la_duoi(p): return Path(p).parent.name.lower() == "duoi"


def dong_plan(plan):
    with open(plan, encoding="utf-8-sig", newline="") as f: r = csv.DictReader(f); return list(r.fieldnames or []), [{k: v or "" for k, v in d.items() if k} for d in r]


def file_dong(plan, d): p = Path(d["file"].strip()); return p if p.is_absolute() else Path(plan).resolve().parent / p


def ghi_plan(p, cot, dong):
    with open(p, "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, cot, extrasaction="ignore", restval=""); w.writeheader(); w.writerows(dong)


def tron(clip, fps, dai):  # trộn riêng nhạc để đo, giống cách vedit trộn
    y = np.zeros(int(dai * SR) + SR)
    for c in clip:
        n = float(c["n"] / fps); x = giai_ma(c["p"], float(c["a"] / fps), n).astype(float); t = np.arange(len(x)) / SR; f = min(float(c["fade"] / fps) or .02, n / 2)
        x *= np.clip(t / f, 0, 1) * np.clip((n - t) / f, 0, 1) * 10 ** ((c["gain"] + (np.interp(t, *zip(*c["muc"])) if c["muc"] else 0)) / 20)
        i = int(float(c["at"] / fps) * SR); x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    return y[:int(dai * SR)]


def cac_doan(clip, fps):  # các dòng nối tiếp của cùng một bài là một đoạn
    ra = []
    for c in sorted((c for c in clip if not la_duoi(c["p"])), key=lambda c: c["at"]):
        at, n = float(c["at"] / fps), float(c["n"] / fps); ra_bai = float(c["a"] / fps) + n
        if ra and ra[-1]["p"] == c["p"] and at - ra[-1]["het"] <= IM: ra[-1].update(het=max(ra[-1]["het"], at + n), ra=ra_bai, lien=ra[-1]["lien"] and abs(at - ra[-1]["het"]) < .1 and abs(float(c["a"] / fps) - ra[-1]["ra"]) < .1)
        else: ra.append(dict(p=c["p"], tu=at, het=at + n, vao=float(c["a"] / fps), ra=ra_bai, lien=True))
    return ra


def nap_plan(plan, fps):
    tr = vedit.levels(vedit.load(plan, fps), fps); V = tr.get("V1") or loi("plan không có V1")
    return [c for n, L in tr.items() if n[0] == "A" for c in L if la_nhac(c["p"])], float((V[-1]["at"] + V[-1]["n"]) / fps)


def soi(o):
    fps = vedit.rate(o.fps); clip, dai = nap_plan(o.plan, fps); cx = doc("cam-xuc.json"); sai = []
    if not clip: print("DAT: plan không có nhạc"); return
    try: bai = json.loads((NHAC / "do.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError): bai = {}
    bai = {Path(k).resolve(): v for k, v in bai.items()}
    y = tron(clip, fps, dai); P = cong_suat(y); t, W = cua_so(P); W = db(W); to = float(W.max()); doan = cac_doan(clip, fps)
    lang = [(float(d["tu"]), float(d["den"])) for d in cx.get("doan", []) if d.get("lang")]; dinh = float(cx.get("dinh") or 0); trong_lang = lambda g: any(a <= g <= b for a, b in lang)
    def bao(ten, g=None, ly=""): sai.append(1) if g is not None else None; print(f"LOI {phut(g)} {ten}: {ly}" if g is not None else f"DAT {ten}")

    ho = khoang(db(cong_suat(y, .1)) < to - 40, .1); em = ket_em(y); dem = len(sai)
    for a, b in ho:
        con = [(a, b)]
        for u, v in lang: con = [(p, q) for a1, b1 in con for p, q in ((a1, min(b1, u - .3)), (max(a1, v + .3), b1)) if q > p]
        for p, q in con:
            if q - p > (DUOI_EM if em and q >= dai - .2 else IM): bao("nhạc tắt ngoài ý muốn", p, f"im {q - p:.1f} giây. Lấp bằng nhạc, hoặc ghi đoạn lặng kèm lý do vào cam-xuc.json")
    if len(sai) == dem: bao("không có chỗ nhạc tắt ngoài ý muốn")
    dem = len(sai)
    for i, d in enumerate(doan):
        if d["het"] - d["tu"] < VUN and dai >= NGAN and not (i == len(doan) - 1 and em): bao("đoạn vụn", d["tu"], f"{d['p'].name} chỉ có {d['het'] - d['tu']:.0f} giây")
    if len(sai) == dem: bao("không có đoạn vụn")
    dem = len(sai)
    for a, b in zip(doan, doan[1:]):
        if a["p"] == b["p"]: continue
        g, ly = b["tu"], []
        if abs(g - dinh) < QUANH_DINH: ly.append(f"cách đỉnh câu chuyện {abs(g - dinh):.0f} giây")
        if any(u < a["ra"] < v - .5 for u, v in bai.get(a["p"].resolve(), {}).get("dang", [])): ly.append("bài trước đang dâng")
        if not any(abs(g - float(c)) <= LECH_CHUONG for c in cx.get("chuong", [])): ly.append("không phải chỗ sang chương")
        if ly: bao("đổi bài sai chỗ", g, ", ".join(ly))
    if len(sai) == dem: bao("đổi bài đúng chỗ")
    n = len({d["p"] for d in doan}); bao("quá số bài", 0, f"{n} bài, phim {phut(dai)} nên dùng tối đa {so_bai_toi_da(dai)}") if n > so_bai_toi_da(dai) else bao(f"số bài: {n}")
    if trong_lang(dinh): bao("đỉnh là khoảng lặng có chủ ý")
    else:
        gan = lambda g, r: W[np.abs(t - np.clip(g, t[0], t[-1])) <= max(r, BUOC)].max(); vao = float(np.flatnonzero(P > 10 ** ((to - 40) / 10))[0]) * BUOC
        mo, o_dinh = gan(vao + 4, 0), gan(dinh, LECH_DINH); to_nhat = float(t[int(np.argmax(W))])
        if to - mo < CHENH: bao("nhạc phẳng", dinh, f"chỗ to nhất chỉ hơn đoạn mở {to - mo:.1f} dB, cần ít nhất {CHENH:.0f}")
        else:
            bao(f"nhạc lên {to - mo:.1f} dB so với đoạn mở")
            if to - o_dinh > 1: bao("đỉnh lệch", dinh, f"nhạc to nhất ở {phut(to_nhat)}, đỉnh câu chuyện ở {phut(dinh)}")
            else: bao("đỉnh nhạc trùng đỉnh câu chuyện")
    bao("kết êm") if em else bao("kết cụt", min(dai, max(d["het"] for d in doan)), "nhạc bị cắt ngang. Dùng đoạn kết thật của bài, hoặc đặt đuôi ngân bằng lệnh duoi")
    print("Đây là số đo, chưa ai nghe."); sys.exit(1 if sai else 0)


def tach(o):
    if Path(o.ra).resolve().parent != Path(o.plan).resolve().parent: loi("file ra phải nằm cùng folder với plan, vì đường dẫn trong plan tính từ đó")
    if Path(o.ra).resolve() == Path(o.plan).resolve(): loi("file ra phải khác tên plan")
    cot, dong = dong_plan(o.plan); con = [d for d in dong if not la_nhac(file_dong(o.plan, d))]
    ghi_plan(o.ra, cot, con); print(f"OK {o.ra}: bỏ {len(dong) - len(con)} dòng nhạc")


def moc(o):
    clip, _ = nap_plan(o.plan, vedit.rate(o.fps)); ds = cac_doan(clip, vedit.rate(o.fps))
    ra = ["Nhạc trong phim", ""] + [f"{d['p'].stem}\n  vào phim ở {phut(d['tu'])}, hết ở {phut(d['het'])}\n  lấy từ {phut(d['vao'])} của bài" for d in ds] + [""]
    ra += ["Khi đăng bản không nhạc: thêm bài này trong app đăng video, rồi kéo cho bài bắt đầu đúng giây ở trên."] if len(ds) == 1 and ds[0]["lien"] and ds[0]["tu"] < .1 else \
          ["Không gắn lại được bằng một âm thanh trên TikTok, vì phim dùng nhiều đoạn nhạc hoặc nhạc không vào từ đầu phim."] if ds else ["Phim không dùng nhạc."]
    Path(o.ra).write_text("\n".join(ra) + "\n", encoding="utf-8"); print("OK", o.ra)


# --- Nghe thử ---
def ghep(o):
    fps, goc = vedit.rate(o.fps), Path.cwd(); pa = doc("phuong-an.json").get("phuong_an") or loi("phuong-an.json chưa có phương án nào"); dai_bai, sai = {}, []
    for a in pa:
        if not re.fullmatch(r"[a-z0-9]{1,12}", str(a.get("id"))): loi(f"id phương án chỉ gồm chữ thường và số: {a.get('id')}")
        for d in a.get("dat") or loi(f"phương án {a['id']} chưa đặt bài nào"):
            p = goc / d["file"]
            if not p.is_file() or not la_nhac(p): sai.append(f"{a['id']}: không thấy {d['file']} trong Sound/Music"); continue
            if p not in dai_bai: dai_bai[p] = vedit.probe(p)["dur"]
            if not 0 <= float(d["vao"]) < float(d["ra"]) <= dai_bai[p] + .02: sai.append(f"{a['id']}: {p.name} chỉ dài {dai_bai[p]:.1f} giây, không lấy được {d['vao']}-{d['ra']}")
    if sai: loi("chưa ghép bản nào\n" + "\n".join(sai))
    ra = Path("Export/Preview/nhac"); ra.mkdir(parents=True, exist_ok=True); cot, dong = dong_plan(o.plan); kem = Path(o.plan).resolve().parent; duong = {}
    with tempfile.TemporaryDirectory(dir=ra) as t, tempfile.TemporaryDirectory(dir=kem) as tp:
        t, tp = Path(t), Path(tp); nen = t / "nen.mp4"; tam = lambda ten, ds: ghi_plan(tp / ten, list(dict.fromkeys([*cot, "start", "fade", "gain", "note", "muc"])), ds)
        tuyet = [{**d, "file": str(file_dong(o.plan, d).resolve()), **({"lut": str((kem / d["lut"]).resolve())} if d.get("lut") else {})} for d in dong]
        hinh = [d for d in tuyet if not la_nhac(d["file"])]; tam("nen.csv", hinh)
        vedit.preview(SimpleNamespace(plan=str(tp / "nen.csv"), out=str(nen), fps=o.fps, size=o.size, crf=26)); n = vedit.probe(nen); dai = n["dur"]
        for a in pa:
            tam("a.csv", [{"track": f"A{90 + i % 2}", "file": str((goc / d["file"]).resolve()), "in": d["vao"], "out": min(float(d["ra"]), dai_bai[goc / d["file"]]), "start": d["luc"], "fade": d.get("fade") or 0, "gain": d.get("gain", -18), "muc": d.get("muc") or ""}
                            for i, d in enumerate(sorted(a["dat"], key=lambda d: float(d["luc"])))])
            clip = [c for L in vedit.levels(vedit.load(tp / "a.csv", fps), fps).values() for c in L]; vao, fc = [], []
            for k, c in enumerate(clip, 1): vao += ["-ss", float(c["a"] / fps), "-t", float(c["n"] / fps), "-i", c["p"]]; fc.append(f"[{k}:a]{vedit.loc_tieng(c, fps)}[a{k}]")
            nhan = ("[0:a]" if n["a"] else "") + "".join(f"[a{k}]" for k in range(1, len(clip) + 1))
            fc.append(f"{nhan}amix={len(clip) + bool(n['a'])}:normalize=0,alimiter=limit=0.84:level=0,apad[a]")
            vedit.ff("-i", nen, *vao, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{dai:.3f}", "-movflags", "+faststart", t / f"{a['id']}.mp4")
            duong[a["id"]] = [round(float(v), 1) for v in db(muot(cong_suat(tron(clip, fps, dai)), 4))[::2]]
        for a in pa: os.replace(t / f"{a['id']}.mp4", ra / f"{a['id']}.mp4")
    ghi(NHAC / "duong.json", duong); print(f"OK {len(pa)} bản nghe thử trong {ra.as_posix()}, dài {phut(dai)}")


if __name__ == "__main__":
    for st in (sys.stdout, sys.stderr): st.reconfigure(encoding="utf-8")
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = A.add_subparsers(required=True)
    def cmd(f, *ds):
        p = s.add_parser(f.__name__); p.set_defaults(f=f)
        for n, kw in ds: p.add_argument(n, **kw)
    FPS = ("--fps", dict(default="30")); R = dict(required=True)
    cmd(do, ("file", dict(nargs="+")), ("--ra", dict(default=str(NHAC / "do.json"))))
    cmd(duoi, ("file", {}), ("--tai", dict(type=float, **R)), ("--dai", dict(type=float, default=2.0)), ("--ra", R))
    cmd(ghep, ("plan", {}), ("--size", dict(default="960x540")), FPS)
    cmd(soi, ("plan", {}), FPS)
    cmd(tach, ("plan", {}), ("ra", {}))
    cmd(moc, ("plan", {}), ("ra", {}), FPS)
    o = A.parse_args(); o.f(o)
