"""vehinh.py: ve clip co cot `hinh`, hieu ung, chuyen canh va chu bang dung cong thuc (hinhve.js, hieuung.js, chuve.js) ma man xem cua Mebo dung.
Mo Microsoft Edge chay an, dua tung khung hinh vao, nhan khung da ve ra roi giao FFmpeg nen. Chi mo cong tren may nay, dung xong thi tat."""
import hashlib, json, os, queue, secrets, shutil, subprocess as sp, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

AN = getattr(sp, "CREATE_NO_WINDOW", 0)
TEP = ("hinhve.js", "hieuung.js", "chuve.js", "dohoa.js", "dohoarieng.js")
TRANG = """<!doctype html><meta charset=utf-8>""" + "".join(f'<script src="{t}"></script>' for t in (*TEP, "rieng.js")) + """<script>
(async () => { try {
  const cv = document.createElement("canvas"), g = cv.getContext("webgl2", { antialias: false, depth: false }), V = g && hvGl(g), con = () => { if (g.isContextLost()) throw "MAT MAY VE: card hinh ngat giua chung"; }; if (g) con(); if (!V) throw "May khong ve duoc WebGL2";
  g.pixelStorei(g.UNPACK_ALIGNMENT, 1); g.pixelStorei(g.PACK_ALIGNMENT, 1); const F = g.createFramebuffer(), dich = g.createTexture(), t = g.createTexture(), t2 = g.createTexture(), M = huGl(g, V); for (const x of [dich, t, t2]) { g.bindTexture(g.TEXTURE_2D, x); V.kieu(g.TEXTURE_2D); }
  const giay = new OffscreenCanvas(2, 2), G = giay.getContext("2d", { willReadFrequently: true }), coPhong = new Map(), coAnh = new Map();
  const phong = ten => { if (!coPhong.has(ten)) coPhong.set(ten, Promise.all([[0, "400"], [1, "700"]].map(async ([i, weight]) => { const r = await fetch("phong/" + encodeURIComponent(ten) + "/" + i); if (r.status !== 200) return; const f = new FontFace(ten, await r.arrayBuffer(), { weight }); await f.load(); document.fonts.add(f); }))); return coPhong.get(ten); };
  for (;;) {
    const r = await fetch("viec"); if (r.status !== 200) return; const v = await r.json(), { loai, w, h, w0, h0, W, H, n, fps, t0 = 0, trong } = v, o = hvDoc(v.hinh || ""), fx = huDoc(v.fx || "");
    const la = [...(v.fx || "").split(/\\s+/).filter(x => x && !huTen(x.split(/[/:]/)[0])), ...(v.chuyen && !HU_CHUYEN[huChDiem(v.chuyen)[0]] ? [v.chuyen] : []), ...(v.cau || []).map(c => (c.kieu || "").match(/(?:^| )k:(\\S*)/)?.[1]).filter(k => k && !CV_MAU[k]), ...(v.cau || []).map(c => (c.kieu || "").match(/(?:^| )dh:(\\S*)/)?.[1]).filter(k => k && !dhCo({ dh: k }))]; if (la.length) throw "khong co ten nay trong 3b-hieu-ung-va-chu.md: " + la.join(", ");
    const lay = async () => { const b = await (await fetch("khung/" + v.id)).arrayBuffer(); return b.byteLength ? new Uint8Array(b) : null; }, nap = (x, w, h, b) => { g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, x); if (b) g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, w, h, 0, g.RGBA, g.UNSIGNED_BYTE, b); };
    M.co(W, H, v.phim || [W, H]); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, dich); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, W, H, 0, g.RGBA, g.UNSIGNED_BYTE, null); const D = { t: dich };
    const cau = (v.cau || []).map(c => ({ ...c, chu: c.chu.replaceAll("\\\\n", "\\n"), o: cvDoc(c.kieu), h: hvDoc(c.hinh) })); for (const c of cau) { for (const p of cvCacPhong(c.o)) await phong(p); for (const [ten, ma] of Object.entries(c.anh || {})) if (coAnh.get(ten) !== ma) { const i = await createImageBitmap(await (await fetch("anh/" + ma)).blob()); dhNap(ten, i, i.width, i.height); coAnh.set(ten, ma); } } if (cau.length) { giay.width = W; giay.height = H; }
    let gui = Promise.resolve(), cu = null, sau = loai !== "chu" ? lay() : null; const day = (b, ma) => { gui = fetch("ra/" + v.id, { method: "POST", body: b }); };
    const veChu = i => { const c = cau.find(c => i >= c.dau && i < c.dau + c.n), T = c && (i - c.dau) / fps, dai = c && c.n / fps, s = c?.hinh ? hvTai(c.h, T) : null, k = c ? [cau.indexOf(c), s && [s.x, s.y, s.co, s.xoay, s.mo], cvMoc(W, H, c.chu, c.o, T, dai, i)].join("|") : "";
      if (k === cu) return false; cu = k; G.setTransform(1, 0, 0, 1, 0, 0); G.clearRect(0, 0, W, H); if (c) cvVe(G, W, H, c.chu, c.o, T, dai, s); return true; };
    const doc = () => { M.vao(D); const ra = new Uint8Array(W * H * 4); g.readPixels(0, 0, W, H, g.RGBA, g.UNSIGNED_BYTE, ra); return ra; };
    for (let i = 0; i < n; i++) {
      let ra; const T = t0 + i / fps;
      if (loai === "chu") {
        const doi = veChu(i); if (!fx.length) ra = doi ? G.getImageData(0, 0, W, H).data : new Uint8Array(0);
        else { if (doi) { g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, giay); } const x = M.fx(M.ve(() => V.ve(t, W, H, W, H), true), fx, T); M.ra(x, D); M.tra(x); ra = doc(); }
      } else {
        const b = await sau; sau = i + 1 < n ? lay() : null;
        if (loai === "clip") { nap(t, w, h, b); const s = hvTai(o, T);
          if (fx.length) { const x = M.fx(M.ve(() => V.ve(t, w0, h0, W, H, { s, net: Math.min(w, h) }), trong), fx, T); M.ra(x, D, !trong); M.tra(x); }
          else { M.vao(D); M.sach(trong); if (trong && s.nen !== "mo") g.disable(g.BLEND); else { g.enable(g.BLEND); M.thuong(); } V.ve(t, w0, h0, W, H, { s, dao: true, net: Math.min(w, h) }); g.enable(g.BLEND); }
        } else { const nua = W * H * 4; nap(t, W, H, b && b.subarray(0, nua)); let x = M.ve(() => V.ve(t, W, H, W, H), false);
          if (loai === "lop") x = M.fx(x, fx, T); else { nap(t2, W, H, b && b.subarray(nua)); const y = M.ve(() => V.ve(t2, W, H, W, H), loai === "hoa"), z = loai === "hoa" ? M.hoa(v.hoa, x, y) : M.chuyen(v.chuyen, x, y, i / n); M.tra(x); M.tra(y); x = z; }
          M.ra(x, D, true); M.tra(x); }
        ra = doc();
      }
      if (loai !== "chu" || fx.length) con(); await gui; day(ra);
    }
    await gui; con(); const e = g.getError(); await fetch("het/" + v.id, { method: "POST", body: e ? "WebGL " + e : "" });
  }
} catch (e) { fetch("hong", { method: "POST", body: String(e && e.stack || e) }); } })();
</script>"""
DAU_JS = hashlib.md5(b"".join((Path(__file__).parent / t).read_bytes() for t in TEP if (Path(__file__).parent / t).is_file())).hexdigest()  # cong thuc doi thi doan da ve khong dung lai


