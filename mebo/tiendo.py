"""Đang làm gì, xong bao nhiêu, còn bao lâu. Suy ra từ file và lệnh có thật trong dự án, không hỏi AI nên không tốn token."""
import csv
import json
import re
import statistics
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .mau import plan_moi
from .tep import doc_json, ghi_json
from .trangthai import APP

F = f"{APP}/tien-do.json"
DOCS = "Project/Docs"
MAX_AI = .95  # việc AI đang nghĩ thì không ai đo được, nên không bao giờ tự lên 100%


class Nhin:
    """Những gì thấy được trong dự án kể từ lúc giao việc."""

    def __init__(self, du_an: Path, tu: float):
        self.da, self.tu, self.xem, self.doc = Path(du_an), tu, set(), set()
        self._bang = (None, [])

    def moi(self, *mau: str, sau: float = 0) -> list[Path]:
        ra = []
        for m in mau:
            for p in self.da.glob(m):
                try:
                    if p.stat().st_mtime >= max(self.tu - 1, sau):
                        ra.append(p)
                except OSError:  # file tạm vừa bị đổi tên
                    pass
        return ra

    def may(self, lenh: str) -> dict:
        """Số đo vedit.py ghi ra; lệnh lỗi thì coi như chưa làm."""
        try:
            d = json.loads((self.da / APP / "may" / f"{lenh}.json").read_text("utf-8"))
            return d if d["luc"] >= self.tu - 1 and d["viec"] != "loi" else {}
        except (OSError, ValueError, KeyError, TypeError):
            return {}

    def bang(self) -> list[dict]:
        f = self.da / DOCS / "scan/inventory.csv"
        try:
            s = f.stat()
            luc = s.st_mtime_ns, s.st_size  # ghi hai lần sát nhau thì giờ có thể trùng
            if luc != self._bang[0]:
                with open(f, encoding="utf-8-sig", newline="") as h:
                    self._bang = (luc, list(csv.DictReader(h)))
        except (OSError, ValueError, csv.Error):
            pass
        return self._bang[1]


def _co(*mau):
    return lambda o: 1.0 if o.moi(*mau) else None


def _quet(o):
    if o.bang():
        return 1.0
    d = o.may("scan")
    return d["xong"] / d["tong"] if d.get("viec") == "quet" and d["tong"] else None


def _xem(o):
    try:  # máy đã gom clip giống nhau thì AI chỉ xem kỹ clip đại diện
        with open(o.da / DOCS / "scan/nhom.csv", encoding="utf-8-sig", newline="") as h:
            n = sum(d.get("dai_dien") == "x" for d in csv.DictReader(h))
    except (OSError, ValueError, csv.Error):
        n = 0
    return min(1, len(o.xem) / n) if (n := n or len(o.bang())) and o.xem else None


def _nhom(o):
    b = o.bang()
    return sum(bool((d.get("verdict") or "").strip()) for d in b) / len(b) if b else None


def _doc(o):
    return min(1, len(o.doc) / 7) if o.doc else None


def _xem_thu(o):
    d = max((o.may("xong"), o.may("preview")), key=lambda d: d.get("luc", 0))
    if not d:
        return 1.0 if any(p.stat().st_mtime < time.time() - 5 for p in o.moi("Export/Preview/*.mp4")) and not (o.da / APP / "may/preview.json").exists() else None
    p = d["xong"] / d["tong"] if d["tong"] else 0
    if d["lenh"] == "preview" and d["viec"] == "xong":
        return 1.0
    return {"ghep": p * .7, "nen": .7 + p * .3}.get(d["viec"], 1.0 if d["viec"] == "xong" else 0)


def _match(o):
    d = o.may("match")
    return None if not d else 1.0 if d["viec"] == "xong" else d["xong"] / d["tong"] if d["viec"] == "do mau" and d["tong"] else 0


