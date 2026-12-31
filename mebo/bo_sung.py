"""Auto Editor và faster-whisper: chỉ tải khi người dùng bấm, đúng địa chỉ và SHA-256 ghi trong bo-sung.json, đặt trong folder riêng của Mebo.
Trình cài đặt gọi: python -m mebo.bo_sung auto_editor"""
import hashlib
import http.client
import os
import shutil
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from . import may
from .tep import doc_json, ghi_json

GOC = Path(__file__).resolve().parent.parent
DANH_MUC = Path(__file__).with_name("bo-sung.json")
KIEU = {"auto_editor": ("chuan",), "whisper": ("nvidia", "cpu", "nhe")}
_PHAN = {"nvidia": ("lib", "cuda", "turbo"), "cpu": ("lib", "turbo"), "nhe": ("lib", "small")}
_AN = subprocess.CREATE_NO_WINDOW


class LoiBoSung(Exception):
    pass


class _ChiHttps(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise LoiBoSung("Trang tải chuyển sang địa chỉ không an toàn nên Mebo đã dừng")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _mo(url: str, tu: int):
    q = urllib.request.Request(url, headers={"User-Agent": "Mebo", **({"Range": f"bytes={tu}-"} if tu else {})})
    return urllib.request.build_opener(_ChiHttps).open(q, timeout=30)


def co_nvidia() -> bool:
    return (Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32/nvcuda.dll").is_file()


class BoSung:
    def __init__(self, goc: Path = GOC, khi_doi=lambda: None, danh_muc: Path = DANH_MUC, mo=_mo, nha: Path | None = None, nghi: float = 2):
        self.goc, self._khi_doi, self._mo, self._nghi = Path(goc) / "bo-sung", khi_doi, mo, nghi
        self.dm, self._nha = doc_json(danh_muc, {}), Path(nha or Path.home())
        self._huy, self._khoa, self._luong = threading.Event(), threading.Lock(), None
        self.dang, self.loi, self._luc = None, {}, 0.0

    # --- Đang có gì ---
    def _cua_mebo(self, ten: str) -> dict | None:
        try:
            d = doc_json(self.goc / ten / "xong.json", None)
        except ValueError:
            return None
        return d if isinstance(d, dict) else None

    def auto_editor(self) -> str | None:
        f = self.goc / "auto_editor/auto-editor.exe"
        return str(f) if self._cua_mebo("auto_editor") and f.is_file() else shutil.which("auto-editor")

    def _san_whisper(self) -> dict | None:
        """Bản faster-whisper người dùng đã tự cài từ trước, cùng model đã tải."""
        v = self._nha / ".venvs/faster-whisper"
        lib = v / "Lib/site-packages"
        if not (v / "Scripts/python.exe").is_file() or not (lib / "faster_whisper").is_dir():
            return None
        hub = Path(os.environ.get("HF_HOME") or self._nha / ".cache/huggingface") / "hub"
        for ten in ("large-v3", "large-v3-turbo", "medium", "small"):
            for f in sorted(hub.glob(f"models--*--faster-whisper-{ten}/snapshots/*/model.bin")):
                dll = [str(p) for p in sorted(lib.glob("nvidia/*/bin"))]
                return {"python": str(v / "Scripts/python.exe"), "lib": None, "model": str(f.parent), "ten": ten, "dll": dll, "thiet_bi": "cuda" if dll and co_nvidia() else "cpu", "nguon": "may"}
        return None

    def whisper(self) -> dict | None:
        d, w = self._cua_mebo("whisper"), self.goc / "whisper"
        if d and (w / "model/model.bin").is_file():
            dll = [str(p) for p in sorted((w / "lib").glob("nvidia/*/bin"))]
            return {"python": self._python(), "lib": str(w / "lib"), "model": str(w / "model"), "ten": "small" if d.get("kieu") == "nhe" else "turbo", "dll": dll,
                    "thiet_bi": "cuda" if dll and co_nvidia() else "cpu", "nguon": "mebo"}
        return self._san_whisper()

    def cong_cu(self, b: dict | None = None) -> dict:
        return {"auto_editor": self.auto_editor(), "whisper": self.whisper()}

    def _python(self) -> str:
        """Gói tải về dành cho Python 3.13, bản đi kèm bộ cài. Chạy thẳng từ mã nguồn thì dùng Python đang chạy app."""
        kem = GOC / "python/python.exe"
        return str(kem if kem.is_file() else Path(sys.executable).with_name("python.exe"))

    def _ds(self, ten: str, kieu: str) -> list[dict]:
        d = self.dm.get(ten) or {}
        return list(d.get("file") or []) if ten == "auto_editor" else [f for p in _PHAN[kieu] for f in d.get(p) or []]

    def trang_thai(self) -> dict:
        w, ae = self.whisper(), self.auto_editor()

        def mb(ten, kieu):
            return round(sum(f["co"] for f in self._ds(ten, kieu)) / 1e6)
        return {"nvidia": co_nvidia(), "yeu": may.la_yeu(), "dang": self.dang,
                "auto_editor": {"co": bool(ae), "go_duoc": bool(self._cua_mebo("auto_editor")), "mb": {"chuan": mb("auto_editor", "chuan")}, "loi": self.loi.get("auto_editor", "")},
                "whisper": {"co": bool(w), "ten": w and w["ten"], "card": bool(w) and w["thiet_bi"] == "cuda", "go_duoc": bool(self._cua_mebo("whisper")),
                            "mb": {k: mb("whisper", k) for k in KIEU["whisper"]}, "loi": self.loi.get("whisper", "")}}

    # --- Tải ---
    def tai(self, ten: str, kieu: str) -> None:
        if kieu not in KIEU.get(ten, ()):
            raise LoiBoSung("Không có phần bổ sung này")
        if not self._khoa.acquire(blocking=False):
            raise LoiBoSung("Đang tải một phần khác. Chờ xong đã")
        self._huy.clear()
        self.loi.pop(ten, None)
        tong = sum(f["co"] for f in self._ds(ten, kieu))
        self.dang = {"ten": ten, "phan": 0.0, "viec": "tai", "mb": round(tong / 1e6)}
        self._khi_doi()
        self._luong = threading.Thread(target=self._chay, args=(ten, kieu, tong), daemon=True)
        self._luong.start()

    def huy(self) -> None:
        self._huy.set()

    def cho(self) -> None:
        if self._luong:
            self._luong.join()

    def _chay(self, ten, kieu, tong) -> None:
        try:
            self._lam(ten, kieu, tong)
        except LoiBoSung as e:
            self.loi[ten] = str(e)
        except OSError as e:
            self.loi[ten] = "Ổ đĩa hết chỗ. Dọn bớt rồi bấm tải lại" if getattr(e, "errno", 0) == 28 or getattr(e, "winerror", 0) == 112 else f"Không ghi được vào folder của Mebo: {e.strerror or e}"
        except Exception as e:
            traceback.print_exc()
            self.loi[ten] = f"Không cài được: {e}"
        finally:
            self.dang = None
            self._khoa.release()
            self._khi_doi()

    def _bao(self, phan: float, viec: str) -> None:
        d = self.dang
        if d and (viec != d["viec"] or time.monotonic() - self._luc > .5):
            self._luc = time.monotonic()
            self.dang = {**d, "phan": round(phan, 3), "viec": viec}
            self._khi_doi()

    def _con(self) -> None:
        if self._huy.is_set():
            raise LoiBoSung("Đã dừng. Phần đã tải vẫn còn, bấm lại là tải tiếp")

    def _lam(self, ten: str, kieu: str, tong: int) -> None:
        ds, tam = self._ds(ten, kieu), self.goc / "dang-tai"
        tam.mkdir(parents=True, exist_ok=True)
        co = sum(p.stat().st_size for p in tam.iterdir() if p.is_file())
        can = sum(f["co"] * (3.5 if f["ten"].endswith(".whl") else 1) for f in ds) + 200e6 - co  # gói nén nở ra khoảng hai lần rưỡi
        if shutil.disk_usage(self.goc).free < can:
            raise LoiBoSung(f"Cần khoảng {can / 1e9:.1f} GB trống ở ổ {self.goc.drive or self.goc}. Dọn bớt rồi bấm lại")
        if ten == "whisper":
            self._kiem_python()
        xong = 0
        for f in ds:
            self._mot(f, tam / f["sha256"], lambda n, x=xong: self._bao((x + n) / tong, "tai"))
            xong += f["co"]
        self._bao(1, "cai")
        moi, dich = self.goc / f"{ten}.moi", self.goc / ten
        shutil.rmtree(moi, ignore_errors=True)
        moi.mkdir()
        for f in ds:
            self._con()
            p = tam / f["sha256"]
            if f["ten"].endswith(".whl"):
                with zipfile.ZipFile(p) as z:
                    z.extractall(moi / "lib")
            else:
                q = moi / ("model" if ten == "whisper" else "") / f["ten"]
                q.parent.mkdir(exist_ok=True)
                shutil.copyfile(p, q) if f["co"] < 1e6 else os.replace(p, q)
        if ten == "whisper":
            self._thu(moi)
        ghi_json(moi / "xong.json", {"ban": self.dm[ten]["ban"], "kieu": kieu})
        shutil.rmtree(dich, ignore_errors=True)
        for lan in range(20):  # trình diệt virus có thể đang giữ file vừa giải nén
            try:
                os.replace(moi, dich)
                break
            except PermissionError:
                if lan == 19:
                    raise
                time.sleep(.5)
        shutil.rmtree(tam, ignore_errors=True)

    def _kiem_python(self) -> None:
        try:
            r = subprocess.run([self._python(), "-c", "import sys; print(*sys.version_info[:2])"], capture_output=True, text=True, timeout=30, creationflags=_AN)
        except (OSError, subprocess.TimeoutExpired):
            r = None
        if not r or r.stdout.split() != ["3", "13"]:
            raise LoiBoSung("Phần này cần Python 3.13. Cài Mebo bằng bộ cài trên GitHub là có sẵn")

    def _thu(self, moi: Path) -> None:
        r = subprocess.run([self._python(), "-c", "import faster_whisper"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, creationflags=_AN,
                           env={**os.environ, "PYTHONPATH": str(moi / "lib"), "PYTHONDONTWRITEBYTECODE": "1"})
        if r.returncode:
            raise LoiBoSung("Đã tải xong nhưng faster-whisper không chạy được trên máy này: " + (r.stderr.strip().splitlines() or ["không rõ"])[-1][:200])

    def _mot(self, f: dict, dich: Path, bao) -> None:
        """Tải một file, nối tiếp phần đã có. Sai mã thì xóa ngay."""
        hong = 0
        while True:
            self._con()
            co = dich.stat().st_size if dich.exists() else 0
            if co > f["co"]:
                dich.unlink()
                continue
            if co == f["co"]:
                break
            try:
                with self._mo(f["url"], co) as r, open(dich, "ab" if co and r.status == 206 else "wb") as o:
                    n = o.tell()
                    while d := r.read(1 << 18):
                        self._con()
                        n += len(d)
                        if n > f["co"]:
                            raise LoiBoSung(f"{f['ten']} lớn hơn bản đã kiểm nên Mebo không cài")
                        o.write(d)
                        bao(n)
                        hong = 0
                if n < f["co"]:
                    raise ConnectionError
            except LoiBoSung as e:
                if "lớn hơn" in str(e):
                    dich.unlink(missing_ok=True)
                raise
            except urllib.error.HTTPError as e:
                e.close()
                if e.code == 416:
                    dich.unlink(missing_ok=True)
                elif e.code < 500 and e.code != 429:
                    raise LoiBoSung(f"Trang tải không còn {f['ten']} (mã {e.code}). Cập nhật Mebo rồi thử lại") from None
                hong += 1
            except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError):
                hong += 1
            if hong > 4:
                raise LoiBoSung("Mất mạng giữa chừng. Phần đã tải vẫn còn, bấm lại là tải tiếp")
            if hong:
                self._huy.wait(self._nghi * hong)
        h = hashlib.sha256()
        with open(dich, "rb") as x:
            while d := x.read(1 << 20):
                self._con()
                h.update(d)
        if h.hexdigest() != f["sha256"]:
            dich.unlink()
            raise LoiBoSung(f"{f['ten']} tải về không khớp mã kiểm tra nên đã xóa. Bấm lại để tải lại")
        bao(f["co"])

    def go(self, ten: str) -> None:
        if ten not in KIEU or not self._cua_mebo(ten):
            raise LoiBoSung("Chỉ gỡ được phần do Mebo tải")
        if not self._khoa.acquire(blocking=False):
            raise LoiBoSung("Đang tải một phần khác. Chờ xong đã")
        try:
            bo = self.goc / f"{ten}.bo"
            shutil.rmtree(bo, ignore_errors=True)
            try:
                os.replace(self.goc / ten, bo)  # đổi tên trước: đang dùng dở thì không gỡ nửa chừng
            except OSError:
                raise LoiBoSung("Phần này đang được dùng. Chờ xong rồi gỡ") from None
            shutil.rmtree(bo, ignore_errors=True)
        finally:
            self._khoa.release()
        self._khi_doi()


if __name__ == "__main__":
    b = BoSung()
    b.tai(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "chuan")
    b.cho()
    if b.loi:
        sys.exit("; ".join(b.loi.values()))
    print(b.auto_editor())
