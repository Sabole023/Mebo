"""Xuất file: thông số, hàng chờ và tự kiểm. Mebo tự làm, không gọi AI nào."""
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import uuid
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

from . import canh, phude, xuat
from .tep import doc_json, ghi_json
from .trangthai import APP, ban_cuoi

KHUNG = (720, 1080, 1440, 2160)  # cạnh ngắn
FPS = ("goc", "24", "25", "30", "50", "60")
AAC = (192, 320, 384)
LUFS = (-14, -16, -23, None)  # None: giữ nguyên độ lớn
DANG = {"h264": ".mp4", "h265": ".mp4", "prores": ".mov", "wav": ".wav"}
GOC = {"dang": "h264", "canh": 1080, "fps": "goc", "mbps": 0, "nen": "auto", "aac": 384, "lufs": -14, "phu_de": "dinh", "ban_khong_nhac": False, "tu": 0, "den": 0}
MAU = {  # mbps 0: tự tính theo khung và fps
    "youtube": ("YouTube", {}),
    "tiktok": ("TikTok, Reels", {"ban_khong_nhac": True}),
    "luu": ("Bản lưu nét nhất", {"dang": "h265", "canh": 0}),
    "dung_tiep": ("Để dựng tiếp", {"dang": "prores", "canh": 0, "lufs": None}),
    "tieng": ("Chỉ tiếng", {"dang": "wav"}),
}
CAM = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
THIET_BI = re.compile(r"(?i)(con|prn|aux|nul|com\d|lpt\d)$")
F_NHO, F_XONG = f"{APP}/xuat-thong-so.json", f"{APP}/da-xuat.json"


class LoiXuatPhim(Exception):
    pass


def hop_le(ts: dict) -> dict:
    """Bỏ khóa lạ, thiếu thì lấy mặc định, sai thì báo rõ."""
    ts = {k: ts.get(k, v) for k, v in GOC.items()}
    so = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and x == x
    if ts["dang"] not in DANG or ts["canh"] not in (0, *KHUNG) or ts["fps"] not in FPS or ts["aac"] not in AAC or ts["lufs"] not in LUFS \
            or ts["phu_de"] not in ("dinh", "srt", "ca_hai", "khong") or ts["nen"] not in ("auto", "khong"):
        raise LoiXuatPhim("Thông số xuất không hợp lệ")
    if not so(ts["mbps"]) or ts["mbps"] and not .5 <= ts["mbps"] <= 200:
        raise LoiXuatPhim("Bitrate từ 0,5 tới 200 Mbps")
    if not so(ts["tu"]) or not so(ts["den"]) or ts["tu"] < 0 or ts["den"] < 0 or ts["den"] and ts["den"] - ts["tu"] < .2:
        raise LoiXuatPhim("Giây cuối phải sau giây đầu")
    ts["ban_khong_nhac"] = bool(ts["ban_khong_nhac"])
    return ts


def ten_sach(ten: str) -> str:
    t = re.sub(r"\s+", " ", CAM.sub("", str(ten))).strip(" .")[:120].strip(" .")
    if not t or THIET_BI.fullmatch(t.split(".")[0]):
        raise LoiXuatPhim("Tên file không dùng được. Hãy gõ tên khác")
    return t


def co_khung(phim: dict, canh_: int) -> tuple[int, int]:
    """Giữ tỷ lệ của phim. canh_ 0: bằng source lớn nhất, không dưới 1080 và không quá 4K."""
    w, h = phim["w"], phim["h"]
    if not canh_:
        canh_ = min(2160, max(1080, phim["net"]))
    k = Fraction(canh_, min(w, h))
    return tuple(2 * round(x * k / 2) for x in (w, h))


def mbps(ts: dict, co: tuple[int, int], fps: float) -> float:
    if ts["mbps"]:
        return ts["mbps"]
    diem, nhanh = co[0] * co[1], fps > 32
    return next(b if nhanh else a for tran, a, b in ((1.0e6, 8, 12), (2.2e6, 16, 24), (4e6, 24, 32), (1e12, 45, 68)) if diem <= tran)


