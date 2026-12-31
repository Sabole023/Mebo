"""Nối brief, trạng thái, source và Claude thành một vòng làm việc."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
import traceback
import uuid
from collections import deque
from datetime import date, datetime
from pathlib import Path
from typing import Callable

from . import brief as B
from . import bandung, bo_may, canh, canhphim, claude_code, ghichu, hanmuc, kho, khotang, kichban, locgiong, luu, macanh, nhac, nhom, phanloai, phong, phude, soat, source, tiendo, token_dem, trangthai
from .tep import doc_json, ghi_chu, ghi_json
from .trangthai import APP, GIAI_DOAN

CONG_CU = ("vedit.py", "vehinh.py", "hinhve.js", "hieuung.js", "chuve.js", "dohoa.js", "dohoarieng.js", "nhac.py", "tieng_noi.py", "kiem_kho_tang.py")
CHO, CHAT = f"{APP}/cho-gui.json", f"{APP}/chat-truoc"  # tin nằm chờ; dàn ý trước tin nhắn gần nhất
DAN_Y = ("Project/Docs/dan-y.md", "Project/Docs/kiem-source.md", canhphim.F)  # những gì tin nhắn ở Phân tích được phép sửa
DA_GUI = f"{APP}/ho-so-da-gui.json"  # hồ sơ AI đã biết, để lần sau chỉ gửi phần vừa sửa
NGHI_LAU = 55 * 60  # giây: bộ nhớ đệm của AI giữ một giờ
QUY_UOC = Path(__file__).parent.parent / "quy-uoc-app.md"
TEN = {"G0": "Brief", "G1": "Phân loại source", "G2": "Kiểm đủ cảnh", "G3": "Dựng", "G4": "Màu", "G5": "Xuất và QC"}
LOI = {
    "chua_dang_nhap": "Claude Code chưa đăng nhập. Mở Cài đặt để xem cách đăng nhập.",
    "het_han_muc": "Đã hết hạn mức gói Claude. Khi có lại, bấm Chạy tiếp; tiến độ và câu trả lời vẫn còn.",
    "bi_dung": "Đã tạm dừng.",
    "khong_mo_duoc": "Không mở được Claude Code. Kiểm tra trong Cài đặt.",
}


NGAN = {"bi_dung": "bạn đã dừng", "het_han_muc": "hết hạn mức", "chua_dang_nhap": "AI chưa đăng nhập"}  # vì sao không soát hay không sửa được
APP_TAT = "App đã tắt khi đang chạy. Bấm Chạy tiếp để làm nốt."
DUNG_SOURCE = "DỪNG: file source bị thay đổi trong lúc chạy: "


class LoiDieuPhoi(Exception):
    pass


class DangBan(LoiDieuPhoi):
    pass


def _bi_chan(k) -> str:
    return "; ".join(dict.fromkeys(str(next(iter((x.get("tool_input") or {}).values()), "") or x.get("tool_name"))[:200] for x in k.bi_tu_choi[-3:]))


def ma_kq(t: dict) -> str:
    """Tin nhắn thuộc về báo cáo nào của AI, để màn chat xếp đúng trước sau."""
    return hashlib.md5(json.dumps(t["ket_qua"], sort_keys=True).encode()).hexdigest()[:8]


class DieuPhoi:
    def __init__(self, cd: dict, khi_doi: Callable[[], None], tao_lenh=None, lich_su: Path | None = None, so_han: Path | None = None):
        self.cd, self._khi_doi, self.bm = cd, khi_doi, bo_may.chon(cd)
        self._tao_lenh, self._gia = tao_lenh or self.bm.lenh, tao_lenh is not None
        self._khoa = threading.Lock()
        self._luot = self._luong = self.dang_chay = None
        self.nhat_ky, self.han_muc = {}, {}
        self._td, self._ls, self._quet = None, tiendo.LichSu(lich_su), {}
        self._khoa_hs, self._khoa_quet, self._khoa_tin = threading.RLock(), threading.Lock(), threading.RLock()
        self._giu_cho = False
        self._sh, self._tu_tiep = hanmuc.SoHan(so_han), False  # _tu_tiep: app tự mở lượt sau, không phải người dùng bấm Chạy tiếp
        self._dang_nhan = None  # tin nhắn AI đang trả lời
        self._luong_han = None
        self._huy_soat, self._dang_tat = threading.Event(), False
        hoi_han = getattr(self.bm, "han_muc", None)  # Claude tự báo hạn mức trong lúc chạy, hãng khác thì phải hỏi
        self._hoi_han = (lambda: hoi_han(self.cd)) if hoi_han and not self._gia else None
        self.cong_cu = lambda b: {}  # api gắn vào: chỗ để Auto Editor và faster-whisper trên máy này

    # --- Tạo ---
    def tao(self, b: dict, nhap: bool = False) -> Path:
        """nhap: mới có tên, và kịch bản hoặc source; còn đang điền ở tab Kịch bản."""
        can = ("ten",) if kichban.co_kb(b.get("kb")) else ("ten", "source")
        if t := [k for k in B.thieu(b) if not nhap or k in can]:
            raise LoiDieuPhoi("Brief còn thiếu: " + ", ".join(t))
        if b.get("source"):
            self._kiem_source(b["source"])
        T, goc = source.nap(self.cd["skill"]), Path(self.cd["goc"])
        du_an = T.tao_cay(goc, T.ten_du_an(trangthai.so_tiep(goc, self.cd.get("ngoai", ())), b["ten"], b.get("to_chuc") or None, date.today()))
        docs = du_an / "Project/Docs"
        self._chep_cong_cu(du_an)
        self._ghi_ho_so(du_an, b)
        trangthai.ghi(du_an, {**trangthai.doc(du_an), "muc_duyet": b.get("muc_duyet") or 6, **({"trang_thai": "nhap"} if nhap else {})})
        if not self._gia and b.get("source"):
            self.quet_san(du_an, b["source"])
        return du_an

    def _kiem_source(self, src: list[str]) -> None:
        d = source.dem(src, Path(self.cd["goc"]))
        if d["khong_thay"]:
            raise LoiDieuPhoi("Không thấy source: " + ", ".join(d["khong_thay"]))
        if not d["so_file"]:
            raise LoiDieuPhoi("Source chưa có file nào")
        if d["anh"] == d["so_file"]:
            raise LoiDieuPhoi("Source chỉ có ảnh. Mebo chưa dùng được ảnh, hãy thêm video")

    def quet_san(self, du_an: Path, src: list[str]) -> None:
        """Máy quét source ngay, để AI vào là có sẵn ảnh và bảng. Chỉ đọc source; hỏng thì AI tự quét như cũ."""
        docs = Path(du_an) / "Project/Docs"
        try:
            p = subprocess.Popen([self.cd["python"], "-X", "utf8", str(docs / "vedit.py"), "scan", *src, str(docs / "scan"), "--fps", "30"], cwd=du_an,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=claude_code._AN)
            self._quet[Path(du_an)] = (p, nhom.ganh(p), list(src))
        except OSError:
            pass

    def _thoi_quet(self, du_an: Path) -> None:
        """Dừng lần quét của app trước khi di chuyển source, để không còn ai đang mở file."""
        if q := self._quet.pop(Path(du_an), None):
            p, h = q[:2]
            if p.poll() is None:
                nhom.tat(h)
                p.wait(10)
            nhom.dong(h)

    def cho_quet(self, du_an: Path, src: list[str], huy: threading.Event) -> None:
        """Có đủ ảnh và bảng của đúng source này rồi mới đi tiếp. Quét lại thứ đã quét thì xong ngay."""
        du_an = Path(du_an)
        if self._gia:
            return
        for _ in range(2):
            with self._khoa_quet:
                q = self._quet.get(du_an)
                if not q or q[2] != src or q[0].poll():
                    self._thoi_quet(du_an)
                    self.quet_san(du_an, src)
                    q = self._quet.get(du_an)
            if not q:
                return
            while q[0].poll() is None:
                if huy.wait(.2):
                    return
            if q[0].returncode == 0:
                return

    # --- Hồ sơ ở tab Kịch bản ---
    def _ghi_ho_so(self, du_an: Path, b: dict) -> None:
        if isinstance(b.get("kb"), dict):
            b["kb"], b["kich_ban"] = kichban.luu(du_an, b["kb"])
        ghi_chu(Path(du_an) / "Project/Docs/brief.md", B.ghi_md({"ten": Path(du_an).name, **b}))
        ghi_json(Path(du_an) / APP / "brief.json", b)

    def sua_duoc(self, du_an: Path, t: dict) -> bool:
        return phanloai.doi_duoc(t, self._dich(t["giai_doan"], t["muc_duyet"]), any((Path(du_an) / "Export/Preview").glob("*.mp4")))

    def sua_ho_so(self, du_an: Path, doi: dict) -> dict:
        """Chỉ nhận phần vừa đổi, nên thẻ AI đoán tới cùng lúc cũng không bị ghi đè."""
        t = trangthai.doc(du_an)
        if not self.sua_duoc(du_an, t):
            raise LoiDieuPhoi("Phim đã dựng nên hồ sơ chỉ để xem. Muốn sửa thì ghi chú trên bản dựng")
        hop_le = {k for _, ds in B.TRUONG for k, *_ in ds} | {"kb"}
        doi = {k: v for k, v in doi.items() if k in hop_le and k != "kich_ban"}
        with self._khoa_hs:
            b = self.brief(du_an)
            if t["trang_thai"] != "nhap" and "source" in doi and doi["source"] != b.get("source"):
                raise LoiDieuPhoi("Source đã chốt khi xác nhận. Muốn thêm file thì tạo dự án mới")
            if doi.get("source") is not None and not doi["source"] or "ten" in doi and "ten" in B.thieu({**b, **doi}):
                raise LoiDieuPhoi("Dự án cần có tên và source")
            b.update(doi)
            b["ai_the"] = [k for k in b.get("ai_the") or [] if k not in doi]
            self._ghi_ho_so(du_an, b)
            if "kb" in doi and t["trang_thai"] != "nhap":
                kichban.mo(du_an, b["kb"])
        if "muc_duyet" in doi and t["trang_thai"] == "nhap":
            trangthai.ghi(du_an, {**t, "muc_duyet": doi["muc_duyet"] or 6})
        return b

    def nhan_the(self, du_an: Path, the: dict) -> None:
        """Thẻ AI đoán: chỉ điền chỗ trống hoặc chỗ chính AI đã đoán trước đó."""
        with self._khoa_hs:
            b = self.brief(du_an)
            ai = set(b.get("ai_the") or [])
            for k, v in the.items():
                if k in ai or not b.get(k):
                    b[k] = v
                    ai.add(k)
            if not b.get("ty_le") and (tl := [c for c in phanloai.kho(du_an) if c["ti_le"]]):  # đọc được từ file thì điền sẵn
                doc = sum(c["giay"] for c in tl if c["ti_le"] < 1)
                b["ty_le"] = "9:16" if doc * 2 > sum(c["giay"] for c in tl) else "16:9"
                ai.add("ty_le")
            b["ai_the"] = sorted(ai)
            self._ghi_ho_so(du_an, b)

    def xac_nhan(self, du_an: Path) -> None:
        """Người dùng đã điền đủ và chốt: đó chính là cổng Brief, nên AI vào thẳng Phân loại."""
        t, b = trangthai.doc(du_an), self.brief(du_an)
        if t["trang_thai"] != "nhap":
            raise LoiDieuPhoi("Dự án này đã xác nhận rồi")
        if x := B.thieu_ho_so(b):
            raise LoiDieuPhoi("Còn phải chọn: " + ", ".join(x))
        self._kiem_source(b["source"])
        if not self._gia:  # source thêm sau khi tạo dự án thì tới đây mới quét
            with self._khoa_quet:
                q = self._quet.get(Path(du_an))
                if not q or q[2] != b["source"]:
                    self._thoi_quet(du_an)
                    self.quet_san(du_an, b["source"])
        kichban.mo(du_an, b.get("kb") or {})  # chưa bấm đọc kịch bản thì tới đây mới lấy chữ và hình ra cho AI
        t.update(giai_doan="G1", muc_duyet=b["muc_duyet"], trang_thai="moi")
        nhanh = " Kết quả AI nhẹ đọc nhanh ở Project/Docs/app/kich-ban.json, có thể nhầm: chỉ dùng để tham khảo." if (du_an / kichban.LUU).exists() else ""
        nhan = (self._mo_dau(t) + "Người dùng đã điền và xác nhận brief trong app, coi như đã duyệt cổng G0: không hỏi lại điều đã có trong brief. "
                "Làm phần chuẩn bị của Giai đoạn 0 (đọc file bắt buộc, ghi kho-tang-ap-dung.md, chạy kiem_kho_tang.py G0) mà không dừng lại." + nhanh + " " + self._giao(t))
        self._giao_moi(du_an, t, nhan)

    def chon_lai_duoc(self, du_an: Path, t: dict) -> bool:
        return t["trang_thai"] not in ("nhap", "dang_chay") and t["giai_doan"] <= "G2" and not any((Path(du_an) / "Export/Preview").glob("*.mp4"))

    def chon_lai_source(self, du_an: Path) -> None:
        """Đã xác nhận mà muốn đổi source: trả file về chỗ cũ, rồi dự án trở lại lúc đang soạn. Bài AI làm trên source cũ được cất riêng."""
        du_an = Path(du_an)
        with self._mot_minh():
            t = trangthai.doc(du_an)
            if not self.chon_lai_duoc(du_an, t):
                raise LoiDieuPhoi("Chỉ đổi được source khi AI đang nghỉ và phim chưa dựng. Phim đã dựng thì tạo dự án mới")
            self._thoi_quet(du_an)
            if any(Path(den).exists() for _, den in source._nhat_ky(du_an)):
                source.dua_ve(du_an, self.cd["skill"])
            macanh.ghi_chot(du_an, None)
            docs = du_an / "Project/Docs"
            cat = du_an / APP / f"truoc-doi-source-{datetime.now():%Y%m%d-%H%M%S}"
            for f in ("bang.csv", "dan-y.md", "cau-chuyen.md", "kiem-source.md", "app/cho-duyet.json", "app/tiep-noi.md", "app/canh-phim.json", "app/canh-phim-cu.json", "app/canh-kich-ban.json", "ban-quay.csv", "tieng-roi.csv", "app/ho-so-da-gui.json"):
                if (docs / f).exists():
                    cat.mkdir(exist_ok=True)
                    os.replace(docs / f, cat / Path(f).name)
            trangthai.ghi(du_an, {**trangthai.MOI, "muc_duyet": t["muc_duyet"], "trang_thai": "nhap"})
        self._khi_doi()

    def _phan_vua_sua(self, du_an: Path) -> str:
        f, b = Path(du_an) / DA_GUI, self.brief(du_an)
        try:
            cu = doc_json(f, None)
        except ValueError:
            cu = None
        if cu == b:
            return ""
        ghi_json(f, b)
        ke = B.khac(cu, b) if isinstance(cu, dict) else []
        return "Người dùng vừa sửa hồ sơ dự án, làm theo bản mới (brief.md đã cập nhật):\n" + "\n".join(ke) if ke else ""

    def _lay_han(self) -> None:
        try:
            if h := self._hoi_han():
                self.han_muc = h
                self._khi_doi()
        except Exception:  # không biết hạn mức thì chỉ mất con số
            traceback.print_exc()

    def xem_han(self) -> None:
        """Hỏi hạn mức ở nền, để không ai phải chờ."""
        if self._hoi_han and not (self._luong_han and self._luong_han.is_alive()):
            self._luong_han = threading.Thread(target=self._lay_han, daemon=True)
            self._luong_han.start()

    def ro_loi(self, k):
        """Hãng không báo mã lỗi rõ thì đoán từ câu báo và hạn mức còn lại."""
        self.han_muc = k.han_muc or self.han_muc
        if k.loi == "khac" and (doan := getattr(self.bm, "doan_loi", None)):
            if self._hoi_han:
                self._lay_han()
            k.loi = doan(k.van_ban, self.han_muc) or k.loi
        elif k.loi != "bi_dung":
            self.xem_han()
        return k

    # --- Báo trước tốn bao nhiêu ---
    def _khoa_han(self, cac: list[str]) -> str:
        return hanmuc.khoa(bo_may.ma(self.cd), self.bm.goi(self.cd), self.cd.get("che_do") or "tiet_kiem", cac)

    def _mo_do_han(self, du_an: Path, t: dict, cac: list[str], clip: int) -> dict | None:
        """Ghi mốc đầu để lúc tới cổng biết bước này tốn bao nhiêu. Sửa theo ghi chú thì việc nào cũng khác nên không đo."""
        if cu := t["do_han"]:
            return cu if self._tu_tiep else {**cu, "ngat": True}  # nghỉ giữa chừng: hạn mức có thể đã dùng vào việc khác
        if t["viec"].get("sua") or t["viec"].get("ghi_chu") or t["viec"].get("da_gui"):
            return None
        return {"khoa": self._khoa_han(cac), "clip": clip, "usd": token_dem.bang(du_an)["tong"]["usd"], "dau": hanmuc.con_hieu_luc(self.han_muc) if self._hoi_han else {}}

    def _chot_han(self, du_an: Path, t: dict) -> dict:
        d = t["do_han"]
        if not d or t["trang_thai"] not in ("cho_duyet", "xong"):
            return t

        def ghi():
            try:
                sau = (self._hoi_han() if self._hoi_han else self.han_muc) or {}
                self._sh.ghi(d["khoa"], d["clip"], {} if d.get("ngat") else d["dau"], sau, token_dem.bang(du_an)["tong"]["usd"] - d["usd"])
            except Exception:  # không đo được thì chỉ mất con số
                traceback.print_exc()
        if self._hoi_han:  # hỏi hãng mất vài giây, không bắt người dùng chờ
            threading.Thread(target=ghi, daemon=True).start()
        else:
            ghi()
        return {**t, "do_han": None}

    def uoc(self, du_an: Path, t: dict) -> dict | None:
        """Việc sắp làm từng tốn bao nhiêu: đang chờ duyệt thì tính bước sau, còn lại tính bước đang dở. None: không có bước nào nữa."""
        t = dict(t)
        if t["trang_thai"] == "nhap":  # xác nhận xong là vào thẳng Phân loại
            t.update(giai_doan="G1", muc_duyet=self.brief(du_an).get("muc_duyet") or 6)
        if t["trang_thai"] == "cho_duyet" and t["nhac"] not in ("goi_y", "nghe"):
            if t["giai_doan"] in ("G4", "G5"):  # sau màu là Xuất file, không gọi AI
                return None
            t["giai_doan"] = GIAI_DOAN[GIAI_DOAN.index(t["giai_doan"]) + 1]
            if t["nhac"] is None and self._dich(t["giai_doan"], t["muc_duyet"]) == "G3":
                t["nhac"] = "da_chon" if self.brief(du_an).get("nhac") == "khong" else "goi_y"
        elif t["trang_thai"] == "cho_duyet":
            t["nhac"] = "nghe" if t["nhac"] == "goi_y" else "da_chon"
        elif t["trang_thai"] not in ("nhap", "moi", "tam_dung", "loi"):
            return None
        cac = self._cac_buoc(t)[2]
        clip = len(source.cua_du_an(du_an, self.brief(du_an).get("source") or []))
        return {"cac": [x for x in cac if x not in tiendo.SOAT], "goi": self.bm.goi(self.cd), "so": self._sh.doan(self._khoa_han(cac), clip)}

    def _co_lai(self) -> str:
        het = max(self.han_muc.values(), key=lambda x: x.get("utilization") or 0, default={})
        try:
            luc = datetime.fromtimestamp(hanmuc.luc_nap(het)).astimezone()
        except (TypeError, ValueError, OSError):
            return ""
        return f" Có lại lúc {luc:%H:%M} ngày {luc.day}/{luc.month}."

    def loi_ai(self, k) -> str:
        chu = LOI.get(k.loi) or f"Claude Code báo lỗi: {k.van_ban[:500]}"
        if k.loi == "het_han_muc":
            chu += self._co_lai()
        return chu.replace(claude_code.TEN, self.bm.TEN).replace(claude_code.GOI, self.bm.GOI)

    def ghi_cong_cu(self, du_an: Path) -> None:
        """Cho tieng_noi.py biết Auto Editor và faster-whisper nằm đâu trên máy này."""
        if not all((Path(du_an) / "Project/Docs" / f).exists() for f in CONG_CU):  # dự án tạo từ bản trước
            self._chep_cong_cu(du_an)
        ghi_json(Path(du_an) / APP / "cong-cu.json", self.cong_cu(self.brief(du_an)))
        self.phong(du_an)
        if self.kho_rieng and trangthai.doc(du_an)["giai_doan"] >= "G2":
            kho.cho_ai(du_an, self.kho_rieng, self.hieu_ung.ds(du_an) if self.hieu_ung else [])
        if self.hieu_ung:
            self.hieu_ung.ghi_du_an(du_an)

    def phong(self, du_an: Path) -> list[dict]:
        ds = phong.tat_ca(self.cd["thu_vien"], bool(self.brief(du_an).get("thuong_mai")))
        phong.ghi(du_an, ds)
        return ds

    def _chep_cong_cu(self, du_an: Path) -> None:
        for f in CONG_CU:
            rieng = Path(self.cd["skill"]) / "scripts" / f
            shutil.copy2(rieng if rieng.is_file() else Path(__file__).parent.parent / "quy-trinh/skills/dung-video/scripts" / f, Path(du_an) / "Project/Docs" / f)

    def brief(self, du_an: Path) -> dict:
        return doc_json(Path(du_an) / APP / "brief.json", {})

    kho_rieng: Path | None = None  # ngăn Của tôi, api đặt; trống thì không đưa kho cho AI

    hieu_ung = None  # hocfx.Kho, api đặt

    # --- Lời giao việc ---
    def _dich(self, giai_doan: str, muc: int) -> str:
        # Xuất file là việc của người dùng và máy, AI dừng ở màu
        return giai_doan if muc == 6 else next((g for g in ("G1", "G3", "G4") if g >= giai_doan), giai_doan)

    def _cac_buoc(self, t: dict, sua: bool = False) -> tuple[str, bool, list[str]]:
        """Lượt này dừng ở đâu, có soát không, gồm những bước nào. Chỉ sửa vài ghi chú thì không soát, để đỡ chờ."""
        den = self._dich(t["giai_doan"], t["muc_duyet"])
        co = bo_may.soat(self.cd) and den in ("G3", "G4") and not sua and t["nhac"] not in ("goi_y", "nghe")
        return den, co, tiendo.cac_buoc(t, den, co)

    def _giao(self, t: dict) -> str:
        a, b = t["giai_doan"], self._dich(t["giai_doan"], t["muc_duyet"])
        if t["nhac"] in ("goi_y", "nghe"):
            dau = "" if a == b else f"Làm từ Giai đoạn {a[1]}, rồi "
            return f"{dau}{'l' if dau else 'L'}àm BƯỚC NHẠC: {t['nhac']} của Giai đoạn 3, theo mục Bước nhạc trong quy ước. Chưa dựng tinh. Ghi cho-duyet.json rồi dừng ở cổng {b}."
        viec = f"Làm Giai đoạn {a[1]}" if a == b else f"Làm từ Giai đoạn {a[1]} đến hết Giai đoạn {b[1]}"
        if b == "G4":
            viec += ". Đây là lượt cuối của bạn: soát chữ và khung hình cho xong, không xuất bản cuối, Mebo tự xuất. Rồi"
        return (f"{viec}, ghi cho-duyet.json rồi dừng ở cổng {b}. Câu hỏi hiện thành thẻ có hình, nên viết đúng mẫu mới trong quy ước dù lượt trước viết khác: "
                "`hoi` tối đa 8 chữ, mỗi `lua_chon` tối đa 4 chữ, lợi ích ghi ở `phu`, hình thật ghi ở `hinh`, lý do ghi ở `them`.")

    def _lan_dau(self, t: dict) -> str:
        return self._mo_dau(t) + self._giao(t)

    def _mo_dau(self, t: dict) -> str:
        muc = "đủ 6 chốt" if t["muc_duyet"] == 6 else "nhanh 3 chốt"
        return (self.bm.mo_dau(self.cd) + "Dự án này được giao từ app Mebo. "
                f"Thư viện dùng chung: {self.cd['thu_vien']}. Mức duyệt: {muc}. Brief: Project/Docs/brief.md. "
                "App đã chép sẵn vedit.py, nhac.py, tieng_noi.py và kiem_kho_tang.py vào Project/Docs, và đang quét source vào Project/Docs/scan: cứ chạy lệnh scan như quy trình, nó dùng lại kết quả đó. "
                f"Ổ dự án còn trống {shutil.disk_usage(self.cd['goc']).free // 10**9} GB. ")

    @staticmethod
    def _tiep_noi(du_an: Path) -> str:
        if (du_an / APP / "tiep-noi.md").exists():
            chat = "Người dùng có nhắn thêm trong Project/Docs/app/hoi-dap.json: xem các tin cuối. " if (du_an / APP / "hoi-dap.json").exists() else ""
            return "Đây là phiên mới, bạn không nhớ các giai đoạn trước. Đọc Project/Docs/app/tiep-noi.md trước, rồi mở file nào nó chỉ tới khi cần. " + chat
        return "Đây là phiên mới, bạn không nhớ các giai đoạn trước. Trong Project/Docs, đọc brief.md, chon-loc.md, dan-y.md nếu có. "

    def _nen_phien_moi(self, du_an: Path, t: dict) -> bool:
        """Cache hết hạn thì nối phiên dài đắt hơn mở phiên mới. Việc đang dở thì vẫn nối, vì phiên cũ nhớ đang làm tới đâu."""
        return (not t["viec"].get("da_gui") and t["phien_dai"] >= self.bm.PHIEN_LON and time.time() - t["phien_luc"] > NGHI_LAU
                and (du_an / APP / "tiep-noi.md").exists())

    def _huong_dan(self, du_an: Path, t: dict) -> str:
        """Phần quy trình và kho tàng lọc riêng cho phim này. Tính lại mỗi lần, vì kịch bản và hồ sơ có thể vừa đổi."""
        if not (gon := getattr(self.bm, "gon", None)) or not gon(self.cd):
            return ""
        gd = [g for g in GIAI_DOAN if t["giai_doan"] <= g <= self._dich(t["giai_doan"], t["muc_duyet"])]
        gd = ["G0", *gd] if gd[0] == "G1" else gd  # xác nhận hồ sơ xong là vào thẳng G1, phần chuẩn bị làm chung
        return khotang.ghep(self.cd["skill"], QUY_UOC, du_an, self.brief(du_an), gd, t["nhac"] in ("goi_y", "nghe")) + "\n\n# Việc được giao\n\n"

    def _loi_nhan(self, du_an: Path, t: dict, nhan: str, phien: str | None, cau_hoi: str | None) -> str:
        """Phiên nối tiếp thì gửi nguyên lời nhắn; phiên mới thì phải kể lại bối cảnh."""
        if cau_hoi is not None:
            return nhan if phien else self._tiep_noi(du_an) + nhan
        ngat = "Lượt trước bị ngắt giữa chừng. Kiểm tra những gì đã có trong dự án, đừng làm lại phần đã xong. "
        ngat = ngat if t["viec"].get("da_gui") else ""
        if phien:
            return ngat + nhan
        if nhan.startswith(self.bm.mo_dau(self.cd)):
            return nhan + (" " + ngat.strip() if ngat else "")
        return self._mo_dau(t) + ngat + self._tiep_noi(du_an) + "\n" + nhan

    # --- Hành động ---
    def chay(self, du_an: Path) -> None:
        t = trangthai.doc(du_an)
        if t["trang_thai"] == "nhap":
            raise LoiDieuPhoi("Điền xong tab Kịch bản và bấm Xác nhận trước")
        if t["trang_thai"] in ("cho_duyet", "xong"):
            raise LoiDieuPhoi("Dự án đang chờ bạn duyệt" if t["trang_thai"] == "cho_duyet" else "Dự án đã xong")
        if t["giai_doan"] == "G5":  # lượt xuất bằng AI của bản cũ bị dở
            return self._xong_ai(du_an, t)
        if (t["soat"] or {}).get("buoc") == "soat":
            return self._mo_soat(du_an, t)
        if not t["viec"]:
            nhan = self._lan_dau(t) if not t["session_id"] and t["giai_doan"] == "G0" else (
                "Tiếp tục việc đang làm dở. Kiểm tra những gì đã có trong dự án trước khi làm tiếp. " + self._giao(t))
            cu = tiendo.doc(du_an)  # lượt trước hỏng giữa chừng: đếm tiếp, không quay về 0
            con = {"tu": cu["tu"]} if t["trang_thai"] == "loi" and cu.get("buoc") == self._cac_buoc(t)[2] and cu.get("phan", 1) < 1 else {}
            t["viec"] = {"nhan": nhan, "ghi_chu": [], **con}
        self._mo(du_an, t, t["viec"]["nhan"])

    def tra_loi(self, du_an: Path, tra_loi: dict, them: str = "", duyet: bool = True) -> None:
        t = trangthai.doc(du_an)
        if t["trang_thai"] != "cho_duyet" and (duyet or t["trang_thai"] != "loi"):
            raise LoiDieuPhoi("Dự án không ở bước chờ duyệt")
        if t["trang_thai"] == "cho_duyet" and t["nhac"] in ("goi_y", "nghe"):
            raise LoiDieuPhoi("Chọn nhạc trước rồi mới dựng tiếp")
        g, hoi, them = t["giai_doan"], (t["ket_qua"] or {}).get("cau_hoi") or [], them.strip()
        if not duyet and not them and not tra_loi:
            raise LoiDieuPhoi("Ghi điều bạn muốn sửa trước khi gửi")
        if duyet and g == "G1" and not source.da_di_chuyen(du_an):
            raise LoiDieuPhoi("Cần duyệt di chuyển source trước")
        if duyet and g == "G5" and not trangthai.ban_cuoi(du_an):
            raise LoiDieuPhoi("Chưa có bản cuối trong Export/Final")
        pd = phude.doc(du_an) if g in ("G3", "G4") and self.brief(du_an).get("phu_de") not in (None, "khong") else None
        if duyet and pd and not pd["soat"]:
            raise LoiDieuPhoi("Soát phụ đề trước khi duyệt")
        if duyet and g == "G5" and not hoi and not them:
            trangthai.ghi(du_an, {**t, "trang_thai": "xong", "thong_bao": ""})
            for x in ("doan", "xem", "nhe"):  # đoạn dựng tạm và bản xem nhẹ của source; bản cuối đã chốt nên không cần nữa
                shutil.rmtree(du_an / APP / x, ignore_errors=True)
            self._khi_doi()
            return
        dong = [f"Người dùng đã duyệt cổng {g}." if duyet else f"Người dùng chưa duyệt cổng {g}, yêu cầu sửa."]
        dong += [f"- {h['hoi']} → {tra_loi[h['id']]}" for h in hoi if tra_loi.get(h["id"])]
        for h in hoi:
            if not tra_loi.get(h["id"]):  # nhắc lại đề xuất, vì phiên mới không nhớ
                dx = h.get("de_xuat")
                dong.append(f"- {h['hoi']} → chưa trả lời, " + ("bạn tự chọn" if dx is None else f"dùng đề xuất của bạn: {h['lua_chon'][dx]}"))
        if them:
            dong.append(f"Lời nhắn thêm: {them}")
        if duyet and g == "G1":
            dong.append("App đã di chuyển source vào Video raw; inventory.csv đã trỏ theo đường dẫn mới.")
        khac = [h for h in hoi if tra_loi.get(h["id"]) and (h.get("de_xuat") is None or tra_loi[h["id"]] != h["lua_chon"][h["de_xuat"]])]
        if duyet and g == "G4" and not them and not khac:  # chọn đúng điều AI đã làm thì không cần thêm lượt nào
            return self._xong_ai(du_an, t)
        doi_canh = g == "G2" and any((tra_loi or {}).values())
        if g == "G2" and (c := canhphim.loi_nhan(du_an)):
            dong.append(c + (" Câu trả lời ở trên làm thêm, bớt hay đổi chỗ cảnh thì câu trả lời thắng: sửa canh-phim.json và dan-y.md theo đó trước, rồi mới làm tiếp." if doi_canh else ""))
        if duyet and pd:
            dong.append("Người dùng đã soát phụ đề ở Project/Docs/phu-de.srt: dùng đúng chữ đó, đặt vào plan bằng tieng_noi.py gan, không chép lời lại.")
        if duyet and g < "G4":
            t["giai_doan"] = GIAI_DOAN[GIAI_DOAN.index(g) + 1]
            if t["nhac"] is None and self._dich(t["giai_doan"], t["muc_duyet"]) == "G3":
                self._vao_buoc_nhac(du_an, t)
                if t["nhac"] == "goi_y" and nhac.cac_file(du_an):
                    if g == "G2" and canhphim.tho(du_an):  # có nhạc, có danh sách phần: hỏi ngay, không cần gọi AI
                        with self._mot_minh():
                            trangthai.ghi(du_an, {**t, "trang_thai": "cho_duyet", "viec": None, "ket_qua": None, "thong_bao": "", "giu": {"nhan": "\n".join(dong), "doi_canh": doi_canh}})
                        return self._khi_doi()
                    dong.append("Người dùng đã có nhạc trong Sound/Music: ở bước goi_y chỉ viết cam-xuc.json, KHÔNG tìm bài, không viết goi-y.json.")
        dong.append(self._giao(t))
        self._giao_moi(du_an, t, "\n".join(dong), duyet_cuoi=duyet and g == "G5", sua=not duyet or g == "G4", doi_canh=doi_canh)

    def _xong_ai(self, du_an: Path, t: dict) -> None:
        """Hết phần việc của AI: dự án sang Xuất file. Mọi bản đã xuất giữ nguyên."""
        with self._mot_minh():
            trangthai.ghi(du_an, {**t, "giai_doan": "G5", "trang_thai": "xong", "viec": None, "soat": None, "thong_bao": ""})
        self._khi_doi()

    # --- Nhạc: hai lần dừng nằm trong G3 ---
    def _vao_buoc_nhac(self, du_an: Path, t: dict) -> None:
        """Có sẵn nhạc thì người dùng chọn bài cho từng phần, không tìm bài mới. Dự án thương mại phải xác nhận quyền trước, nên file trong brief chưa được chép."""
        b = self.brief(du_an)
        if b.get("nhac") == "khong":
            t["nhac"] = "da_chon"
            return
        if not b.get("thuong_mai") and (ds := nhac.trong_brief(b.get("nhac"))):
            nhac.them(du_an, ds)
        t["nhac"] = "goi_y"

    def _o_buoc_nhac(self, du_an: Path, *buoc: str) -> dict:
        t = trangthai.doc(du_an)
        if t["nhac"] not in buoc or t["trang_thai"] not in ("cho_duyet", "loi", "tam_dung"):
            raise LoiDieuPhoi("Dự án không ở bước chọn nhạc này")
        return t

    def dung_nhac(self, du_an: Path, files: list[str], gan: dict | None = None) -> None:
        t, co = self._o_buoc_nhac(du_an, "goi_y"), {x["file"] for x in nhac.cac_file(du_an)}
        ds = [f for f in dict.fromkeys(files) if f in co]
        if not ds or len(ds) != len(set(files)):
            raise LoiDieuPhoi("Chọn ít nhất một file nhạc đang có trong dự án")
        t["nhac"] = "nghe"
        quyen = "Dự án thương mại, người dùng đã xác nhận có quyền dùng các bài này. " if self.brief(du_an).get("thuong_mai") else ""
        self._giao_moi(du_an, t, f"Người dùng đã chọn {len(ds)} bài nhạc:\n" + nhac.gan(du_an, ds, gan or {}, canhphim.cac_phan(du_an)) + f"\n{quyen}Chỉ dùng những bài này. " + self._giao(t))

    def goi_y_lai(self, du_an: Path, them: str) -> None:
        t = self._o_buoc_nhac(du_an, "goi_y")
        self._giao_moi(du_an, t, "Người dùng muốn danh sách nhạc khác" + (f": {them.strip()}" if them.strip() else ".") +
                       "\nViết lại goi-y.json, không lặp bài đã gợi ý. Giữ cam-xuc.json nếu vẫn đúng. " + self._giao(t), sua=True)

    def chua_hop(self, du_an: Path, them: str = "") -> None:
        """Quay lại bước chọn nhạc. Không có lời nhắn thì không cần gọi AI."""
        t = {**self._o_buoc_nhac(du_an, "nghe"), "nhac": "goi_y"}
        if them.strip():
            return self._giao_moi(du_an, t, f"Người dùng nghe 3 phương án và chưa ưng: {them.strip()}\nGợi ý lại nhạc theo ý này, không lặp bài đã gợi ý. " + self._giao(t), sua=True)
        with self._mot_minh():
            trangthai.ghi(du_an, {**t, "trang_thai": "cho_duyet", "viec": None, "thong_bao": ""})
        self._khi_doi()

    def chon_phuong_an(self, du_an: Path, id: str) -> None:
        t = self._o_buoc_nhac(du_an, "nghe")
        a = next((x for x in nhac.doc(du_an)["phuong_an"] if x["id"] == id and x["video"]), None)
        if not a or t["trang_thai"] != "cho_duyet":
            raise LoiDieuPhoi("Không thấy phương án này")
        t.update(nhac="da_chon", session_id=None)  # dựng ở phiên mới: hàng chục kết quả tìm nhạc không cần theo cùng
        self._giao_moi(du_an, t, f"Người dùng đã nghe và chọn phương án nhạc {a['id']} ({a['ten']}) trong phuong-an.json. "
                       "Đặt nhạc theo phương án đó, chỉnh điểm cắt hình theo nhạc, chạy nhac.py soi và sửa lỗi nó báo. "
                       "Nếu dự án đã có bản dựng thì giữ những cảnh đã duyệt và ra phiên bản mới, không ghi đè. " + self._giao(t))

    def khong_nhac(self, du_an: Path) -> None:
        t = {**self._o_buoc_nhac(du_an, "goi_y"), "nhac": "da_chon", "session_id": None}
        self._giao_moi(du_an, t, "Người dùng chọn phim này không dùng nhạc, chỉ dùng tiếng thật. Nếu dự án đã có bản dựng thì ra phiên bản mới, không ghi đè. " + self._giao(t))

    def lam_lai_nhac(self, du_an: Path) -> None:
        t = trangthai.doc(du_an)
        if t["trang_thai"] not in ("cho_duyet", "xong") or t["giai_doan"] not in ("G3", "G4", "G5") or t["nhac"] in ("goi_y", "nghe"):
            raise LoiDieuPhoi("Chỉ làm lại nhạc được khi đã có bản dựng và AI không đang làm việc")
        with self._mot_minh():
            luu.luu(du_an, "Trước khi làm lại nhạc")
            self._chep_cong_cu(du_an)
        t.update(giai_doan="G3", nhac="goi_y")
        self._giao_moi(du_an, t, "Người dùng muốn làm lại phần nhạc của bản dựng đã có. Đọc plan mới nhất và Sound/Music để biết nhạc cũ. "
                       "App đã cập nhật vedit.py và nhac.py trong Project/Docs. " + self._giao(t))

    def gui_ghi_chu(self, du_an: Path, tra_loi: dict | None = None, them: str = "") -> None:
        t, ds = trangthai.doc(du_an), ghichu.chua_gui(du_an)
        if not ds and not them.strip():
            raise LoiDieuPhoi("Chưa có ghi chú nào để gửi")
        if t["trang_thai"] not in ("cho_duyet", "xong"):
            raise LoiDieuPhoi("Chờ Claude làm xong lượt này rồi gửi ghi chú")
        if t["nhac"] in ("goi_y", "nghe"):
            raise LoiDieuPhoi("Chọn nhạc trước, ghi chú vẫn được giữ")
        if t["giai_doan"] == "G5":  # sửa sau khi đã xong thì AI làm trên hình và màu, rồi người dùng xuất lại
            t["giai_doan"] = "G4"
        nhan = (("Người dùng xem bản xem thử và ghi chú theo mốc thời gian:\n" if ds else "Người dùng muốn sửa bản dựng mới nhất.") + ghichu.thanh_loi_nhan(ds, lambda v: canh.lop(du_an, p).get("V1", []) if (p := canh.plan_cua(du_an, v)) else []) +
                "".join(f"\n- {h['hoi']} → {tra_loi[h['id']]}" for h in (t["ket_qua"] or {}).get("cau_hoi") or [] if (tra_loi or {}).get(h["id"])) +
                (f"\nLời nhắn thêm: {them.strip()}" if them.strip() else "") +
                "\nSửa theo ghi chú, xuất phiên bản mới (không ghi đè bản cũ). " + self._giao(t))
        self._giao_moi(du_an, t, nhan, [g["id"] for g in ds], sua=True)

    # --- Chat ---
    def hoi(self, du_an: Path, chu: str) -> None:
        """AI đang làm phim này thì tin nằm chờ, xong lượt là gửi."""
        du_an, chu = Path(du_an), chu.strip()
        if not chu:
            raise LoiDieuPhoi("Tin nhắn đang trống")
        with self._khoa_tin:
            if self.dang_chay == du_an:
                ghi_json(du_an / CHO, [*self.tin_cho(du_an), {"id": uuid.uuid4().hex[:8], "chu": chu}])
                self._khi_doi()
                return
            self._gui_tin(du_an, [*[x["chu"] for x in self.tin_cho(du_an)], chu])

    def tin_cho(self, du_an: Path) -> list[dict]:
        try:
            return doc_json(Path(du_an) / CHO, [])
        except ValueError:
            return []

    def huy_tin(self, du_an: Path, id: str) -> None:
        with self._khoa_tin:
            ghi_json(Path(du_an) / CHO, [x for x in self.tin_cho(du_an) if x["id"] != id])
        self._khi_doi()

    def _gui_tin(self, du_an: Path, ds: list[str], dau: str = "") -> None:
        t, chu = trangthai.doc(du_an), "\n".join(ds)
        if not t["session_id"]:
            raise LoiDieuPhoi("Bắt đầu dựng trước rồi mới nhắn được")
        t["truoc"] = t["trang_thai"]
        sua = t["giai_doan"] == "G2" and t["trang_thai"] == "cho_duyet"
        if sua:
            nhan = ("TRẢ LỜI NHANH, ĐƯỢC SỬA DÀN Ý: người dùng nhắn trong tab Phân tích. Theo mục Chat trong quy ước: trả lời ngắn bằng tiếng Việt; họ muốn đổi phim thì sửa dan-y.md và canh-phim.json "
                    "cho khớp nhau, chỉ đổi đúng điều họ nói. Không làm giai đoạn mới, không đụng source, không ghi cho-duyet.json. " + canhphim.loi_nhan(du_an))
        else:
            nhan = "TRẢ LỜI NHANH: người dùng hỏi trong ô chat của app. Trả lời ngắn bằng tiếng Việt, không làm giai đoạn mới, không sửa file, không ghi cho-duyet.json."
        cu = self.tin_cho(du_an)
        if cu:  # dọn trước khi chạy: AI trả lời nhanh thì lượt sau có thể đọc file này ngay
            ghi_json(du_an / CHO, [])
        try:
            self._mo(du_an, t, f"{nhan}\n{dau}\n{chu}", chu, sua)
        except BaseException:
            if cu:
                ghi_json(du_an / CHO, cu)
            raise

    def sua_tin(self, du_an: Path, chu: str) -> None:
        """Tin vừa gửi được thay bằng tin mới: trả dàn ý về như trước tin cũ rồi nhắn lại."""
        du_an = Path(du_an)
        if not chu.strip():
            raise LoiDieuPhoi("Tin nhắn đang trống")
        if self.dang_chay == du_an:
            if self._dang_nhan is None:
                raise LoiDieuPhoi("AI đang làm việc. Nhắn tin mới, tin sẽ được gửi khi xong lượt")
            self._giu_cho = True
            try:
                self.tam_dung(du_an)
                self.cho()
            finally:
                self._giu_cho = False
        with self._khoa_tin:
            t, ds = trangthai.doc(du_an), self.hoi_dap(du_an)
            i = next((i for i in range(len(ds) - 1, -1, -1) if ds[i]["ai"] == "ban"), None)
            if i is None or ds[i].get("g") != t["giai_doan"]:
                raise LoiDieuPhoi("Tin này đã qua bước khác nên không sửa được nữa")
            cu, dau = ds[i], ""
            if not cu.get("hong"):
                tra = self._tra_dan_y(du_an) if cu.get("sua") else True
                dau = f"\nNgười dùng đã sửa tin nhắn trước, bỏ hẳn tin cũ «{cu['chu'][:500]}» và làm theo tin dưới đây. " + (
                    "App đã trả dàn ý và danh sách cảnh về như trước tin cũ, đọc lại file rồi hãy sửa.\n" if cu.get("sua") and tra else
                    "" if tra else "Danh sách cảnh đã được người dùng đổi tiếp sau đó: giữ phần họ đổi, chỉ gỡ phần làm theo tin cũ.\n")
            ghi_json(du_an / APP / "hoi-dap.json", ds[:i])  # trước khi gửi, kẻo cắt nhầm cả câu trả lời mới
            try:
                self._gui_tin(du_an, [chu.strip(), *[x["chu"] for x in self.tin_cho(du_an)]], dau)
            except BaseException:
                ghi_json(du_an / APP / "hoi-dap.json", ds)
                raise

    @staticmethod
    def _dau_dan_y(du_an: Path) -> dict:
        return {f: hashlib.md5(p.read_bytes()).hexdigest() if (p := du_an / f).is_file() else None for f in DAN_Y}

    def _tra_dan_y(self, du_an: Path) -> bool:
        """Trả lại dàn ý trước tin nhắn gần nhất. Ai đó đã sửa tiếp thì để yên."""
        try:
            if doc_json(du_an / CHAT / "sau.json", None) != self._dau_dan_y(du_an):
                return False
        except ValueError:
            return False
        self._chep_dan_y(du_an / CHAT, du_an)
        return True

    @staticmethod
    def _chep_dan_y(tu: Path, den: Path) -> None:
        for f in DAN_Y:
            if (tu / f).is_file():
                (den / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(tu / f, den / f)
            else:
                (den / f).unlink(missing_ok=True)

    def xep_canh(self, du_an: Path, thu_tu: list[str] | None) -> None:
        """thu_tu None: hoàn tác một bước."""
        t = trangthai.doc(du_an)
        if t["giai_doan"] != "G2" or t["trang_thai"] != "cho_duyet":
            raise LoiDieuPhoi("Chờ AI làm xong rồi xếp cảnh" if t["trang_thai"] == "dang_chay" else "Chỉ xếp cảnh ở bước Phân tích. Phim đã dựng thì ghi chú trên bản dựng")
        with self._mot_minh():
            canhphim.hoan_tac(du_an) if thu_tu is None else canhphim.xep(du_an, thu_tu)
        self._khi_doi()

    def hoi_dap(self, du_an: Path) -> list[dict]:
        return doc_json(Path(du_an) / APP / "hoi-dap.json", [])

    def duyet_source(self, du_an: Path, xac_nhan_chua_sao_luu: bool = False) -> int:
        t, b = trangthai.doc(du_an), self.brief(du_an)
        if t["giai_doan"] != "G1" or t["trang_thai"] != "cho_duyet":
            raise LoiDieuPhoi("Chỉ di chuyển source ở bước duyệt phân loại")
        if not b.get("da_sao_luu") and not xac_nhan_chua_sao_luu:
            raise LoiDieuPhoi("Source chưa có bản sao lưu. Cần xác nhận thêm trước khi di chuyển")
        with self._mot_minh():
            self._thoi_quet(du_an)
            phanloai.chot_ma(du_an)
            return source.di_chuyen(du_an, self.cd["skill"], b["source"])

    def dua_ve(self, du_an: Path) -> int:
        with self._mot_minh():
            n = source.dua_ve(du_an, self.cd["skill"])
            macanh.ghi_chot(du_an, None)
            return n

    def tam_dung(self, du_an: Path) -> None:
        if self._luot and self.dang_chay == Path(du_an):
            self._luot.dung()
        if self.dang_chay == Path(du_an):
            self._huy_soat.set()

    def tat(self) -> None:
        """App sắp đóng: dừng AI nhưng giữ chỗ đang làm, để lần sau bấm Chạy tiếp."""
        self._dang_tat = True
        if self.dang_chay:
            self.tam_dung(self.dang_chay)
            self.cho()

    def cho(self) -> None:
        while (l := self._luong) and l.is_alive():  # hết lượt này có thể tự mở lượt sau
            l.join()

    # --- Bên trong ---
    def _mot_minh(self):
        dp = self

        class K:
            def __enter__(self):
                if not dp._khoa.acquire(blocking=False):
                    raise DangBan(f"Đang làm việc với {dp.dang_chay.name if dp.dang_chay else 'file của dự án'}. Chờ xong hoặc tạm dừng trước")

            def __exit__(self, *a):
                dp._khoa.release()
        return K()

    def _giao_moi(self, du_an, t, nhan, ghi_chu_ids=(), duyet_cuoi=False, sua=False, doi_canh=False):
        if giu := t.pop("giu", None):  # câu trả lời lúc duyệt Phân tích, chưa kịp tới AI vì người dùng chọn nhạc trước
            nhan, doi_canh = f"{giu['nhan']}\n{nhan}", doi_canh or giu["doi_canh"]
        if "G3" in (t["giai_doan"], self._dich(t["giai_doan"], t["muc_duyet"])) and (loc := locgiong.loi_nhan(du_an)).strip() not in nhan:
            nhan += loc
        if (tay := bandung.loi_nhan(du_an)).strip() not in nhan:
            nhan += tay
        t["soat"], t["bao_sau"], t["do_han"] = None, "", None
        self._mo(du_an, {**t, "viec": {"nhan": nhan, "ghi_chu": list(ghi_chu_ids), "duyet_cuoi": duyet_cuoi, "sua": sua, **({"doi_canh": True} if doi_canh else {})}}, nhan)

    def tien_do(self, du_an: Path) -> dict | None:
        td = self._td
        return td.anh_chup() if td and self.dang_chay == Path(du_an) else None

    def _dem_tien_do(self, du_an: Path, t: dict, tu: float, cac: list[str], dang: str = "") -> tiendo.TienDo | None:
        ghi_chu(du_an / APP / "ban-cuoi.txt", self.cd.get("ban_cuoi") or "nhanh")  # vedit.py đọc file này khi xuất
        ghi_chu(du_an / APP / "che-do.txt", self.cd.get("che_do") or "tiet_kiem")  # và file này khi làm bảng hình
        b, den = self.brief(du_an), self._dich(t["giai_doan"], t["muc_duyet"])
        ai = f"{bo_may.ma(self.cd)} {self.bm.model(self.cd, t['giai_doan'], den) or ''}".strip()
        try:
            return tiendo.TienDo(du_an, cac, tu, self._ls, b, ai, self.cd.get("ban_cuoi") or "nhanh", bool((t["viec"] or {}).get("sua")), bool(b.get("nhac")), dang, bo_may.soat(self.cd))
        except Exception:
            traceback.print_exc()
            return None

    def _mo(self, du_an: Path, t: dict, nhan: str, cau_hoi: str | None = None, sua: bool = False) -> None:
        du_an = Path(du_an)
        khoa = self._mot_minh()
        khoa.__enter__()
        try:
            self.dang_chay, self._dang_nhan = du_an, cau_hoi
            phim = canhphim.tho(du_an)
            if sua:
                self._chep_dan_y(du_an, du_an / CHAT)
            truoc = source.dau_van_tay(source.cua_du_an(du_an, self.brief(du_an).get("source") or []))
            if cau_hoi is None:
                try:
                    if tu_chon := phanloai.ap(du_an):
                        nhan += "\n\n" + tu_chon
                    phanloai.ban_quay(du_an)
                    phanloai.tieng_roi(du_an)
                except OSError:
                    raise LoiDieuPhoi("Không ghi được lựa chọn của bạn vào bảng quét. Nếu đang mở inventory.csv trong Excel thì đóng lại rồi bấm lần nữa") from None
                if vua_sua := self._phan_vua_sua(du_an):
                    nhan += "\n\n" + vua_sua
                    t = {**t, "viec": {**t["viec"], "nhan": t["viec"]["nhan"] + "\n\n" + vua_sua}}
                b = self.brief(du_an)
                if b.get("phu_de") == "file" and not (du_an / phude.F).exists():
                    phude.nhan(du_an, b.get("file_phu_de") or "")
                self.ghi_cong_cu(du_an)
                f = du_an / APP / "cho-duyet.json"
                if f.exists():
                    os.replace(f, f.with_name(f"cho-duyet.{datetime.now():%Y%m%d-%H%M%S-%f}.json"))
            t = {**t, "trang_thai": "dang_chay", "luot_bat_dau": time.time(), "thong_bao": ""}
            if cau_hoi is None:
                den, co, cac = self._cac_buoc(t, bool(t["viec"].get("sua")))
                t["do_han"] = self._mo_do_han(du_an, t, cac, len(truoc))
                t["viec"] = {"tu": t["luot_bat_dau"], "den": den, "soat": co, "cac": cac, **t["viec"]}  # chạy tiếp sau khi ngắt thì vẫn tính từ lúc giao việc
            trangthai.ghi(du_an, t)
            self._td = self._dem_tien_do(du_an, t, t["viec"]["tu"], t["viec"]["cac"], "sua" if t["viec"].get("sua_soat") else "") if cau_hoi is None else None
            nk = self.nhat_ky.setdefault(du_an.name, deque(maxlen=300))

            self._luot, dem = self._mo_luot(du_an, t, nhan, cau_hoi, nk)
            self._luong = threading.Thread(target=self._theo_doi, args=(du_an, t, nhan, dem, truoc, cau_hoi, khoa, phim, sua), daemon=True)
            self._luong.start()
        except BaseException:
            self.dang_chay = self._luot = self._td = self._dang_nhan = None
            khoa.__exit__()
            raise
        self._khi_doi()

    def _mo_luot(self, du_an: Path, t: dict, nhan: str, cau_hoi: str | None, nk: deque):
        """Mỗi giai đoạn một phiên: ngữ cảnh ngắn thì rẻ, và cache cũng đã hết hạn sau khi chờ duyệt."""
        cung = t["phien_giai_doan"] == t["giai_doan"] and (t["phien_may"] or "claude") == bo_may.ma(self.cd)
        phien = t["session_id"] if cung else None
        if phien and cau_hoi is None and self._nen_phien_moi(du_an, t):
            phien = None
        model = phien and t["phien_model"] or self.bm.model(self.cd, t["giai_doan"], self._dich(t["giai_doan"], t["muc_duyet"]))
        muc = t["phien_muc"] if phien else getattr(self.bm, "muc", lambda cd: None)(self.cd)  # đổi giữa phiên thì mất phần đã nhớ sẵn
        loi = self._loi_nhan(du_an, t, nhan, phien, cau_hoi)
        if not phien and cau_hoi is None:
            loi = self._huong_dan(du_an, t) + loi
        dem = token_dem.Dem()
        dem.model = model

        def su_kien(d):
            dem.nhan(d)
            if cau_hoi is None and d.get("type") == "rate_limit_event" and t["do_han"] and not t["do_han"]["dau"]:
                t["do_han"]["dau"] = (d.get("rate_limit_info") or {}).get("unifiedWindows") or {}
            if self._td:
                self._td.su_kien(d)
            if cau_hoi is None and not t["viec"].get("da_gui") and d.get("session_id") and d.get("type") != "result":
                # ghi ngay, để app tắt đột ngột vẫn nối lại được phiên này
                t.update(session_id=d["session_id"], phien_giai_doan=t["giai_doan"], phien_model=model, phien_muc=muc, phien_may=bo_may.ma(self.cd),
                         viec={**t["viec"], "da_gui": True})
                trangthai.ghi(du_an, t)
            if chu := claude_code.mo_ta(d):
                nk.append(chu)
                self._khi_doi()
        self.bm.chuan_bi(self.cd, du_an, QUY_UOC)
        luot = claude_code.Luot(self._tao_lenh(self.cd, phien, QUY_UOC, model, **({"muc": muc} if muc else {})), du_an, loi, su_kien, self.bm.vao, self.bm.dich, bo_may.moi_truong(self.cd))
        luot.bat_dau()
        return luot, dem

    @staticmethod
    def _dem_nhip(td) -> Callable:
        """Cho đồng hồ tiến độ chạy ở nền. Trả về hàm để dừng nó."""
        het = threading.Event()

        def thu(viec):
            try:
                viec()
            except Exception:  # đếm sai thì mất con số, không được làm hỏng lượt chạy
                traceback.print_exc()

        def nhip():
            while not het.wait(1):
                thu(td.nhip)
        luong = threading.Thread(target=nhip, daemon=True)
        if td:
            luong.start()

        def dung(xong=None, bo=()):
            het.set()
            if td and xong is not None:
                luong.join(5)
                thu(lambda: td.dung(xong, bo))
        return dung

    def _theo_doi(self, du_an, t, nhan, dem, truoc, cau_hoi, khoa, phim, sua):
        dung_nhip, hong, tiep, viec = self._dem_nhip(self._td), True, False, t["viec"] or {}
        try:
            k = self._luot.cho()
            if k.loi == "mat_phien":
                t.update(session_id=None, phien_giai_doan=None)
                self._luot, dem = self._mo_luot(du_an, t, nhan, cau_hoi, self.nhat_ky[du_an.name])
                k = self._luot.cho()
            k = self.ro_loi(k)
            muc = "hoi" if cau_hoi is not None else t["giai_doan"]
            for _ in range(getattr(self.bm, "LAM_TIEP_KHI_CHAN", 0)):
                if k.loi or not k.bi_tu_choi or cau_hoi is not None or (du_an / APP / "cho-duyet.json").exists():
                    break
                token_dem.ghi(du_an, muc, k.session_id, dem.model, dem.tong())
                self._luot, dem = self._mo_luot(du_an, t, f"Bị chặn quyền: {_bi_chan(k)}. App không cấp thêm quyền này; đừng thử lại và đừng tìm cách "
                                                "khác để làm đúng việc bị chặn. Làm tiếp phần còn lại bằng công cụ và lệnh được phép. Việc nào thật sự "
                                                "cần quyền đó thì bỏ qua và ghi vào tom_tat. " + self._giao(t), None, self.nhat_ky[du_an.name])
                k = self.ro_loi(self._luot.cho())
            token_dem.ghi(du_an, muc, k.session_id, dem.model, dem.tong())
            hong = bool(k.loi)
            if k.session_id and k.session_id == t["session_id"]:
                t.update(phien_luc=time.time(), phien_dai=dem.ngu_canh() or t["phien_dai"])
            try:
                if sua and k.loi:  # trả lời dở: dàn ý sửa nửa chừng thì bỏ
                    self._chep_dan_y(du_an / CHAT, du_an)
                    phim_loi = ""
                else:
                    phim_loi = canhphim.sau_luot(du_an, phim, sua or cau_hoi is None and (t["giai_doan"] <= "G2" or bool(t["viec"].get("doi_canh"))))
                t = self._ket_thuc(du_an, t, truoc, cau_hoi, k, sua)
                bao = " ".join(x for x in (t["bao_sau"], phim_loi, self._bao_doi_model(dem)) if x)
                if cau_hoi is None:
                    t, tiep = self._sau_luot(du_an, t, viec, k)
                t["bao_sau"] = bao if tiep else ""
                if not t["thong_bao"] and not tiep:
                    t["thong_bao"] = bao
            except Exception as e:
                t = {**t, "trang_thai": "loi", "thong_bao": f"App gặp lỗi khi đọc kết quả: {e}"}
            dung_nhip(not tiep and t["trang_thai"] in ("cho_duyet", "xong") or t["giai_doan"] > viec.get("den", "G5"))
            t["thong_bao"] = t["thong_bao"].replace(claude_code.TEN, self.bm.TEN).replace(claude_code.GOI, self.bm.GOI)
            if cau_hoi is None and not tiep:
                t = self._chot_han(du_an, t)
            trangthai.ghi(du_an, {**t, "truoc": None})
        finally:
            dung_nhip()
            self._het_luot(du_an, t, khoa, hong, tiep)

    def _het_luot(self, du_an: Path, t: dict, khoa, hong: bool, tiep: bool) -> None:
        with self._khoa_tin:
            self.dang_chay = self._luot = self._td = self._dang_nhan = None
            khoa.__exit__()
            if tiep and not self._dang_tat:
                self._tu_tiep = True
                try:
                    return self.chay(du_an)  # tin nhắn đang chờ thì vẫn chờ
                except Exception:  # dự án đang ở trạng thái tạm dừng, người dùng bấm Chạy tiếp được
                    traceback.print_exc()
                finally:
                    self._tu_tiep = False
            elif not hong and not self._giu_cho and t["trang_thai"] in ("cho_duyet", "xong") and (cho := self.tin_cho(du_an)):
                try:
                    self._gui_tin(du_an, [x["chu"] for x in cho])
                except Exception:  # tin vẫn nằm chờ, người dùng thấy và gửi lại được
                    traceback.print_exc()
        self._khi_doi()

    # --- Soát phim: dựng xong thì một AI khác xem, rồi AI dựng sửa đúng một vòng ---
    def _sau_luot(self, du_an: Path, t: dict, viec: dict, k) -> tuple[dict, bool]:
        """Hết một lượt của AI dựng. Trả thêm: có tự chạy tiếp không."""
        if viec.get("sua_soat"):
            return self._sau_sua(du_an, t, viec, k)
        if t["trang_thai"] != "cho_duyet":
            return t, False
        if viec.get("soat") and t["giai_doan"] in ("G3", "G4"):
            return {**t, "trang_thai": "tam_dung", "thong_bao": APP_TAT, "soat": {"buoc": "soat", "tu": viec["tu"], "cac": viec["cac"], "loi": [], "chua": ""}}, True
        return t, False

    @staticmethod
    def _cho_duyet(t: dict) -> dict:
        return {**t, "trang_thai": "cho_duyet", "viec": None, "thong_bao": ""}

    def _mo_soat(self, du_an: Path, t: dict) -> None:
        du_an, khoa = Path(du_an), self._mot_minh()
        khoa.__enter__()
        try:
            self.dang_chay, self._luot = du_an, None
            self._huy_soat.clear()
            t = {**t, "trang_thai": "dang_chay", "luot_bat_dau": time.time(), "thong_bao": ""}
            trangthai.ghi(du_an, t)
            self._td = self._dem_tien_do(du_an, t, t["soat"]["tu"], t["soat"]["cac"], "soat")
            self.nhat_ky.setdefault(du_an.name, deque(maxlen=300)).append("Soát phim: đo bản dựng")
            self._luong = threading.Thread(target=self._soat, args=(du_an, t, khoa), daemon=True)
            self._luong.start()
        except BaseException:
            self.dang_chay = self._td = None
            khoa.__exit__()
            raise
        self._khi_doi()

    def _goi_soat(self, du_an: Path, t: dict) -> tuple[list[dict], str, str, str, str]:
        """(lỗi, bản đã soát, vì sao chưa soát được, lý do phải nghỉ, báo đổi model)."""
        d, dem = soat.chuan_bi(du_an, self.brief(du_an), t["giai_doan"], self._huy_soat.is_set), token_dem.Dem()
        nk = self.nhat_ky[du_an.name]

        def su_kien(x):
            dem.nhan(x)
            if chu := claude_code.mo_ta(x) if x.get("type") == "assistant" and not any(c.get("type") == "text" for c in (x.get("message") or {}).get("content") or []) else None:
                nk.append(f"Soát phim: {chu}")
                self._khi_doi()
        dem.model = self.bm.model_soat(self.cd)
        lenh = self._tao_lenh(self.cd, None, None, "soat") if self._gia else self.bm.lenh_soat(self.cd)
        luot = claude_code.Luot(lenh, d["thu"], getattr(self.bm, "DAU_NHE", "") + d["nhan"], su_kien, self.bm.vao, self.bm.dich, bo_may.moi_truong(self.cd))
        self._luot = luot
        luot.bat_dau()
        if self._huy_soat.is_set():
            luot.dung()
        k = self.ro_loi(luot.cho())
        token_dem.ghi(du_an, "soat", k.session_id, dem.model, dem.tong())
        if k.loi:
            return [], d["video"], NGAN.get(k.loi, "AI soát báo lỗi"), self.loi_ai(k) if k.loi in NGAN else "", ""
        return soat.kiem(k.van_ban, d["dai"], d["giu"]), d["video"], "", "", self._bao_doi_model(dem)

    def _soat(self, du_an: Path, t: dict, khoa) -> None:
        dung_nhip, tiep, s = self._dem_nhip(self._td), False, t["soat"]
        try:
            loi, video, chua, bao = [], "", "", ""
            try:
                loi, video, chua, _, bao = self._goi_soat(du_an, t)
            except soat.LoiSoat as e:
                chua = str(e)
            except Exception:  # soát hỏng thì người dùng vẫn phải nhận được bản đã dựng
                traceback.print_exc()
                chua = "Mebo gặp lỗi khi soát"
            if self._huy_soat.is_set():
                chua = NGAN["bi_dung"]
            t = {**t, "bao_sau": " ".join(x for x in (t["bao_sau"], bao) if x)}
            nang = any(x["muc"] == "phai_sua" for x in loi)
            if self._dang_tat and chua:
                t = {**t, "trang_thai": "tam_dung", "thong_bao": APP_TAT}
            elif nang and not chua:
                try:
                    soat.cat_giu(du_an)
                    nhan = soat.loi_nhan_sua(video, loi) + self._giao(t) + bandung.loi_nhan(du_an)
                    t = {**t, "trang_thai": "tam_dung", "thong_bao": APP_TAT, "soat": {**s, "buoc": "sua", "loi": loi, "da_mat": self._mat(du_an)},
                         "viec": {"nhan": nhan, "ghi_chu": [], "tu": s["tu"], "cac": s["cac"], "den": t["giai_doan"], "soat": False, "sua_soat": True, "kq": t["ket_qua"]}}
                    tiep = True
                except OSError:  # không giữ được bản đầu thì không sửa
                    traceback.print_exc()
                    chua, nang = "không chép được bản đầu nên chưa sửa", False
            if not tiep and t["trang_thai"] == "dang_chay":
                xong = {"buoc": "xong", "chua": chua, "loi": [{**x, "tt": "chua_sua" if x["muc"] == "phai_sua" else "nen_xem"} for x in loi]}
                t = self._cho_duyet({**t, "soat": xong})
                t["thong_bao"], t["bao_sau"] = t["bao_sau"], ""
            dung_nhip(t["soat"]["buoc"] == "xong", ("sua",) if t["soat"]["buoc"] == "xong" else ())
            t["thong_bao"] = t["thong_bao"].replace(claude_code.TEN, self.bm.TEN).replace(claude_code.GOI, self.bm.GOI)
            if not tiep:
                t = self._chot_han(du_an, t)
            trangthai.ghi(du_an, t)
        finally:
            dung_nhip()
            self._het_luot(du_an, t, khoa, bool(t["soat"].get("chua")), tiep)

    @staticmethod
    def _mat(du_an: Path) -> list[str]:
        """Những đoạn người dùng tự chỉnh mà bản mới nhất không còn giữ."""
        return bandung.mat(du_an, p) if (v := soat.ban_moi(du_an)) and (p := canh.plan_cua(du_an, v)) else []

    def _sau_sua(self, du_an: Path, t: dict, viec: dict, k) -> tuple[dict, bool]:
        """Sửa xong thì nhận bản mới. Sửa dở, hoặc đụng vào chỗ người dùng đã chỉnh, thì trả bản đầu."""
        s = t["soat"]
        if t["thong_bao"].startswith(DUNG_SOURCE):
            return {**t, "soat": {"buoc": "xong", "chua": "", "loi": []}}, False
        if self._dang_tat and k.loi == "bi_dung":
            return {**t, "thong_bao": APP_TAT}, False
        chua = ""
        if t["trang_thai"] != "cho_duyet":
            chua = f"chưa sửa được vì {NGAN.get(k.loi, 'AI báo lỗi')}"
        elif set(self._mat(du_an)) - set(s.get("da_mat") or []):
            chua = "bản sửa đụng vào đoạn bạn đã tự chỉnh, nên Mebo giữ bản đầu"
        if chua:
            soat.tra_lai(du_an)  # phiên cũ tưởng đã sửa xong, nên lần sau mở phiên mới
            t = {**t, "ket_qua": viec["kq"], "phien_giai_doan": None, "thong_bao": ""}
            loi = [{**x, "tt": "chua_sua" if x["muc"] == "phai_sua" else "nen_xem"} for x in s["loi"]]
        else:
            loi = soat.ket_sua(du_an, s["loi"], soat.co_ban_moi(du_an))
        return self._cho_duyet({**t, "soat": {"buoc": "xong", "chua": chua, "loi": loi}}), False

    @staticmethod
    def _bao_doi_model(dem) -> str:
        ten = lambda m: next((x for x in ("Opus", "Sonnet", "Haiku", "Fable") if x.lower() in m), m)
        return f"Claude đã tự đổi từ {ten(dem.model)} sang {ten(m)} giữa chừng, nên kết quả có thể kém hơn." if (m := dem.doi_model()) else ""

    def _ket_thuc(self, du_an, t, truoc, cau_hoi, k, sua=False) -> dict:
        doi = source.khac(truoc, source.dau_van_tay([Path(f) for f in truoc]))
        if doi:
            return {**t, "trang_thai": "loi", "thong_bao":
                    DUNG_SOURCE + ", ".join(Path(f).name for f in doi[:5])}
        loi = self.loi_ai(k) if k.loi else ""
        if cau_hoi is not None:
            ma = {"g": t["giai_doan"], "kq": ma_kq(t)}
            tin = {"ai": "ban", "chu": cau_hoi, "sua": sua, **ma}
            if sua and not k.loi:
                ghi_json(du_an / CHAT / "sau.json", self._dau_dan_y(du_an))
            if k.loi:
                tin["hong"] = self.loi_ai(k)
            ghi_json(du_an / APP / "hoi-dap.json", [*self.hoi_dap(du_an), tin, *([] if k.loi else [{"ai": "claude", "chu": re.sub(r"\[([^\]\n]+)\]\(file:[^)\n]*\)", r"\1", k.van_ban).strip(), **ma}])])
            return {**t, "trang_thai": t["truoc"], "thong_bao": "" if k.loi == "bi_dung" else loi}
        if k.loi:
            return {**t, "trang_thai": "tam_dung", "thong_bao": loi}
        try:
            kq = trangthai.doc_cho_duyet(du_an, t["luot_bat_dau"])
        except trangthai.KetQuaLoi as e:
            return {**t, "trang_thai": "loi", "viec": None, "thong_bao": f"Claude dừng mà chưa gửi kết quả: {e}. {f'Bị chặn quyền: {_bi_chan(k)}. ' if k.bi_tu_choi else ''}Bấm Chạy tiếp để thử lại."}
        if not t["giai_doan"] <= kq["cong"] <= (t["viec"].get("den") or self._dich(t["giai_doan"], t["muc_duyet"])):
            return {**t, "trang_thai": "loi", "viec": None, "thong_bao": f"Claude gửi kết quả sai giai đoạn ({kq['cong']})."}
        if t["nhac"] in ("goi_y", "nghe") and kq["trang_thai"] != "loi":
            try:
                nhac.giai_link(du_an)
                nhac.kiem(du_an, t["nhac"], bool(self.brief(du_an).get("thuong_mai")))
            except nhac.LoiNhac as e:
                return {**t, "trang_thai": "loi", "viec": None, "thong_bao": f"Phần nhạc chưa xong: {e}. Bấm Chạy tiếp để làm nốt."}
            if t["nhac"] == "goi_y":
                ghi_json(du_an / nhac.THU_MUC / "link-hong.json", sorted(nhac.kiem_link([b["link"] for b in nhac.doc(du_an)["goi_y"]])))
        ghichu.danh_dau(du_an, t["viec"]["ghi_chu"])
        if kq["trang_thai"] == "xong" and not t["viec"].get("duyet_cuoi"):
            kq["trang_thai"] = "cho_duyet"  # chỉ người dùng mới kết thúc được dự án
        return {**t, "giai_doan": kq["cong"], "phien_giai_doan": kq["cong"], "ket_qua": kq, "viec": None, "trang_thai": kq["trang_thai"],
                "thong_bao": kq["tom_tat"] if kq["trang_thai"] == "loi" else ""}
