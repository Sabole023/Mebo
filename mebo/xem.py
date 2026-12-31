"""Xem và nghe clip gốc trong app: bản nhẹ, ảnh lớn, hình sóng, làm đúng lúc cần. Chỉ đọc source, và buông hết khi source sắp di chuyển."""
import array
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from . import may, phanloai
from .phanloai import TIENG, XEM as CHO
from .tep import doc_json, ghi_json

COT, _TAN, _DAI_NHAT = 200, 2000, 6 * 3600
_AN = subprocess.CREATE_NO_WINDOW


class LoiXem(Exception):
    pass


class Xem:
    def __init__(self, khi_doi: Callable[[], None], ffmpeg: str = "ffmpeg"):
        self._khi_doi, self.ffmpeg = khi_doi, ffmpeg
        self._khoa, self._mo_clip, self._ps = threading.Lock(), None, set()
        self._cam, self._dang, self._hong = 0, set(), set()

    def _chay(self, lenh: list, cwd=None, la_clip=False, nhe=False) -> bytes:
        with self._khoa:
            if self._cam:
                raise LoiXem("Đang di chuyển source, chờ một chút rồi mở lại")
            if la_clip and self._mo_clip:  # bấm sang clip khác thì bỏ clip đang làm dở
                self._mo_clip.kill()
            p = subprocess.Popen([self.ffmpeg, "-v", "error", "-nostdin", "-y", *map(str, lenh)], cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=_AN | (subprocess.BELOW_NORMAL_PRIORITY_CLASS if nhe else 0))
            self._ps.add(p)
            if la_clip:
                self._mo_clip = p
        try:
            ra = p.communicate()[0]
        finally:
            with self._khoa:
                self._ps.discard(p)
                if self._mo_clip is p:
                    self._mo_clip = None
        if p.returncode:
            raise LoiXem("Không mở được file này. Có thể file bị hỏng")
        return ra

    def nghi(self):
        """Trong khối with này không còn ai mở source."""
        x = self

        class K:
            def __enter__(self):
                with x._khoa:
                    x._cam += 1
                    for p in x._ps:
                        p.kill()
                het = time.time() + 10
                while x._ps and time.time() < het:
                    time.sleep(.02)

            def __exit__(self, *a):
                with x._khoa:
                    x._cam -= 1
        return K()

    def _ra_file(self, lenh: list, dich: Path, la_clip=False, nhe=False) -> None:
        """Làm ở folder tạm rồi mới đưa vào, để không ai thấy file dở."""
        with tempfile.TemporaryDirectory() as t:
            tam = Path(t) / f"a{dich.suffix}"
            self._chay([*lenh, tam], la_clip=la_clip, nhe=nhe)
            if not tam.is_file():
                raise LoiXem("Không lấy được hình của file này")
            dich.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(tam, dich)

    def clip(self, du_an: Path, ma: str) -> str:
        """Đường dẫn trong dự án của bản nhẹ, trình phát nào cũng mở được."""
        d = phanloai.file_goc(du_an).get(ma)
        if not d or not (f := Path(d["file"])).is_file():
            raise LoiXem("Không thấy file gốc. Kiểm tra ổ chứa source")
        tieng = f.suffix.lower() in TIENG
        ten = f"{CHO}/{ma}{'.m4a' if tieng else '.mp4'}"
        dich = Path(du_an) / ten
        if not dich.is_file():
            hinh = [] if tieng else ["-map", "0:v:0", "-vf", "scale=960:960:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=fast_bilinear,format=yuv420p", "-fpsmax", "30", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26", "-g", "30"]
            self._ra_file([*([] if tieng else ["-hwaccel", "auto"]), "-i", f, *hinh, "-map", "0:a:0" + ("" if tieng else "?"), "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-movflags", "+faststart"], dich, la_clip=True)
        return ten

    def anh_lon(self, du_an: Path) -> None:
        """Lấy ở nền một khung lớn giữa mỗi video, xong vài ảnh lại báo giao diện."""
        du_an, viec = Path(du_an), {}
        co = {p.stem for p in (du_an / CHO).glob("*.jpg")}
        for ma, d in phanloai.file_goc(du_an).items():
            if ma not in co and Path(d["file"]).suffix.lower() not in TIENG and d.get("sheet"):
                viec[du_an / CHO / f"{ma}.jpg"] = (d["file"], phanloai._so(d.get("sec")) / 2)
        with self._khoa:
            viec = {p: v for p, v in viec.items() if p not in self._dang | self._hong}
            self._dang |= set(viec)
        if viec:
            threading.Thread(target=self._lam_anh, args=(viec,), daemon=True).start()

    def dang_lam(self) -> bool:
        return bool(self._dang)

    def _lam_anh(self, viec: dict) -> None:
        dem = iter(range(1, len(viec) + 1))

        def mot(x):
            p, (f, luc) = x
            try:
                self._ra_file(["-ss", f"{luc:.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=720:720:force_original_aspect_ratio=decrease:force_divisible_by=2", "-q:v", "4"], p)
            except (LoiXem, OSError):
                if not self._cam:  # bị ngắt vì source di chuyển thì lần sau làm lại
                    self._hong.add(p)
            with self._khoa:
                self._dang.discard(p)
            if next(dem) % 12 == 0:
                self._khi_doi()
        with ThreadPoolExecutor(may.luong(3)) as ex:
            list(ex.map(mot, viec.items()))
        self._khi_doi()

    def _dinh(self, f: str) -> list[int] | None:
        """Hình sóng của cả file, chỗ to nhất là 100. File hỏng thì rỗng, bị ngắt giữa chừng thì None."""
        try:
            a = array.array("h", (b := self._chay(["-t", _DAI_NHAT, "-i", f, "-map", "0:a:0", "-ac", 1, "-ar", _TAN, "-f", "s16le", "-"]))[:len(b) // 2 * 2])
        except (LoiXem, OSError):
            return None if self._cam else []
        k = max(1, len(a) / COT)
        ra = [max(max(x), -min(x)) if (x := a[int(i * k):int((i + 1) * k)]) else 0 for i in range(COT)]
        to = max(ra)
        return [round(x * 100 / to) for x in ra] if to else ra

    def song(self, du_an: Path) -> dict[str, list[int]]:
        f = Path(du_an) / CHO / "song.json"
        try:
            cu = doc_json(f, {})
        except ValueError:
            cu = {}
        viec = {ma: d["file"] for ma, d in phanloai.file_goc(du_an).items() if Path(d["file"]).suffix.lower() in TIENG}
        moi = [ma for ma in viec if ma not in cu]
        if moi:
            with ThreadPoolExecutor(may.luong(4)) as ex:
                cu |= {ma: s for ma, s in zip(moi, ex.map(lambda ma: self._dinh(viec[ma]), moi)) if s is not None}
            ghi_json(f, cu)
        return {ma: cu.get(ma, []) for ma in viec}