def _chinh(o):
    """Số cảnh trong kế hoạch đã trỏ tới file màu làm trong lượt này."""
    moi, ds = {p.name for p in o.moi("**/*.cube")}, []
    if not moi:
        return None
    if ten := plan_moi(o.da):
        f = o.da / DOCS / ten
        try:
            with open(f, encoding="utf-8-sig", newline="") as h:
                ds = [re.split(r"[\\/]", d.get("lut") or "")[-1] for d in csv.DictReader(h) if (d.get("track") or "").upper().startswith("V1")]
        except (OSError, ValueError, csv.Error):
            pass
    xong = sum(x in moi for x in ds) / len(ds) if ds else 0
    if xong and o.moi("Export/Preview/*.mp4", sau=max((p.stat().st_mtime for p in o.moi("**/*.cube")), default=0)):
        return 1.0  # đã dựng bản xem thử với màu mới: cảnh còn lại là cảnh không cần chỉnh
    return xong


def _xuat(viec):
    thu_tu = ("ghep", "nen", "tieng", "xong")

    def do(o):
        d = o.may("export")
        if not d or d["viec"] not in thu_tu:
            return None
        a, b = thu_tu.index(d["viec"]), thu_tu.index(viec)
        return 1.0 if a > b else None if a < b else d["xong"] / d["tong"] if d["tong"] else 0
    return do


@dataclass(frozen=True)
class Viec:
    ma: str
    ten: str
    goc: tuple  # giây khi chưa có số đo: phần cố định, phần nhân theo cỡ
    do: Callable = lambda o: None
    theo: str = "phim"  # cỡ tính theo số clip hay số giây của phim
    may: bool = False  # máy làm: phần trăm là thật
    mem: bool = False  # AI làm, không để lại dấu chắc chắn: việc sau đã có dấu thì việc này xong


VIEC = {
    "G0": [Viec("doc", "Đọc brief", (40, 0), mem=True), Viec("ke", "Viết kế hoạch", (90, 0), mem=True)],
    "G1": [Viec("quet", "Quét source", (3, 1.5), _quet, "clip", may=True), Viec("xem", "Xem từng clip", (60, 4), _xem, "clip", mem=True),
           Viec("nhom", "Xếp nhóm", (60, 2), _nhom, "clip"), Viec("bang", "Viết bảng", (60, .5), _co(f"{DOCS}/bang.csv"), "clip")],
    "G2": [Viec("chuyen", "Tìm câu chuyện", (150, 1), _co(f"{DOCS}/dan-y.md", f"{DOCS}/cau-chuyen.md"), "clip", mem=True), Viec("so", "So cảnh đang có", (120, 1), theo="clip", mem=True),
           Viec("thieu", "Ghi cảnh thiếu", (80, 0), _co(f"{DOCS}/kiem-source.md"))],
    "goi_y": [Viec("cam", "Đọc cảm xúc phim", (120, 0), _co(f"{DOCS}/nhac/cam-xuc.json"), mem=True), Viec("tim", "Tìm bài", (240, 0), _co(f"{DOCS}/nhac/goi-y.json")),
              Viec("link", "Kiểm link", (40, 0), _co(f"{DOCS}/nhac/link-hong.json"))],
    "nghe": [Viec("do", "Đo nhạc", (40, 0), _co(f"{DOCS}/nhac/do.json"), mem=True), Viec("viet", "Viết ba phương án", (200, 1), _co(f"{DOCS}/nhac/phuong-an.json")),
             Viec("ghep", "Ghép ba phương án", (30, .5), lambda o: len(o.moi("Export/Preview/nhac/*.mp4")) / 3 or None)],
    "G3": [Viec("doc", "Đọc cách dựng", (120, 0), _doc, mem=True), Viec("ke", "Viết kế hoạch cảnh", (300, 2), _co(f"{DOCS}/plan*.csv"), mem=True),
           Viec("tl", "Dựng timeline", (60, .2), _co("Project/PR/*.xml", "Project/DR/*.otio", "Project/DR/*.fcpxml", "Project/DR/*.xml"), mem=True),
           Viec("xem", "Làm bản xem thử", (15, .3), _xem_thu, may=True), Viec("kiem", "Tự kiểm", (180, .5))],
    "G4": [Viec("do", "Đo màu từng cảnh", (60, .3), _match, mem=True), Viec("mau", "Chọn cảnh mẫu", (60, 0), mem=True),
           Viec("chinh", "Chỉnh theo cảnh mẫu", (240, 1), _chinh), Viec("kiem", "Kiểm da và mối nối", (150, .3))],
    "G5": [Viec("ghep", "Ghép hình", (60, .4), _xuat("ghep"), may=True), Viec("nen", "Nén bản cuối", (5, .2), _xuat("nen"), may=True),
           Viec("tieng", "Cân âm lượng", (5, .05), _xuat("tieng"), may=True), Viec("kiem", "Kiểm bản cuối", (120, .3))],
    "soat": [Viec("do", "Đo bản dựng", (10, .3), _co(f"{APP}/soat/da-do.txt")), Viec("xem", "AI khác xem phim", (150, .8))],
    "sua": [Viec("lam", "Sửa lỗi nặng", (240, 1))],
}
TEN = {"G0": "Brief", "G1": "Phân loại", "G2": "Phân tích", "goi_y": "Tìm nhạc", "nghe": "Ghép nhạc", "G3": "Dựng phim", "G4": "Chỉnh màu", "G5": "Xuất file", "soat": "Soát phim", "sua": "Sửa sau khi soát"}
SOAT = ("soat", "sua")  # chỉ có ở Chất lượng cao nhất: chạy sau khi dựng, và lần nữa sau khi làm màu
DAY = [b for b in VIEC if b not in SOAT]


