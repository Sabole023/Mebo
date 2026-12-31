"""Bản xem nhẹ cho màn Tự chỉnh: mỗi file trong bản dựng một bản nhỏ, làm ở nền với ưu tiên thấp. Source chỉ được đọc."""
import array
import hashlib
import os
import shutil
import threading
from pathlib import Path

from . import bandung, canh
from .tep import doc_json, ghi_json
from .xem import LoiXem, Xem

CHO = f"{bandung.APP}/nhe"
MUC = {"nhe": 360, "vua": 540, "net": 720}
CON_TRONG = 5 * 10**9  # ổ còn ít hơn thì dọn bản nhẹ lâu không dùng
_TAN, _NHIP = 4000, 20


def dinh(b: bytes) -> list[int]:
    """Đỉnh từng 0,05 giây, từ 0 đến 100."""
    a, k = array.array("h", b[:len(b) // 2 * 2]), _TAN // _NHIP
    return [round(min(32767, max(max(x), -min(x))) / 327.67) for i in range(0, len(a), k) if (x := a[i:i + k])]


class Nhe:
    def __init__(self, xem: Xem):
        self.xem, self._khoa = xem, threading.Condition()
        self._cho, self._dang, self._hong, self._luong = {}, None, {}, None

    def _ten(self, p: Path, muc: str) -> str:
        s = p.stat()
        return hashlib.md5(f"{p}|{s.st_size}|{s.st_mtime_ns}".encode()).hexdigest()[:16] + f"_{MUC[muc]}"

    def xin(self, du_an: Path, tep: list[str], muc: str) -> dict:
        """Trả ngay thứ đã có; thứ còn thiếu thì xếp hàng làm, theo đúng thứ tự được hỏi."""
        du_an, ra, cho = Path(du_an).resolve(), {}, {}
        if muc not in MUC:
            raise LoiXem("Mức xem không hợp lệ")
        for t in tep:
            p = (du_an / canh.DOCS / t).resolve()
            if not p.is_file():
                ra[t] = {"loi": "Không thấy file"}
                continue
            ten = self._ten(p, muc)
            co = next((f for d in (".mp4", ".webm", ".m4a") if (f := du_an / CHO / (ten + d)).is_file()), None)
            if co:
                try:
                    os.utime(co)
                except OSError:
                    pass
                ra[t] = {"duong": f"{CHO}/{co.name}"}
            elif ten in self._hong:
                ra[t] = {"loi": self._hong[ten]}
            else:
                ra[t] = {"cho": True}
                cho[ten] = (du_an, p, muc)
        with self._khoa:
            self._cho = cho  # chỉ làm thứ màn hình đang cần; đổi mức hay đổi phim thì bỏ hàng cũ
            if cho and not (self._luong and self._luong.is_alive()):
                self._luong = threading.Thread(target=self._lam, daemon=True)
                self._luong.start()
        return ra

    def thoi(self) -> None:
        with self._khoa:
            self._cho = {}

    def song(self, du_an: Path, tep: str) -> list[int]:
        du_an = Path(du_an).resolve()
        p = (du_an / canh.DOCS / tep).resolve()
        if not p.is_file():
            return []
        f = du_an / CHO / (self._ten(p, "nhe")[:16] + ".json")
        try:
            if isinstance(d := doc_json(f, None), list):
                return d
        except ValueError:
            pass
        try:
            d = dinh(self.xem._chay(["-i", p, "-map", "0:a:0", "-ac", 1, "-ar", _TAN, "-f", "s16le", "-"], nhe=True))
        except (LoiXem, OSError):
            return []
        ghi_json(f, d)
        return d

    def _don(self, cho: Path) -> None:
        try:
            ds = sorted((f for f in cho.iterdir() if f.suffix in (".mp4", ".webm", ".m4a")), key=lambda f: f.stat().st_mtime)
            while ds and shutil.disk_usage(cho).free < CON_TRONG:
                ds.pop(0).unlink(missing_ok=True)
        except OSError:
            pass

    def _lam(self) -> None:
        while True:
            with self._khoa:
                if not self._cho:
                    self._luong = None
                    return
                ten = next(iter(self._cho))
                du_an, p, muc = self._cho.pop(ten)
            try:
                d = bandung.soi(p)
                if not d:
                    raise LoiXem("File bị hỏng")
                (du_an / CHO).mkdir(parents=True, exist_ok=True)
                self._don(du_an / CHO)
                self._mot(d, p, du_an / CHO / ten, MUC[muc])
            except (LoiXem, OSError) as e:
                if not self.xem._cam:
                    self._hong[ten] = str(e)

    def _mot(self, d: dict, p: Path, dich: Path, cao: int) -> None:
        luong = max(1, (os.cpu_count() or 2) // 2)
        tieng = ["-map", "0:a:0?", "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-ar", "48000"]
        if not d["hinh"]:
            return self.xem._ra_file(["-i", p, *tieng, "-movflags", "+faststart"], dich.with_suffix(".m4a"), nhe=True)
        co = f"scale='if(gt(iw,ih),-2,min({cao},iw))':'if(gt(iw,ih),min({cao},ih),-2)':flags=fast_bilinear"
        if d["trong"]:  # H.264 không giữ được nền trong
            return self.xem._ra_file(["-i", p, "-map", "0:v:0", "-an", "-vf", f"{co},format=yuva420p", "-fpsmax", 30, "-c:v", "libvpx-vp9", "-crf", 34, "-b:v", 0, "-deadline", "realtime", "-cpu-used", 8, "-g", 15, "-auto-alt-ref", 0, "-threads", luong], dich.with_suffix(".webm"), nhe=True)
        self.xem._ra_file(["-hwaccel", "auto", "-i", p, "-map", "0:v:0", "-vf", f"{co},format=yuv420p", "-fpsmax", 30, "-c:v", "libx264", "-preset", "veryfast", "-crf", 26, "-g", 15, "-bf", 0, "-threads", luong, *tieng, "-movflags", "+faststart"], dich.with_suffix(".mp4"), nhe=True)