def uoc_mb(ts: dict, phim: dict) -> int:
    """Ước chừng dung lượng một file. H.265 theo CRF nên chỉ là khoảng."""
    dai = (ts["den"] or phim["dai"]) - ts["tu"]
    if ts["dang"] == "wav":
        return max(1, round(dai * 48000 * 6 / 1e6))
    co = co_khung(phim, ts["canh"])
    fps = float(Fraction(phim["fps"]) if ts["fps"] == "goc" else Fraction(ts["fps"]))
    if ts["dang"] == "prores":
        return max(1, round(dai * co[0] * co[1] * fps * 3.54 / 8 / 1e6))
    return max(1, round(dai * (mbps(ts, co, fps) * (.6 if ts["dang"] == "h265" else 1) + ts["aac"] / 1000) / 8))


@functools.lru_cache(512)
def _soi(p: str, luc: int) -> dict | None:
    r = subprocess.run(["ffprobe", "-v", "error", "-of", "json", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate:stream_side_data=rotation", p],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=xuat.AN)
    try:
        d = json.loads(r.stdout)
        v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
        ra = {"dai": float(d["format"].get("duration") or 0), "tieng": any(s["codec_type"] == "audio" for s in d["streams"])}
        if v:
            xoay = any(int(float(s.get("rotation") or 0)) % 180 for s in v.get("side_data_list") or [])
            ra |= {"w": v["height"] if xoay else v["width"], "h": v["width"] if xoay else v["height"], "fps": v["r_frame_rate"]}
        return ra
    except (ValueError, KeyError):
        return None


def soi(p: Path) -> dict | None:
    try:
        return _soi(str(p), p.stat().st_mtime_ns)
    except OSError:
        return None


def phim_cua(du_an: Path, video: str) -> dict:
    """Mọi thứ cần biết về bản dựng sắp xuất."""
    du_an = Path(du_an)
    plan, docs = canh.plan_cua(du_an, video), du_an / canh.DOCS
    if not plan:
        raise LoiXuatPhim("Bản này không có kế hoạch dựng đi kèm nên không xuất lại được. Hãy chọn bản khác")
    d = soi(du_an / video)
    if not d or "w" not in d:
        raise LoiXuatPhim("Không đọc được bản dựng này")
    dong = canh._doc(docs / plan)
    duong = {x["file"]: (docs / x["file"]).resolve() for x in dong if x.get("file") and x["file"] != canh.TRONG}
    hinh = [soi(duong[x["file"]]) for x in dong if x.get("file") in duong and x["track"].upper().startswith("V1")]
    return {"plan": plan, "w": d["w"], "h": d["h"], "fps": d["fps"], "dai": round(d["dai"], 2), "tieng": d["tieng"],
            "net": max((min(x["w"], x["h"]) for x in hinh if x and "w" in x), default=1080),
            "thieu": sorted({*(p.name for p in duong.values() if not p.is_file()), *(Path(x["lut"]).name for x in dong if (x.get("lut") or "").strip() and not (docs / x["lut"].strip()).is_file())}),
            "co_nhac": any(re.search(r"(?i)[\\/]sound[\\/]music[\\/]", str(p)) for p in duong.values()),
            "co_phu_de": any((x.get("chu") or "").startswith("@") or "pd:1" in (x.get("kieu") or "").split() for x in dong)}


# Lời qc của vedit.py thành lời người dùng hiểu; số giây trong ngoặc là chỗ để bấm tới
LOI_QC = ((r"^KHONG CO HINH", "Không có hình"), (r"^khong co tieng", "Không có tiếng"), (r"^fps ", "Fps không đúng"), (r"^khung ", "Khung hình không đúng"), (r"^do dai hinh", "Hình và tiếng dài khác nhau"),
          (r"^loi giai ma", "File có đoạn bị hỏng"), (r"^true peak", "Tiếng có chỗ quá to"), (r"^loudness", "Độ lớn tiếng lệch mức đã chọn"), (r"^den:", "Màn hình đen"), (r"^dung_hinh", "Hình đứng yên"),
          (r"^im_lang", "Im lặng hơn 2 giây"), (r"^shot duoi 7", "Cảnh ngắn chưa tới 7 khung hình"), (r"frame lap \(giat\)", "Có chỗ bị giật"), (r"khong co trong plan", "Hình đổi đột ngột"))


def _giay(chu: str) -> list[float]:
    if m := re.findall(r"(\d+):(\d\d\.\d+)", chu):
        return [int(a) * 60 + float(b) for a, b in m]
    return [float(x) for x in re.findall(r"'(\d+(?:\.\d+)?)'(?:, '[\d.]+'\))?", chu)]


def doc_qc(ra: str, lech: float = 0) -> list[dict]:
    kq = []
    for d in ra.splitlines():
        if m := re.match(r"(FAIL|XEM LAI) (.*)", d.strip()):
            if chu := next((c for r, c in LOI_QC if re.search(r, m[2])), None):
                kq.append({"nang": m[1] == "FAIL", "chu": chu, "giay": [round(g + lech, 2) for g in _giay(m[2])[:12]]})
    return kq


class HangCho:
    """Xuất lần lượt từng bản. Thêm vào là chụp lại kế hoạch dựng, nên sửa phim sau đó không lẫn vào bản đang chờ."""

    def __init__(self, khi_doi: Callable[[], None] = lambda: None, chay=None):
        self.ds: list[dict] = []
        self._doi, self._chay, self._khoa, self._huy, self._luong = khi_doi, chay or self._goi, threading.RLock(), set(), None

    # --- Người dùng ---
    def them(self, du_an: Path, video: str, ts: dict, ten: str, folder: str = "") -> list[str]:
        du_an, ts, ten = Path(du_an), hop_le(ts), ten_sach(ten)
        phim = phim_cua(du_an, video)
        if phim["thieu"]:
            raise LoiXuatPhim(f"Không còn thấy {len(phim['thieu'])} file: {', '.join(phim['thieu'][:3])}")
        if ts["dang"] == "wav" and not phim["tieng"]:
            raise LoiXuatPhim("Phim này không có tiếng")
        if ts["tu"] >= phim["dai"]:
            raise LoiXuatPhim("Giây đầu nằm ngoài phim")
        ts["den"] = 0 if ts["den"] >= phim["dai"] else ts["den"]
        noi = Path(folder) if folder else du_an / "Export/Final"
        try:
            noi.mkdir(parents=True, exist_ok=True)
            trong = shutil.disk_usage(noi).free / 1e6
        except OSError:
            raise LoiXuatPhim(f"Không dùng được folder {noi}") from None
        can = uoc_mb(ts, phim) * (2 if ts["ban_khong_nhac"] and phim["co_nhac"] else 1)
        if can * 2.2 > trong:  # vừa bản tạm vừa bản cuối
            raise LoiXuatPhim(f"Ổ này còn {round(trong / 1000)} GB, cần khoảng {max(1, round(can * 2.2 / 1000))} GB")
        ghi_json(du_an / F_NHO, {"ts": ts, "folder": str(noi) if folder else ""})
        ra = [self._mot(du_an, video, phim, ts, ten, noi, False)]
        if ts["ban_khong_nhac"] and phim["co_nhac"]:
            ra.append(self._mot(du_an, video, phim, ts, ten + "_khong-nhac", noi, True))
        self._danh_thuc()
        return ra

    def huy(self, id: str) -> None:
        with self._khoa:
            for x in self.ds:
                if x["id"] == id and x["tt"] in ("cho", "chay"):
                    self._huy.add(id)
                    if x["tt"] == "cho":
                        self._ket(x, "huy", "")
        self._doi()

    def bo_xong(self) -> None:
        with self._khoa:
            self.ds = [x for x in self.ds if x["tt"] in ("cho", "chay")]
        self._doi()

    def hien(self) -> list[dict]:
        with self._khoa:
            return [{k: v for k, v in x.items() if k[0] != "_"} for x in self.ds]

    def ban(self) -> bool:
        with self._khoa:
            return any(x["tt"] in ("cho", "chay") for x in self.ds)

    def ban_cua(self, ten: str) -> bool:
        with self._khoa:
            return any(x["tt"] in ("cho", "chay") and x["du_an"] == ten for x in self.ds)

    def tat(self) -> None:
        for x in self.hien():
            self.huy(x["id"])
        if (luong := self._luong) and luong is not threading.current_thread():
            luong.join(15)

    # --- Máy ---
    def _mot(self, du_an, video, phim, ts, ten, noi, khong_nhac) -> str:
        id, docs = uuid.uuid4().hex[:10], du_an / canh.DOCS
        chup, dong = docs / f".xuat-{id}.csv", (docs / phim["plan"]).read_text("utf-8-sig")
        kem = []
        for k, f in enumerate(sorted(set(re.findall(r"@([^,\"\r\n]+\.srt)", dong)))):  # phụ đề nằm ở file riêng, người dùng còn sửa được
            if (docs / f).is_file():
                kem.append(docs / f".xuat-{id}-{k}.srt")
                shutil.copyfile(docs / f, kem[-1])
                if (t := (docs / f).with_suffix(".tu.json")).is_file():
                    kem.append(docs / f".xuat-{id}-{k}.tu.json")
                    shutil.copyfile(t, kem[-1])
                dong = dong.replace("@" + f, f"@.xuat-{id}-{k}.srt")
        chup.write_text(dong, encoding="utf-8", newline="")
        x = {"id": id, "du_an": du_an.name, "video": video, "ten": ten + DANG[ts["dang"]], "folder": str(noi), "ts": ts, "tt": "cho", "phan": 0, "loi": "", "qc": None, "file": "",
             "_du_an": du_an, "_phim": phim, "_plan": chup, "_kem": kem, "_khong_nhac": khong_nhac}
        with self._khoa:
            self.ds.append(x)
        return id

    def _danh_thuc(self) -> None:
        with self._khoa:
            if not self._luong or not self._luong.is_alive():
                self._luong = threading.Thread(target=self._vong, daemon=True)
                self._luong.start()
        self._doi()

    def _vong(self) -> None:
        while True:
            with self._khoa:
                x = next((x for x in self.ds if x["tt"] == "cho"), None)
                if not x:
                    self._luong = None
                    return
                x["tt"] = "chay"
            self._doi()
            try:
                x["file"], x["qc"] = self._lam(x)
                self._ket(x, "xong", "")
            except LoiXuatPhim as e:
                self._ket(x, "huy" if x["id"] in self._huy else "loi", "" if x["id"] in self._huy else str(e))
            except Exception as e:  # một bản hỏng thì các bản sau vẫn phải chạy
                traceback.print_exc()
                self._ket(x, "loi", f"Lỗi không rõ: {e}")
            self._doi()

    def _ket(self, x: dict, tt: str, loi: str) -> None:
        for f in (x["_plan"], *x["_kem"]):
            f.unlink(missing_ok=True)
        with self._khoa:
            x.update(tt=tt, loi=loi, phan=1 if tt == "xong" else x["phan"])
        if tt == "xong":
            f = x["_du_an"] / F_XONG
            ghi_json(f, [{"file": x["file"], "luc": time.time(), "ts": x["ts"], "qc": x["qc"], "video": x["video"]}, *[y for y in doc_json(f, []) if y.get("file") != x["file"]]][:50])

    def _phan(self, x: dict, phan: float) -> None:
        if phan - x["phan"] >= .01:
            x["phan"] = round(min(phan, .99), 3)
            self._doi()

    def _lam(self, x: dict) -> tuple[str, list[dict]]:
        ts, phim, noi = x["ts"], x["_phim"], Path(x["folder"])
        fps = phim["fps"] if ts["fps"] == "goc" else ts["fps"]
        w, h = co_khung(phim, ts["canh"])
        tam = noi / f".mebo-xuat-{x['id']}"
        try:
            try:
                tam.mkdir()
            except OSError:
                raise LoiXuatPhim(f"Không ghi được vào {noi}") from None
            ra = tam / x["ten"]
            lenh = ["export", x["_plan"], ra, "--fps", phim["fps"], "--fps-ra", fps, "--size", f"{w}x{h}", "--mbps", mbps(ts, (w, h), float(Fraction(fps))), "--card", ts["nen"], "--aac", ts["aac"],
                    *(["--giu-tieng"] if ts["lufs"] is None else ["--lufs", ts["lufs"]]), *(["--h265"] if ts["dang"] == "h265" else ["--prores"] if ts["dang"] == "prores" else []),
                    *(["--bo-phu-de"] if ts["phu_de"] in ("srt", "khong") else []), *(["--bo-nhac"] if x["_khong_nhac"] else []), *(["--tu", ts["tu"], "--den", ts["den"] or phim["dai"]] if ts["tu"] or ts["den"] else [])]
            may = x["_du_an"] / APP / "may/export.json"
            may.unlink(missing_ok=True)

            def tien():
                try:
                    d = json.loads(may.read_text("utf-8"))
                    p = min(1, d["xong"] / max(d["tong"], .01))
                    self._phan(x, {"ghep": p * .45, "nen": .45 + p * .35, "tieng": .8 + p * .1}.get(d["viec"], 0))
                except (OSError, ValueError, KeyError):
                    pass
            self._chay(lenh, lambda: x["id"] in self._huy, tien)
            if not ra.is_file():
                raise LoiXuatPhim("Máy không tạo được file. Hãy thử lại")
            self._phan(x, .9)
            qc = self._kiem(x, ra, fps, f"{w}x{h}")
            if ts["phu_de"] in ("srt", "ca_hai") and phim["co_phu_de"] and not x["_khong_nhac"]:
                self._srt(x, tam / (Path(x["ten"]).stem + ".srt"))
            with self._khoa:  # hai bản cùng tên không giành nhau một chỗ
                ten = ten_trong(noi, Path(x["ten"]).stem, Path(x["ten"]).suffix)
                if (s := ra.with_suffix(".srt")).is_file():
                    os.replace(s, noi / f"{ten}.srt")
                os.replace(ra, dich := noi / (ten + ra.suffix))
            return str(dich), qc
        except OSError as e:
            raise LoiXuatPhim("Ổ đĩa đầy hoặc bị rút ra giữa chừng" if e.errno in (2, 5, 19, 28) or getattr(e, "winerror", 0) in (21, 112, 433) else f"Không ghi được file: {e.strerror}") from None
        finally:
            shutil.rmtree(tam, ignore_errors=True)

    def _kiem(self, x: dict, ra: Path, fps: str, co: str) -> list[dict]:
        ts, phim = x["ts"], x["_phim"]
        d, can = soi(ra), (ts["den"] or phim["dai"]) - ts["tu"]
        if not d or abs(d["dai"] - can) > .25:
            raise LoiXuatPhim("File xuất ra bị thiếu. Hãy thử lại")
        if ts["dang"] == "wav":
            return []
        chu = self._chay(["qc", ra, "--fps", fps, "--size", co, *(["--lufs", ts["lufs"]] if ts["lufs"] else []), *([] if ts["tu"] or ts["den"] or Fraction(fps) != Fraction(phim["fps"]) else ["--plan", x["_plan"]])], lambda: x["id"] in self._huy, lambda: None)
        bo = {"Độ lớn tiếng lệch mức đã chọn"} if ts["lufs"] is None else set()
        return [y for y in doc_qc(chu or "", ts["tu"]) if y["chu"] not in bo and not (y["chu"] == "Không có tiếng" and not phim["tieng"])]

    @staticmethod
    def _srt(x: dict, ra: Path) -> None:
        docs, ts = x["_du_an"] / canh.DOCS, x["ts"]
        het, ds = ts["den"] or x["_phim"]["dai"], []
        for d in canh.bung(docs, canh._doc(x["_plan"])):
            if "pd:1" in (d.get("kieu") or "").split() and d.get("chu"):
                a = canh._so(d.get("start"))
                b = a + canh._so(d.get("out")) - canh._so(d.get("in"))
                if b > ts["tu"] and a < het:
                    ds.append([max(a, ts["tu"]) - ts["tu"], min(b, het) - ts["tu"], d["chu"].replace("\\n", "\n").replace("*", "")])
        if ds:
            ra.write_text(phude.thanh_srt(ds), encoding="utf-8-sig", newline="\n")

    @staticmethod
    def _goi(lenh: list, huy: Callable[[], bool], nhip: Callable[[], None]) -> str:
        with tempfile.TemporaryFile() as f:
            p = subprocess.Popen(xuat._lenh(*lenh), stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, creationflags=xuat.AN)
            while p.poll() is None:
                if huy():
                    subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=xuat.AN)
                    p.wait()
                    raise LoiXuatPhim("Đã hủy")
                nhip()
                time.sleep(.15)
            f.seek(0)
            chu = f.read().decode("utf-8", "replace")
            if p.returncode:
                print(chu[-1500:], file=sys.stderr)  # vào nhật ký lỗi của Mebo
                loi = next((d[4:].strip() for d in reversed(chu.splitlines()) if d.startswith("LOI:")), "")
                raise LoiXuatPhim("Ổ đĩa đầy" if "No space left" in chu else f"Không xuất được{': ' + loi if loi else '. Hãy thử lại'}")
            return chu


def ten_trong(noi: Path, ten: str, duoi: str) -> str:
    """Tên chưa ai dùng: v01 thì lên v02, không có số thì thêm _v02."""
    m = re.fullmatch(r"(.*_v)(\d+)(_khong-nhac)?", ten)
    dau, so, duoi_ten = (m[1], int(m[2]), m[3] or "") if m else (None, 1, "")
    while (noi / (ten + duoi)).exists():
        so += 1
        ten = f"{dau}{so:02d}{duoi_ten}" if m else f"{re.sub(r'_v[0-9]+$', '', ten)}_v{so:02d}"
    return ten


def don(du_an: Path) -> None:
    """App tắt lúc đang xuất thì còn sót bản chụp; dọn khi mở lại."""
    for f in (Path(du_an) / canh.DOCS).glob(".xuat-*"):
        f.unlink(missing_ok=True)


def mac_dinh(du_an: Path, video: str, ten: str, rieng: list[dict]) -> dict:
    """Mọi thứ màn Xuất file cần để mở ra là dùng được ngay."""
    phim, nho = phim_cua(du_an, video), doc_json(Path(du_an) / F_NHO, {})
    try:
        ts = hop_le({**nho["ts"], "tu": 0, "den": 0})
    except (LoiXuatPhim, KeyError, TypeError, AttributeError):
        ts, nho = dict(GOC), {}
    noi = nho.get("folder") or ""
    if noi and not Path(noi).is_dir():
        noi = ""
    return {"phim": phim, "ts": ts, "folder": noi, "goc": str(Path(du_an) / "Export/Final"), "ten": ten,
            "mau": [{"id": k, "ten": t, "ts": {**GOC, **d}} for k, (t, d) in MAU.items()] + [{"id": f"rieng{i}", "ten": m["ten"], "ts": m["ts"], "rieng": True} for i, m in enumerate(rieng)]}


def da_xuat(du_an: Path) -> list[dict]:
    """Các bản Mebo đã xuất, rồi tới bản cuối do AI xuất ở bản Mebo trước."""
    ds = doc_json(Path(du_an) / F_XONG, [])
    co = {Path(x["file"]) for x in ds}
    return [{**x, "con": Path(x["file"]).is_file()} for x in ds] + [{"file": str(p), "qc": None, "con": True, "video": ""} for p in reversed(ban_cuoi(du_an)) if p not in co]


def tinh(ts: dict, phim: dict, folder: str) -> dict:
    ts = hop_le(ts)
    noi = Path(folder)
    while not noi.exists() and noi != noi.parent:
        noi = noi.parent
    try:
        trong = shutil.disk_usage(noi).free
    except OSError:
        trong = 0
    co = co_khung(phim, ts["canh"])
    fps = float(Fraction(phim["fps"]) if ts["fps"] == "goc" else Fraction(ts["fps"]))
    return {"co": list(co), "mb": uoc_mb(ts, phim) * (2 if ts["ban_khong_nhac"] and phim["co_nhac"] else 1), "mbps": mbps(ts, co, fps), "trong": trong, "fps": round(fps, 2)}
