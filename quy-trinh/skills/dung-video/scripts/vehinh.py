"""vehinh.py: ve clip co cot `hinh` (vi tri, co, xoay, mau, keyframe) bang dung cong thuc hinhve.js ma man xem cua Mebo dung.
Mo Microsoft Edge chay an, dua tung khung hinh vao, nhan khung da ve ra roi giao FFmpeg nen. Chi mo cong tren may nay, dung xong thi tat."""
import json, os, queue, secrets, shutil, subprocess as sp, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AN = getattr(sp, "CREATE_NO_WINDOW", 0)
TRANG = """<!doctype html><meta charset=utf-8><script src="hinhve.js"></script><script>
(async () => { try {
  const cv = document.createElement("canvas"), g = cv.getContext("webgl2", { antialias: false, depth: false }), V = g && hvGl(g); if (!V) throw "May khong ve duoc WebGL2";
  g.pixelStorei(g.UNPACK_ALIGNMENT, 1); g.pixelStorei(g.PACK_ALIGNMENT, 1); const F = g.createFramebuffer(), dich = g.createTexture(), t = g.createTexture(); for (const x of [dich, t]) { g.bindTexture(g.TEXTURE_2D, x); V.kieu(g.TEXTURE_2D); }
  for (;;) {
    const r = await fetch("viec"); if (r.status !== 200) return; const v = await r.json(), { w, h, w0, h0, W, H, n, fps, t0, trong } = v, o = hvDoc(v.hinh), lay = async () => { const b = await (await fetch("khung/" + v.id)).arrayBuffer(); return b.byteLength ? new Uint8Array(b) : null; };
    g.bindTexture(g.TEXTURE_2D, dich); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, W, H, 0, g.RGBA, g.UNSIGNED_BYTE, null); g.bindFramebuffer(g.FRAMEBUFFER, F); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, dich, 0); g.viewport(0, 0, W, H);
    let sau = lay(), gui = Promise.resolve();
    for (let i = 0; i < n; i++) { const b = await sau; sau = i + 1 < n ? lay() : null; g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); if (b) g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, w, h, 0, g.RGBA, g.UNSIGNED_BYTE, b);
      const s = hvTai(o, t0 + i / fps); g.clearColor(0, 0, 0, trong ? 0 : 1); g.clear(g.COLOR_BUFFER_BIT); if (trong && s.nen !== "mo") g.disable(g.BLEND); else { g.enable(g.BLEND); g.blendFuncSeparate(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA, g.ONE, g.ONE_MINUS_SRC_ALPHA); }
      V.ve(t, w0, h0, W, H, { s, dao: true, net: Math.min(w, h) }); const ra = new Uint8Array(W * H * 4); g.readPixels(0, 0, W, H, g.RGBA, g.UNSIGNED_BYTE, ra); await gui; gui = fetch("ra/" + v.id, { method: "POST", body: ra }); }
    await gui; const e = g.getError(); await fetch("het/" + v.id, { method: "POST", body: e ? "WebGL " + e : "" });
  }
} catch (e) { fetch("hong", { method: "POST", body: String(e && e.message || e) }); } })();
</script>"""


class May:
    def __init__(self):
        self.viec, self.dang, self.loi, self.ma = queue.Queue(), {}, "", secrets.token_urlsafe(18)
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
                elif p == ["hinhve.js"]: self.tra((Path(__file__).parent / "hinhve.js").read_bytes(), kieu="text/javascript; charset=utf-8")
                elif p == ["viec"]:
                    v = may.viec.get()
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
        self.sv = ThreadingHTTPServer(("127.0.0.1", 0), H); self.sv.daemon_threads = True; threading.Thread(target=self.sv.serve_forever, daemon=True).start()
        self.hs = tempfile.mkdtemp(prefix="mebo-ve-")
        edge = next((p for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := Path(os.environ.get(k) or "?") / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
        if not edge: self.dong(); sys.exit("LOI: khong thay Microsoft Edge tren may nay. Mebo can Edge de ve cac clip da chinh hinh")
        self.p = sp.Popen([str(edge), "--headless=new", "--no-first-run", "--disable-extensions", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--enable-unsafe-swiftshader", f"--user-data-dir={self.hs}",
                           f"http://127.0.0.1:{self.sv.server_port}/{self.ma}/trang.html"], stdout=sp.DEVNULL, stderr=sp.DEVNULL, creationflags=AN)

    def hong(self, chu):
        self.loi = chu or "khong ro"
        for d in list(self.dang.values()): d["loi"] = self.loi; d["xong"].set()

    def ve(self, doc, w, h, w0, h0, W, H, n, fps, hinh, t0, trong, ghi, cwd=None):
        """doc: lenh FFmpeg cho ra rawvideo rgba w x h (da thu nho tu w0 x h0, xep hinh theo ti le goc); ghi: lenh FFmpeg nhan rawvideo rgba W x H."""
        a = sp.Popen(doc, stdout=sp.PIPE, stderr=sp.PIPE, stdin=sp.DEVNULL, creationflags=AN, cwd=cwd); b = sp.Popen(ghi, stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=sp.PIPE, creationflags=AN)
        noi = {0: b"", 1: b""}; doc_loi = [threading.Thread(target=lambda i, f: noi.__setitem__(i, f.read()[-1500:]), args=x, daemon=True) for x in ((0, a.stderr), (1, b.stderr))]
        for x in doc_loi: x.start()
        dem = [0, 0]
        def lay():
            k = a.stdout.read(w * h * 4); dem[0] += len(k) == w * h * 4
            return k if len(k) == w * h * 4 else b""  # het hinh thi giu khung cuoi
        def ra(k):
            dem[1] += 1
            try: b.stdin.write(k)
            except OSError: pass
        d = {"doc": lay, "ghi": ra, "xong": threading.Event(), "loi": ""}; ma = secrets.token_hex(6); self.dang[ma] = d
        if self.loi: d["loi"] = self.loi; d["xong"].set()
        self.viec.put(dict(id=ma, w=w, h=h, w0=w0, h0=h0, W=W, H=H, n=n, fps=float(fps), t0=t0, hinh=hinh, trong=trong)); cu, im = -1, 0
        while not d["xong"].wait(1):
            im = 0 if dem[1] != cu else im + 1; cu = dem[1]
            if self.p.poll() is not None or im > 60: d["loi"] = d["loi"] or "Edge dung giua chung"; break
        del self.dang[ma]
        try: b.stdin.close()
        except OSError: pass
        a.kill(); a.wait(); b.wait()
        for x in doc_loi: x.join(2)
        if d["loi"] or b.returncode or not dem[0] or dem[1] != n: sys.exit(f"LOI: khong ve duoc clip da chinh hinh ({d['loi'] or (noi[1] if b.returncode else noi[0]).decode('utf-8', 'replace').strip()[-400:] or f'{dem[1]}/{n} khung'})")

    def dong(self):
        self.viec.put(None)
        if p := getattr(self, "p", None):
            sp.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=AN)
            try: p.wait(5)
            except sp.TimeoutExpired: pass
        self.sv.shutdown(); self.sv.server_close(); shutil.rmtree(self.hs, ignore_errors=True)
