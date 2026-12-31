"""Bản xem nhẹ cho màn Tự chỉnh: mỗi file trong bản dựng có một bản hình nhỏ và một bản tiếng, làm ở nền với ưu tiên thấp. Source chỉ được đọc."""
import array
import hashlib
import math
import os
import shutil
import tempfile
import threading
from pathlib import Path

from . import bandung, canh
from .tep import doc_json, ghi_json
from .xem import LoiXem, Xem

CHO = f"{bandung.APP}/nhe"
MUC = {"nhe": 360, "vua": 540, "net": 720}
CON_TRONG = 5 * 10**9  # ổ còn ít hơn thì dọn bản nhẹ lâu không dùng
_TAN, _NHIP = 4000, 20
_709 = ["-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]  # không ghi thì trình duyệt đoán hình nhỏ là 601 và đổi màu


def dinh(b: bytes) -> list[int]:
    """Đỉnh từng 0,05 giây, từ 0 đến 100."""
    a, k = array.array("h", b[:len(b) // 2 * 2]), _TAN // _NHIP
    return [round(min(32767, max(max(x), -min(x))) / 327.67) for i in range(0, len(a), k) if (x := a[i:i + k])]


class Nhe:
    def __init__(self, xem: Xem):
        self.xem, self._khoa = xem, threading.Lock()
        self._cho, self._hong, self._luong, self._loai = {}, {}, None, {}

    def _ten(self, p: Path) -> str:
        s = p.stat()
        return hashlib.md5(f"3|{p}|{s.st_size}|{s.st_mtime_ns}".encode()).hexdigest()[:16]

    def _biet(self, ten: str, p: Path) -> dict | None:
        if ten not in self._loai:
            self._loai[ten] = bandung.soi(p)
        return self._loai[ten]

    def xin(self, du_an: Path, tep: list[str], muc: str) -> dict:
        """{tep: hinh, tieng (đường trong dự án), cho, loi}. Thứ còn thiếu thì xếp hàng làm, theo đúng thứ tự được hỏi."""
        du_an, ra, cho = Path(du_an).resolve(), {}, {}
        if muc not in MUC:
            raise LoiXem("Mức xem không hợp lệ")
        for khoa in tep:
            t, _, toc = khoa.partition("|")  # "đường dẫn|tốc độ"; Windows không cho dấu | trong tên file
            toc = canh._so(toc, 1) if toc else 1
            p = (du_an / canh.DOCS / t).resolve()
            if not p.is_file():
                ra[khoa] = {"loi": "Không thấy file"}
                continue
            ten = self._ten(p)
            if not (d := self._biet(ten, p)):
                ra[khoa] = {"loi": "File bị hỏng"}
                continue
            x = ra[khoa] = {}
            if d["tieng"]:
                self._mot_ban(x, "tieng", du_an, p, f"{ten}{'' if toc == 1 else f'_{toc:g}'}.wav", {**d, "toc": toc}, 0, cho)
            if d["hinh"]:
                if d.get("anh"):  # ảnh chỉ cần một bản, đủ nét cho mọi mức
                    self._mot_ban(x, "hinh", du_an, p, f"{ten}{'.png' if d['trong'] else '.jpg'}", d, 1080, cho)
                    continue
                duoi = ("_nguoc" if toc < 0 else "") + (".webm" if d["trong"] else ".mp4")
                self._mot_ban(x, "hinh", du_an, p, f"{ten}_{MUC[muc]}{duoi}", {**d, "toc": toc}, MUC[muc], cho)
                if "hinh" not in x and (khac := next((f for m in MUC.values() if (f := f"{ten}_{m}{duoi}") and (du_an / CHO / f).is_file()), None)):
                    x["hinh"] = f"{CHO}/{khac}"  # xem tạm mức khác trong lúc chờ
        with self._khoa:
            self._cho = cho  # chỉ làm thứ màn hình đang cần; đổi mức hay đổi phim thì bỏ hàng cũ
            if cho and not (self._luong and self._luong.is_alive()):
                self._luong = threading.Thread(target=self._lam, daemon=True)
                self._luong.start()
        return ra

    def _mot_ban(self, x: dict, loai: str, du_an: Path, p: Path, ten: str, d: dict, cao: int, cho: dict) -> None:
        f = du_an / CHO / ten
        if f.is_file():
            try:
                os.utime(f)
            except OSError:
                pass
            x[loai] = f"{CHO}/{ten}"
        elif ten in self._hong:
            x["loi"] = self._hong[ten]
        else:
            x["cho"] = True
            cho[ten] = (f, p, d, cao)

    def thoi(self) -> None:
        with self._khoa:
            self._cho = {}

    def song(self, du_an: Path, tep: str) -> list[int]:
        du_an = Path(du_an).resolve()
        p = (du_an / canh.DOCS / tep).resolve()
        if not p.is_file():
            return []
        f = du_an / CHO / f"{self._ten(p)}.json"
        try:
            if isinstance(d := doc_json(f, None), list):
                return d
        except ValueError:
            pass
        try:
            d = dinh(self.xem._chay(["-i", p, "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0", "-ac", 1, "-ar", _TAN, "-f", "s16le", "-"], nhe=True))
        except (LoiXem, OSError):
            return []
        ghi_json(f, d)
        return d

    def khung(self, du_an: Path, tep: str, giay: float) -> str:
        """Một khung nét lấy thẳng từ source, cho lúc đang dừng."""
        du_an, giay = Path(du_an).resolve(), max(0.0, float(giay))
        p = (du_an / canh.DOCS / tep).resolve()
        if not p.is_file() or not (d := self._biet(ten := self._ten(p), p)) or not d["hinh"]:
            raise LoiXem("Không lấy được hình của file này")
        f = du_an / CHO / f"khung/{ten}_{round(giay * 1000)}.png"
        if not f.is_file():
            cu = sorted(f.parent.glob("*.png"), key=lambda x: x.stat().st_mtime) if f.parent.is_dir() else []
            for x in cu[:-40]:
                x.unlink(missing_ok=True)
            self.xem._ra_file(["-ss", f"{giay:.6f}", "-i", p, "-frames:v", 1, "-vf", "scale='if(gt(iw,ih),-2,min(1080,iw))':'if(gt(iw,ih),min(1080,ih),-2)'" + ("" if d["trong"] else ":in_color_matrix=bt709") + f",format={'rgba' if d['trong'] else 'rgb24'}"], f)
        return f.relative_to(du_an).as_posix()

    def _don(self, cho: Path) -> None:
        try:
            ds = sorted((f for f in cho.iterdir() if f.suffix in (".mp4", ".webm", ".wav", ".jpg", ".png")), key=lambda f: f.stat().st_mtime)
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
                f, p, d, cao = self._cho.pop(ten)
            try:
                f.parent.mkdir(parents=True, exist_ok=True)
                self._don(f.parent)
                (self._nguoc if cao and d.get("toc", 1) < 0 else lambda d, p, cao, f: self.xem._ra_file(self._lenh(d, p, cao), f, nhe=True))(d, p, cao, f)
            except (LoiXem, OSError) as e:
                if not self.xem._cam:
                    self._hong[ten] = str(e)

    def _nguoc(self, d: dict, p: Path, cao: int, f: Path) -> None:
        """Bản hình chạy ngược: đảo từng 4 giây rồi nối, để file dài không ăn hết RAM."""
        with tempfile.TemporaryDirectory() as t:
            t, ds, het = Path(t), [], d["giay"]
            so = max(1, math.ceil(het / 4))
            for i in reversed(range(so)):
                q = t / f"{i:05}{f.suffix}"
                lenh = self._lenh({**d, "toc": 1}, p, cao)
                k = lenh.index("-i")
                lenh[k:k] = ["-ss", i * 4, "-t", 4]
                k = lenh.index("-vf") + 1
                lenh[k] += ",reverse"
                self.xem._chay([*lenh, q], nhe=True)
                if q.is_file():
                    ds.append(q)
            (t / "l.txt").write_text("".join(f"file '{q.name}'\n" for q in ds), encoding="utf-8")
            self.xem._ra_file(["-f", "concat", "-safe", 0, "-i", t / "l.txt", "-c", "copy"], f, nhe=True)

    def _lenh(self, d: dict, p: Path, cao: int) -> list:
        luong, toc = max(1, (os.cpu_count() or 2) // 2), d.get("toc", 1)
        if d.get("anh"):
            return ["-i", p, "-vf", f"scale='trunc(iw*min(1,{cao}/min(iw,ih))/2)*2':'trunc(ih*min(1,{cao}/min(iw,ih))/2)*2'", "-frames:v", 1, *(["-pix_fmt", "rgba"] if d["trong"] else ["-q:v", 3])]
        if not cao:  # đầu file đúng 44 byte để màn hình lấy từng giây một
            v, loc = abs(toc), ["areverse"] if toc < 0 else []
            while v < .5:
                v, loc = v / .5, [*loc, "atempo=0.5"]
            loc += [f"atempo={v:.6f}"] if v != 1 else []
            return ["-i", p, "-map", "0:a:0", "-af", ",".join(["aresample=48000:async=1:first_pts=0", *loc]), "-ac", 2, "-c:a", "pcm_s16le", "-map_metadata", -1, "-fflags", "+bitexact", "-flags:a", "+bitexact"]
        co = f"scale='if(gt(iw,ih),-2,min({cao},iw))':'if(gt(iw,ih),min({cao},ih),-2)':flags=fast_bilinear{':in_color_matrix=bt709' if d.get('mau709') else ''}:out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709"  # hình nhỏ không ghi hệ màu thì FFmpeg đoán là 601, còn lúc tạo phim tính là 709
        if d["trong"]:  # H.264 không giữ được nền trong
            return ["-i", p, "-map", "0:v:0", "-an", "-vf", f"{co},format=yuva420p", "-fpsmax", 30, "-c:v", "libvpx-vp9", "-crf", 30, "-b:v", 0, "-deadline", "realtime", "-cpu-used", 8, "-g", 15, "-auto-alt-ref", 0, "-threads", luong, *_709]
        return ["-hwaccel", "auto", "-i", p, "-map", "0:v:0", "-an", "-vf", f"{co},format=yuv420p", "-fpsmax", 30, "-c:v", "libx264", "-preset", "veryfast", "-crf", 25, "-g", 15, "-bf", 0, "-threads", luong, *_709, "-movflags", "+faststart"]