LAI, SO_LAN = ("MAT MAY VE", "Edge dung giua chung"), 3  # loi mo lai Edge thi ve tiep duoc; lan cuoi ve bang CPU


class May:
    def __init__(self, phong=None, rieng=None):  # phong: {ten: [file thuong, file dam]}; rieng: hieu ung nguoi dung hoc tu link [{ma, loai, ten, ct}]
        self.phong, self.rieng = phong or {}, rieng or []
        self.anh = {}  # {ma: file anh cua motion graphic}
        self.dang, self.khoa, self.lan, self.nhip, self.p, self.hs = {}, threading.Lock(), 0, 0, None, []
        may = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *a): pass
            def tra(self, b=b"", ma=200, kieu="application/octet-stream"):
                self.send_response(ma); self.send_header("Content-Type", kieu); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def tach(self):
                p = self.path.strip("/").split("/")
                return p[1:] if p and secrets.compare_digest(p[0], may.ma) else None
            def do_GET(self):
                p = self.tach()
                if p == ["trang.html"]: self.tra(TRANG.encode(), kieu="text/html; charset=utf-8")
                elif p and len(p) == 1 and p[0] in TEP: self.tra((Path(__file__).parent / p[0]).read_bytes(), kieu="text/javascript; charset=utf-8")
                elif p == ["rieng.js"]: self.tra(f"huThem({json.dumps(may.rieng)});".encode(), kieu="text/javascript; charset=utf-8")
                elif p and p[0] == "phong" and len(p) == 3 and (f := may.phong.get(unquote(p[1]))) and p[2] in "01" and Path(f[int(p[2])]).is_file(): self.tra(Path(f[int(p[2])]).read_bytes())
                elif p and p[0] == "anh" and len(p) == 2 and p[1] in may.anh: self.tra(may.anh[p[1]].read_bytes())
                elif p == ["viec"]:
                    v = may.viec.get()  # hang cua lan mo nay; mo lai thi hang cu nhan None
                    self.tra(json.dumps(v).encode()) if v else self.tra(ma=204)
                elif p and p[0] == "khung" and p[1] in may.dang: self.tra(may.dang[p[1]]["doc"]())
                else: self.tra(ma=404)
            def do_POST(self):
                p, b = self.tach(), self.rfile.read(int(self.headers.get("Content-Length") or 0))
                if not p: return self.tra(ma=404)
                if p[0] == "hong": may.hong(b.decode("utf-8", "replace"))
                elif p[1] in may.dang:
                    d = may.dang[p[1]]
                    if p[0] == "ra": d["ghi"](b)
                    else: d["loi"] = b.decode("utf-8", "replace"); d["xong"].set()
                self.tra()
        self.sv = ThreadingHTTPServer(("127.0.0.1", 0), H); self.sv.handle_error = lambda *a: None; self.sv.daemon_threads = True; threading.Thread(target=self.sv.serve_forever, daemon=True).start()
        self.edge = next((p for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := Path(os.environ.get(k) or "?") / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
        self.viec = queue.Queue()
        if not self.edge: self.dong(); sys.exit("LOI: khong thay Microsoft Edge tren may nay. Mebo can Edge de ve cac clip da chinh hinh")
        self.mo()

    def mo(self):
        """Mot lan mo Edge: hang viec, ma va ho so deu moi, nen trang cu con sot khong chen vao duoc."""
        self.viec, self.loi, self.ma = queue.Queue(), "", secrets.token_urlsafe(18)
        self.hs.append(tempfile.mkdtemp(prefix="mebo-ve-")); self.lan += 1
        self.p = sp.Popen([str(self.edge), *(["--use-angle=swiftshader"] if self.lan >= SO_LAN else []), "--headless=new", "--no-first-run", "--disable-extensions", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--enable-unsafe-swiftshader", f"--user-data-dir={self.hs[-1]}",
                           f"http://127.0.0.1:{self.sv.server_port}/{self.ma}/trang.html"], stdout=sp.DEVNULL, stderr=sp.DEVNULL, creationflags=AN)

    def tat(self):
        self.viec.put(None)
        if self.p:
            sp.run(["taskkill", "/T", "/F", "/PID", str(self.p.pid)], capture_output=True, creationflags=AN)
            try: self.p.wait(5)
            except sp.TimeoutExpired: pass

    def lai(self, lan):
        """Mo lai Edge sau loi cua lan mo thu `lan`. False: het luot. Nhieu doan cung hong thi chi mo mot lan."""
        with self.khoa:
            if lan == self.lan:
                if lan >= SO_LAN: return False
                self.hong(self.loi or LAI[0]); self.tat(); self.mo()
            return True

    def hong(self, chu):
        self.loi = chu or "khong ro"
        for d in list(self.dang.values()): d["loi"] = self.loi; d["xong"].set()

    def ve(self, *a, **k):
        while (kq := self._ve(*a, **k)) and any(x in kq[0] for x in LAI) and self.lai(kq[1]): pass
        if kq: sys.exit(f"LOI: khong ve duoc hinh ({kq[0]})")

    def _ve(self, doc, co, ghi, n, fps, cwd=None, **viec):
        """doc: lenh FFmpeg cho ra rawvideo rgba, moi khung co byte (None neu khong can hinh vao); ghi: lenh FFmpeg nhan rawvideo rgba W x H; viec: loai, W, H... cho trang ve."""
        a = sp.Popen(doc, stdout=sp.PIPE, stderr=sp.PIPE, stdin=sp.DEVNULL, creationflags=AN, cwd=cwd) if doc else None; b = sp.Popen(ghi, stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=sp.PIPE, creationflags=AN, cwd=cwd)
        noi = {0: b"", 1: b""}; doc_loi = [threading.Thread(target=lambda i, f: noi.__setitem__(i, f.read()[-1500:]), args=x, daemon=True) for x in (*([(0, a.stderr)] if a else []), (1, b.stderr))]
        for x in doc_loi: x.start()
        dem, truoc = [0 if a else 1, 0], [b""]
        def lay():
            k = a.stdout.read(co); dem[0] += len(k) == co
            return k if len(k) == co else b""  # het hinh thi giu khung cuoi
        def ra(k):
            dem[1] += 1; self.nhip += 1; k = truoc[0] = k or truoc[0]  # goi rong: giong khung truoc
            try: b.stdin.write(k)
            except OSError: pass
        d = {"doc": lay, "ghi": ra, "xong": threading.Event(), "loi": ""}; ma = secrets.token_hex(6)
        with self.khoa:
            lan, p = self.lan, self.p; self.dang[ma] = d
            if self.loi: d["loi"] = self.loi; d["xong"].set()
            self.viec.put(dict(id=ma, n=n, fps=float(fps), **viec))
        cu, im = -1, 0
        while not d["xong"].wait(1):
            im = 0 if self.nhip != cu else im + 1; cu = self.nhip  # doan khac dang ve thi doan nay chi dang cho toi luot
            if p.poll() is not None or im > 60: d["loi"] = d["loi"] or LAI[1]; break
        del self.dang[ma]
        try: b.stdin.close()
        except OSError: pass
        if a: a.kill(); a.wait()
        b.wait()
        for x in doc_loi: x.join(2)
        for f in ([a.stdout, a.stderr] if a else []) + [b.stderr]: f.close()
        if d["loi"] or b.returncode or not dem[0] or dem[1] != n: return d["loi"] or (noi[1] if b.returncode else noi[0]).decode("utf-8", "replace").strip()[-400:] or f"{dem[1]}/{n} khung", lan

    def dong(self):
        self.tat(); self.sv.shutdown(); self.sv.server_close()
        for h in self.hs: shutil.rmtree(h, ignore_errors=True)