class LichSu:
    """Mỗi việc trên máy này từng mất bao lâu. File riêng của máy, không đưa lên GitHub."""

    def __init__(self, f: Path | None):
        self.f, self._d, self._khoa = f, {}, threading.Lock()
        try:
            d = doc_json(f, {}) if f else {}
            self._d = {k: [[float(a), float(b)] for a, b in v][-8:] for k, v in d.items()}
        except (ValueError, TypeError, AttributeError, OSError):
            pass  # hỏng thì đo lại từ đầu

    def ghi(self, khoa: str, giay: float, goc: float) -> None:
        with self._khoa:
            self._d[khoa] = [*self._d.get(khoa, []), [round(giay, 1), round(goc, 1)]][-8:]
            if self.f:
                try:
                    ghi_json(self.f, self._d)
                except OSError:
                    pass

    def doan(self, khoa: str, goc: float) -> tuple[float, float, float]:
        """(ước lượng, ít, nhiều). Dưới 3 lần đo thì để khoảng rộng, vì chưa biết máy này nhanh chậm ra sao."""
        r = [a / b for a, b in self._d.get(khoa, []) if b > 0]
        if len(r) < 3:
            g = goc * statistics.median([*r, 1.0])
            return g, g * .6, g * 1.5
        g = statistics.median(r)
        return goc * g, goc * max(min(r), g * .5), goc * min(max(r), g * 2)


def _so_giay(chu) -> float:
    """"60 giây", "3 phút", "1:30" thành giây; không rõ thì 90."""
    s = str(chu or "").lower().replace(",", ".")
    if m := re.search(r"(\d+):(\d\d)", s):
        return int(m[1]) * 60 + int(m[2])
    if m := re.search(r"(\d+(?:\.\d+)?)\s*(p|m)?", s):
        return min(float(m[1]) * (60 if m[2] else 1), 7200) or 90
    return 90


def doc(du_an: Path) -> dict:
    try:
        d = doc_json(Path(du_an) / F, {})
        return d if isinstance(d, dict) else {}
    except (ValueError, OSError):
        return {}


def cac_buoc(t: dict, den: str, soat: bool = False) -> list[str]:
    """Các bước nằm trong một lượt: từ giai đoạn đang làm tới cổng sẽ dừng."""
    nhac = t["nhac"] if t["nhac"] in ("goi_y", "nghe") else None
    ds = [g for g in ("G0", "G1", "G2", "G3", "G4", "G5") if t["giai_doan"] <= g <= den]
    return [nhac if g == "G3" and nhac else g for g in ds] + (list(SOAT) if soat else [])


