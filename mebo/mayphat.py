"""Máy chủ nhỏ chỉ nghe trên 127.0.0.1: trang giao diện, video có tua, và cổng gọi hàm."""
import hmac
import json
import re
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from . import kho

KIEU = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".svg": "image/svg+xml", ".mp4": "video/mp4", ".webm": "video/webm", ".m4a": "audio/mp4", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".flac": "audio/flac", ".ogg": "audio/ogg", ".jpg": "image/jpeg", ".png": "image/png", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".aac": "audio/aac", ".ttf": "font/ttf", ".otf": "font/otf"}
CUA_DU_AN = (".mp4", ".webm", ".m4a", ".wav", ".mp3", ".flac", ".ogg", ".jpg", ".png")
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; media-src 'self'; "
       "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
KHOI = 256 * 1024


def _khoang(h: str | None, n: int) -> tuple[int, int] | None:
    """(đầu, cuối) theo Range; None nếu trả cả file. ValueError nếu ngoài file."""
    m = re.fullmatch(r"bytes=(\d*)-(\d*)", h or "")
    if not m or not (m[1] or m[2]):
        return None
    a, b = (int(m[1]), min(int(m[2] or n), n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1)
    if a > b or a >= n:
        raise ValueError
    return a, b


def mo(api, ui: Path):
    ma, ui = secrets.token_urlsafe(24), Path(ui).resolve()

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _tra(self, ma_so: int, than: bytes = b"", kieu="text/plain; charset=utf-8", **h):
            self.send_response(ma_so)
            for k, v in {"Content-Type": kieu, "Content-Length": len(than), "Cache-Control": "no-store",
                         "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", **h}.items():
                self.send_header(k.replace("_", "-"), str(v))
            self.end_headers()
            self.wfile.write(than)

        def _duong(self) -> list[str] | None:
            p = [unquote(x) for x in urlsplit(self.path).path.split("/")[1:]]
            host = f"127.0.0.1:{self.server.server_address[1]}"
            if self.headers.get("Host") != host or not hmac.compare_digest(p[0].encode(), ma.encode()):
                return None
            return p[1:]

        def do_GET(self):
            p = self._duong()
            if not p or len(p) < 2:
                return self._tra(403)
            if p[0] == "ui":
                goc, duoi = ui, tuple(KIEU)
                f = (ui / "/".join(p[1:])).resolve()
            elif p[0] == "font" and (f := api.tep_font(p[1])):
                goc, duoi = f.parent, (".ttf", ".otf")
            elif p[0] == "kho" and (f := api.tep_kho_chung(p[1])):
                goc, duoi = f.parent, (*kho.AM, *kho.HINH)
            elif p[0] == "du-an" and (goc := api.folder(p[1], True)):
                duoi, f = CUA_DU_AN, (goc / "/".join(p[2:])).resolve()
            else:
                return self._tra(404)
            if not f.is_relative_to(goc.resolve()) or f.suffix.lower() not in duoi:
                return self._tra(403)
            if not f.is_file():
                return self._tra(404)
            self._gui(f)

        def _gui(self, f: Path):
            n = f.stat().st_size
            try:
                k = _khoang(self.headers.get("Range"), n)
            except ValueError:
                return self._tra(416, Content_Range=f"bytes */{n}")
            a, b = k or (0, n - 1)
            self.send_response(206 if k else 200)
            h = {"Content-Type": KIEU[f.suffix.lower()], "Content-Length": b - a + 1, "Accept-Ranges": "bytes",
                 "Cache-Control": "no-cache", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"}
            if k:
                h["Content-Range"] = f"bytes {a}-{b}/{n}"
            if f.suffix == ".html":
                h["Content-Security-Policy"] = CSP
            for x, y in h.items():
                self.send_header(x, str(y))
            self.end_headers()
            try:
                with open(f, "rb") as t:
                    t.seek(a)
                    con = b - a + 1
                    while con > 0 and (d := t.read(min(KHOI, con))):
                        self.wfile.write(d)
                        con -= len(d)
            except OSError:  # người xem tua đi chỗ khác thì trình phát ngắt kết nối cũ
                self.close_connection = True

        def do_POST(self):
            p = self._duong()
            n = int(self.headers.get("Content-Length") or 0)
            if not p or len(p) != 2 or p[0] != "api" or self.headers.get("X-Mebo") != "1" or n > 5_000_000:
                self.close_connection = True
                if 0 < n <= 65536:
                    self.rfile.read(n)  # bỏ dở phần gửi lên thì Windows cắt kết nối trước khi bên kia đọc được 403
                return self._tra(403)
            try:
                ts = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                return self._tra(400)
            than = json.dumps(api.goi(p[1], ts), ensure_ascii=False).encode("utf-8")
            try:
                self._tra(200, than, "application/json; charset=utf-8")
            except OSError:
                self.close_connection = True

    class S(ThreadingHTTPServer):
        daemon_threads = True

        def handle_error(self, request, client_address):
            pass  # trình phát ngắt kết nối là chuyện thường

    s = S(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()

    def dong():
        s.shutdown()
        s.server_close()
    return f"http://127.0.0.1:{s.server_address[1]}/{ma}/ui/index.html", dong