class TienDo:
    """Tiến độ của một lượt. `nhip` được gọi mỗi giây; mọi hàm khác chỉ đọc hoặc ghi nhận."""

    def __init__(self, du_an: Path, buoc: list[str], tu: float, ls: LichSu, brief: dict, ai: str = "", ban: str = "", sua: bool = False, co_nhac: bool = False, dang: str = "", ky: bool = False):
        """dang: đang ở bước nào của lượt nhiều bước; các bước trước nó đã xong. ky: phim còn các lần soát ở phía sau."""
        self._qua, self._ky = set(buoc[:buoc.index(dang)]) if dang in buoc else set(), ky
        self.da, self.buoc, self.ls, self.sua, self.ai, self.ban, self._brief, self._co_nhac = Path(du_an), buoc, ls, sua, ai, ban, brief, co_nhac
        self.o, self._khoa, self._luc, self._anh = Nhin(du_an, tu), threading.Lock(), time.time(), None
        self.ds = [(b, v) for b in buoc for v in VIEC[b]]
        cu = doc(du_an)
        self.tong = cu.get("tong", 0)
        cu = cu if cu.get("tu") == tu and cu.get("buoc") == buoc else {}
        self.xong, self.gom, self.phan = set(cu.get("xong", [])), cu.get("gom", 0), cu.get("phan", 0)
        self.p = {}
        self.nhip()

    @property
    def _cot(self) -> list[str]:
        return [b for b in self.buoc if b not in SOAT]

    # --- Ghi nhận ---
    def su_kien(self, d: dict) -> None:
        for c in (d.get("message") or {}).get("content") or [] if d.get("type") == "assistant" else []:
            f = str((c.get("input") or {}).get("file_path") or "").replace("\\", "/") if c.get("type") == "tool_use" else ""
            if "/sheets/" in f:
                self.o.xem.add(f)
            elif "/kho-tang/" in f or "/quy-trinh/" in f:
                self.o.doc.add(f)

    def _uoc(self, b: str, v: Viec) -> tuple[str, float]:
        n = len(self.o.bang()) or 20 if v.theo == "clip" else self._phim
        cao = v.may and any(str(d.get("w")).isdigit() and str(d.get("h")).isdigit() and min(int(d["w"]), int(d["h"])) > 1500 for d in self.o.bang())
        ai_lam = f"may {self.ban}{' 4k' if cao else ''}" if v.may else self.ai
        khoa = f"{b}.{v.ma}|{ai_lam}{'|sua' if self.sua else ''}"
        return khoa, (v.goc[0] + v.goc[1] * n) * (.5 if self.sua and not v.may else 1)

    @property
    def _phim(self) -> float:
        return _so_giay(self._brief.get("thoi_luong"))

    def _giay(self, b: str, v: Viec) -> tuple[float, float, float]:
        return self.ls.doan(*self._uoc(b, v))

    def _do(self, het: bool) -> None:
        ma = [f"{b}.{v.ma}" for b, v in self.ds]
        self.p = {}
        for m, (b, v) in zip(ma, self.ds):
            try:
                x = v.do(self.o)
            except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError):  # file đang ghi dở
                x = None
            self.p[m] = x if x is None else min(1.0, max(0.0, float(x)))
        cuoi, moi = ma[-1], []
        for i, (m, (b, v)) in enumerate(zip(ma, self.ds)):
            if m in self.xong:
                continue
            sau = [(b2, self.p[m2]) for m2, (b2, v2) in list(zip(ma, self.ds))[i + 1:] if self.p[m2] and m2 != "G1.quet"]
            qua = any(b2 != b or (v.mem and (x >= 1 or not self.p[m])) for b2, x in sau)
            if het or b in self._qua or m != cuoi and ((self.p[m] or 0) >= 1 or qua):
                moi.append((m, b, v))
        if moi:  # xong cùng lúc thì chia thời gian theo tỷ lệ ước lượng
            goc = [self._uoc(b, v) for _, b, v in moi]
            for (m, _, _), (khoa, g) in zip(moi, goc):
                if self.gom > 1 and m not in self.xong:
                    self.ls.ghi(khoa, self.gom * g / sum(x for _, x in goc), g)
                self.xong.add(m)
            self.gom = 0

    def _luu(self) -> None:
        try:
            ghi_json(self.da / F, {"tu": self.o.tu, "buoc": self.buoc, "xong": sorted(self.xong), "gom": round(self.gom, 1), "phan": round(self.phan, 4), "tong": round(self.tong, 4)})
        except OSError:
            pass

    def nhip(self, het: bool = False) -> None:
        with self._khoa:
            gio = time.time()
            self.gom += min(max(0, gio - self._luc), 5)  # máy ngủ hay đồng hồ nhảy thì không tính
            self._luc, so = gio, len(self.xong)
            self._do(het)
            self._anh = self._ve(het)
            if len(self.xong) != so or het:
                self._luu()

    def dung(self, xong: bool, bo: tuple = ()) -> None:
        """Hết lượt. Bị ngắt giữa chừng thì ghi lại để lần sau đếm tiếp. bo: bước không cần làm nữa, đừng tính giờ cho nó."""
        with self._khoa:
            self.ds = [x for x in self.ds if x[0] not in bo]
        self.nhip(xong)
        with self._khoa:
            self._luu()

    # --- Tính ---
    def _ve(self, het: bool) -> dict:
        viec, dau, tong, da_lam, it, nhieu, tre = [], True, 0, 0, 0, 0, False
        for b, v in self.ds:
            m = f"{b}.{v.ma}"
            g, a, c = self._giay(b, v)
            tong += g
            if m in self.xong:
                da_lam += g
                viec.append({"ma": m, "ten": v.ten, "buoc": TEN[b], "tt": "xong", "phan": 1})
                continue
            p = self.p.get(m)
            if dau:  # việc đang làm là việc đầu tiên chưa xong
                if v.may and p and p > .15 and self.gom > 3:  # máy đang chạy: tính từ tốc độ thật
                    con = self.gom * (1 - p) / p
                    a, c = con * .8, con * 1.25
                else:
                    tre = self.gom > c
                    a, c = max(a - self.gom, a * .05), max(c - self.gom, c * .05)
                p = min(MAX_AI, p if p else self.gom / g if g else 0)
            else:
                p = min(MAX_AI, p or 0)
                a, c = a * (1 - p), c * (1 - p)
            viec.append({"ma": m, "ten": v.ten, "buoc": TEN[b], "tt": "dang" if dau or p else "sap", "phan": round(p, 3)})
            dau, da_lam, it, nhieu = False, da_lam + g * p, it + a, nhieu + c
        self.phan = max(self.phan, 1 if het else min(.99, da_lam / tong if tong else 0))
        truoc, sau, (x, y) = self._ngoai()
        self.tong = max(self.tong, min(.99, (truoc + self.phan * tong) / (truoc + tong + sau)))
        return {"viec": viec, "phan": round(self.phan, 3), "tong": round(self.tong, 3), "con": [round(it), round(nhieu)], "con_ca_phim": [round(it + x), round(nhieu + y)] if sau else None,
                "tre": tre, "sua": self.sua, "dung_o": TEN[self._cot[-1]]}

    def _ngoai(self):
        """Thời gian ước lượng của các bước trước và sau lượt này."""
        bo = {"goi_y"} if self._co_nhac or "nghe" in self.buoc else set()
        if "G3" in self.buoc:
            bo |= {"goi_y", "nghe"}
        i, j = DAY.index(self._cot[0]), DAY.index(self._cot[-1])
        g = lambda ds: [self._giay(b, v) for a in ds if a not in bo for b in (a, *(SOAT if self._ky and a in ("G3", "G4") else ())) for v in VIEC[b]]
        truoc, sau = g(DAY[:i]), g(DAY[j + 1:])
        return sum(x[0] for x in truoc), sum(x[0] for x in sau), (sum(x[1] for x in sau), sum(x[2] for x in sau))

    def anh_chup(self) -> dict:
        return self._anh
