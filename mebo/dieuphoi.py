"""Nối brief, trạng thái, source và Claude thành một vòng làm việc."""
import os
import shutil
import subprocess
import threading
import time
import traceback
from collections import deque
from datetime import date, datetime
from pathlib import Path
from typing import Callable

from . import brief as B
from . import bo_may, claude_code, ghichu, luu, nhac, nhom, phanloai, source, tiendo, token_dem, trangthai
from .tep import doc_json, ghi_chu, ghi_json
from .trangthai import APP, GIAI_DOAN

CONG_CU = ("vedit.py", "nhac.py", "kiem_kho_tang.py")
QUY_UOC = Path(__file__).parent.parent / "quy-uoc-app.md"
TEN = {"G0": "Brief", "G1": "Phân loại source", "G2": "Kiểm đủ cảnh", "G3": "Dựng", "G4": "Màu", "G5": "Xuất và QC"}
LOI = {
    "chua_dang_nhap": "Claude Code chưa đăng nhập. Mở Cài đặt để xem cách đăng nhập.",
    "het_han_muc": "Đã hết hạn mức gói Claude. Khi có lại, bấm Chạy tiếp; tiến độ và câu trả lời vẫn còn.",
    "bi_dung": "Đã tạm dừng.",
    "khong_mo_duoc": "Không mở được Claude Code. Kiểm tra trong Cài đặt.",
}


class LoiDieuPhoi(Exception):
    pass


class DangBan(LoiDieuPhoi):
    pass


def _bi_chan(k) -> str:
    return "; ".join(dict.fromkeys(str(next(iter((x.get("tool_input") or {}).values()), "") or x.get("tool_name"))[:200] for x in k.bi_tu_choi[-3:]))


class DieuPhoi:
    def __init__(self, cd: dict, khi_doi: Callable[[], None], tao_lenh=None, lich_su: Path | None = None):
        self.cd, self._khi_doi, self.bm = cd, khi_doi, bo_may.chon(cd)
        self._tao_lenh, self._gia = tao_lenh or self.bm.lenh, tao_lenh is not None
        self._khoa = threading.Lock()
        self._luot = self._luong = self.dang_chay = None
        self.nhat_ky, self.han_muc = {}, {}
        self._td, self._ls, self._quet = None, tiendo.LichSu(lich_su), {}

    # --- Tạo ---
    def tao(self, b: dict) -> Path:
        if t := B.thieu(b):
            raise LoiDieuPhoi("Brief còn thiếu: " + ", ".join(t))
        d = source.dem(b["source"], Path(self.cd["goc"]))
        if d["khong_thay"]:
            raise LoiDieuPhoi("Không thấy source: " + ", ".join(d["khong_thay"]))
        if not d["so_file"]:
            raise LoiDieuPhoi("Source chưa có file nào")
        T, goc = source.nap(self.cd["skill"]), Path(self.cd["goc"])
        du_an = T.tao_cay(goc, T.ten_du_an(trangthai.so_tiep(goc, self.cd.get("ngoai", ())), b["ten"], b.get("to_chuc") or None, date.today()))
        docs = du_an / "Project/Docs"
        self._chep_cong_cu(du_an)
        ghi_chu(docs / "brief.md", B.ghi_md(b))
        ghi_json(du_an / APP / "brief.json", b)
        trangthai.ghi(du_an, {**trangthai.doc(du_an), "muc_duyet": b["muc_duyet"]})
        if not self._gia:
            self.quet_san(du_an, b["source"])
        return du_an

    def quet_san(self, du_an: Path, src: list[str]) -> None:
        """Máy quét source ngay, để AI vào là có sẵn ảnh và bảng. Chỉ đọc source; hỏng thì AI tự quét như cũ."""
        docs = Path(du_an) / "Project/Docs"
        try:
            p = subprocess.Popen([self.cd["python"], "-X", "utf8", str(docs / "vedit.py"), "scan", *src, str(docs / "scan"), "--fps", "30"], cwd=du_an,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=claude_code._AN)
            self._quet[Path(du_an)] = (p, nhom.ganh(p))
        except OSError:
            pass

    def _thoi_quet(self, du_an: Path) -> None:
        """Dừng lần quét của app trước khi di chuyển source, để không còn ai đang mở file."""
        if q := self._quet.pop(Path(du_an), None):
            p, h = q
            if p.poll() is None:
                nhom.tat(h)
                p.wait(10)
            nhom.dong(h)

    def _chep_cong_cu(self, du_an: Path) -> None:
        for f in CONG_CU:
            shutil.copy2(Path(self.cd["skill"]) / "scripts" / f, Path(du_an) / "Project/Docs" / f)

    def brief(self, du_an: Path) -> dict:
        return doc_json(Path(du_an) / APP / "brief.json", {})

    # --- Lời giao việc ---
    @staticmethod
    def _dich(giai_doan: str, muc: int) -> str:
        return giai_doan if muc == 6 else next(g for g in ("G1", "G3", "G5") if g >= giai_doan)

    def _giao(self, t: dict) -> str:
        a, b = t["giai_doan"], self._dich(t["giai_doan"], t["muc_duyet"])
        if t["nhac"] in ("goi_y", "nghe"):
            dau = "" if a == b else f"Làm từ Giai đoạn {a[1]}, rồi "
            return f"{dau}{'l' if dau else 'L'}àm BƯỚC NHẠC: {t['nhac']} của Giai đoạn 3, theo mục Bước nhạc trong quy ước. Chưa dựng tinh. Ghi cho-duyet.json rồi dừng ở cổng {b}."
        viec = f"Làm Giai đoạn {a[1]}" if a == b else f"Làm từ Giai đoạn {a[1]} đến hết Giai đoạn {b[1]}"
        return (f"{viec}, ghi cho-duyet.json rồi dừng ở cổng {b}. Câu hỏi hiện thành thẻ có hình, nên viết đúng mẫu mới trong quy ước dù lượt trước viết khác: "
                "`hoi` tối đa 8 chữ, mỗi `lua_chon` tối đa 4 chữ, lợi ích ghi ở `phu`, hình thật ghi ở `hinh`, lý do ghi ở `them`.")

    def _lan_dau(self, t: dict) -> str:
        return self._mo_dau(t) + self._giao(t)

    def _mo_dau(self, t: dict) -> str:
        muc = "đủ 6 chốt" if t["muc_duyet"] == 6 else "nhanh 3 chốt"
        return (self.bm.mo_dau(self.cd) + "Dự án này được giao từ app Mebo. "
                f"Thư viện dùng chung: {self.cd['thu_vien']}. Mức duyệt: {muc}. Brief: Project/Docs/brief.md. "
                "App đã chép sẵn vedit.py, nhac.py và kiem_kho_tang.py vào Project/Docs, và đang quét source vào Project/Docs/scan: cứ chạy lệnh scan như quy trình, nó dùng lại kết quả đó. "
                f"Ổ dự án còn trống {shutil.disk_usage(self.cd['goc']).free // 10**9} GB. ")

    @staticmethod
    def _tiep_noi(du_an: Path) -> str:
        if (du_an / APP / "tiep-noi.md").exists():
            return "Đây là phiên mới, bạn không nhớ các giai đoạn trước. Đọc Project/Docs/app/tiep-noi.md trước, rồi mở file nào nó chỉ tới khi cần. "
        return "Đây là phiên mới, bạn không nhớ các giai đoạn trước. Trong Project/Docs, đọc brief.md, chon-loc.md, dan-y.md nếu có. "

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
        if t["trang_thai"] in ("cho_duyet", "xong"):
            raise LoiDieuPhoi("Dự án đang chờ bạn duyệt" if t["trang_thai"] == "cho_duyet" else "Dự án đã xong")
        if not t["viec"]:
            nhan = self._lan_dau(t) if not t["session_id"] and t["giai_doan"] == "G0" else (
                "Tiếp tục việc đang làm dở. Kiểm tra những gì đã có trong dự án trước khi làm tiếp. " + self._giao(t))
            cu = tiendo.doc(du_an)  # lượt trước hỏng giữa chừng: đếm tiếp, không quay về 0
            con = {"tu": cu["tu"]} if t["trang_thai"] == "loi" and cu.get("buoc") == tiendo.cac_buoc(t, self._dich(t["giai_doan"], t["muc_duyet"])) and cu.get("phan", 1) < 1 else {}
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
        if duyet and g == "G5" and not hoi and not them:
            trangthai.ghi(du_an, {**t, "trang_thai": "xong", "thong_bao": ""})
            for x in ("doan", "xem"):  # đoạn dựng tạm và bản xem nhẹ của source; bản cuối đã chốt nên không cần nữa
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
        if duyet and g != "G5":
            t["giai_doan"] = GIAI_DOAN[GIAI_DOAN.index(g) + 1]
            if t["nhac"] is None and self._dich(t["giai_doan"], t["muc_duyet"]) == "G3":
                self._vao_buoc_nhac(du_an, t)
        dong.append(self._giao(t))
        self._giao_moi(du_an, t, "\n".join(dong), duyet_cuoi=duyet and g == "G5", sua=not duyet)

    # --- Nhạc: hai lần dừng nằm trong G3 ---
    def _vao_buoc_nhac(self, du_an: Path, t: dict) -> None:
        """Có sẵn nhạc thì nghe thử luôn. Dự án thương mại phải xác nhận quyền trước, nên file trong brief chưa được chép."""
        b = self.brief(du_an)
        if not b.get("thuong_mai") and (ds := nhac.trong_brief(b.get("nhac"))):
            nhac.them(du_an, ds)
        t["nhac"] = "nghe" if nhac.cac_file(du_an) else "goi_y"

    def _o_buoc_nhac(self, du_an: Path, *buoc: str) -> dict:
        t = trangthai.doc(du_an)
        if t["nhac"] not in buoc or t["trang_thai"] not in ("cho_duyet", "loi", "tam_dung"):
            raise LoiDieuPhoi("Dự án không ở bước chọn nhạc này")
        return t

    def dung_nhac(self, du_an: Path, files: list[str]) -> None:
        t, co = self._o_buoc_nhac(du_an, "goi_y"), {x["file"] for x in nhac.cac_file(du_an)}
        ds = [f for f in dict.fromkeys(files) if f in co]
        if not ds or len(ds) != len(set(files)):
            raise LoiDieuPhoi("Chọn ít nhất một file nhạc đang có trong dự án")
        t["nhac"] = "nghe"
        quyen = "Dự án thương mại, người dùng đã xác nhận có quyền dùng các bài này. " if self.brief(du_an).get("thuong_mai") else ""
        self._giao_moi(du_an, t, f"Người dùng đã chọn {len(ds)} bài nhạc:\n" + "\n".join(f"- {f}" for f in ds) + f"\n{quyen}Chỉ dùng những bài này. " + self._giao(t))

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
        t["nhac"] = "da_chon"
        self._giao_moi(du_an, t, f"Người dùng đã nghe và chọn phương án nhạc {a['id']} ({a['ten']}) trong phuong-an.json. "
                       "Đặt nhạc theo phương án đó, chỉnh điểm cắt hình theo nhạc, chạy nhac.py soi và sửa lỗi nó báo. "
                       "Nếu dự án đã có bản dựng thì giữ những cảnh đã duyệt và ra phiên bản mới, không ghi đè. " + self._giao(t))

    def khong_nhac(self, du_an: Path) -> None:
        t = {**self._o_buoc_nhac(du_an, "goi_y"), "nhac": "da_chon"}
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
        if not ds:
            raise LoiDieuPhoi("Chưa có ghi chú nào để gửi")
        if t["trang_thai"] not in ("cho_duyet", "xong"):
            raise LoiDieuPhoi("Chờ Claude làm xong lượt này rồi gửi ghi chú")
        if t["nhac"] in ("goi_y", "nghe"):
            raise LoiDieuPhoi("Chọn nhạc trước, ghi chú vẫn được giữ")
        nhan = ("Người dùng xem bản xem thử và ghi chú theo mốc thời gian:\n" + ghichu.thanh_loi_nhan(ds) +
                "".join(f"\n- {h['hoi']} → {tra_loi[h['id']]}" for h in (t["ket_qua"] or {}).get("cau_hoi") or [] if (tra_loi or {}).get(h["id"])) +
                (f"\nLời nhắn thêm: {them.strip()}" if them.strip() else "") +
                "\nSửa theo ghi chú, xuất phiên bản mới (không ghi đè bản cũ). " + self._giao(t))
        self._giao_moi(du_an, t, nhan, [g["id"] for g in ds], sua=True)

    def hoi(self, du_an: Path, chu: str) -> None:
        t = trangthai.doc(du_an)
        if not chu.strip():
            raise LoiDieuPhoi("Câu hỏi đang trống")
        if not t["session_id"]:
            raise LoiDieuPhoi("Bắt đầu dựng trước rồi mới hỏi được")
        t["truoc"] = t["trang_thai"]
        self._mo(du_an, t, "TRẢ LỜI NHANH: người dùng hỏi trong ô chat của app. Trả lời ngắn bằng tiếng Việt, "
                           "không làm giai đoạn mới, không sửa file, không ghi cho-duyet.json.\n\n" + chu.strip(), chu.strip())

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
            return source.di_chuyen(du_an, self.cd["skill"], b["source"])

    def dua_ve(self, du_an: Path) -> int:
        with self._mot_minh():
            return source.dua_ve(du_an, self.cd["skill"])

    def tam_dung(self, du_an: Path) -> None:
        if self._luot and self.dang_chay == Path(du_an):
            self._luot.dung()

    def cho(self) -> None:
        if self._luong:
            self._luong.join()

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

    def _giao_moi(self, du_an, t, nhan, ghi_chu_ids=(), duyet_cuoi=False, sua=False):
        self._mo(du_an, {**t, "viec": {"nhan": nhan, "ghi_chu": list(ghi_chu_ids), "duyet_cuoi": duyet_cuoi, "sua": sua}}, nhan)

    def tien_do(self, du_an: Path) -> dict | None:
        td = self._td
        return td.anh_chup() if td and self.dang_chay == Path(du_an) else None

    def _dem_tien_do(self, du_an: Path, t: dict) -> tiendo.TienDo | None:
        ghi_chu(du_an / APP / "ban-cuoi.txt", self.cd.get("ban_cuoi") or "nhanh")  # vedit.py đọc file này khi xuất
        b, den = self.brief(du_an), self._dich(t["giai_doan"], t["muc_duyet"])
        ai = f"{bo_may.ma(self.cd)} {self.bm.model(self.cd, t['giai_doan'], den) or ''}".strip()
        try:
            return tiendo.TienDo(du_an, tiendo.cac_buoc(t, den), t["viec"]["tu"], self._ls, b, ai, self.cd.get("ban_cuoi") or "nhanh", bool(t["viec"].get("sua")), bool(b.get("nhac")))
        except Exception:
            traceback.print_exc()
            return None

    def _mo(self, du_an: Path, t: dict, nhan: str, cau_hoi: str | None = None) -> None:
        du_an = Path(du_an)
        khoa = self._mot_minh()
        khoa.__enter__()
        try:
            self.dang_chay = du_an
            truoc = source.dau_van_tay(source.cua_du_an(du_an, self.brief(du_an).get("source") or []))
            if cau_hoi is None:
                try:
                    if tu_chon := phanloai.ap(du_an):
                        nhan += "\n\n" + tu_chon
                except OSError:
                    raise LoiDieuPhoi("Không ghi được lựa chọn của bạn vào bảng quét. Nếu đang mở inventory.csv trong Excel thì đóng lại rồi bấm lần nữa") from None
                if not (du_an / "Project/Docs/nhac.py").exists():  # dự án tạo từ bản trước
                    self._chep_cong_cu(du_an)
                f = du_an / APP / "cho-duyet.json"
                if f.exists():
                    os.replace(f, f.with_name(f"cho-duyet.{datetime.now():%Y%m%d-%H%M%S-%f}.json"))
            t = {**t, "trang_thai": "dang_chay", "luot_bat_dau": time.time(), "thong_bao": ""}
            if cau_hoi is None:
                t["viec"] = {"tu": t["luot_bat_dau"], **t["viec"]}  # chạy tiếp sau khi ngắt thì vẫn tính từ lúc giao việc
            trangthai.ghi(du_an, t)
            self._td = self._dem_tien_do(du_an, t) if cau_hoi is None else None
            nk = self.nhat_ky.setdefault(du_an.name, deque(maxlen=300))

            self._luot, dem = self._mo_luot(du_an, t, nhan, cau_hoi, nk)
            self._luong = threading.Thread(target=self._theo_doi, args=(du_an, t, nhan, dem, truoc, cau_hoi, khoa), daemon=True)
            self._luong.start()
        except BaseException:
            self.dang_chay = self._luot = self._td = None
            khoa.__exit__()
            raise
        self._khi_doi()

    def _mo_luot(self, du_an: Path, t: dict, nhan: str, cau_hoi: str | None, nk: deque):
        """Mỗi giai đoạn một phiên: ngữ cảnh ngắn thì rẻ, và cache cũng đã hết hạn sau khi chờ duyệt."""
        cung = t["phien_giai_doan"] == t["giai_doan"] and (t["phien_may"] or "claude") == bo_may.ma(self.cd)
        phien = t["session_id"] if cung else None
        model = phien and t["phien_model"] or self.bm.model(self.cd, t["giai_doan"], self._dich(t["giai_doan"], t["muc_duyet"]))
        loi = self._loi_nhan(du_an, t, nhan, phien, cau_hoi)
        dem = token_dem.Dem()
        dem.model = model

        def su_kien(d):
            dem.nhan(d)
            if self._td:
                self._td.su_kien(d)
            if cau_hoi is None and not t["viec"].get("da_gui") and d.get("session_id") and d.get("type") != "result":
                # ghi ngay, để app tắt đột ngột vẫn nối lại được phiên này
                t.update(session_id=d["session_id"], phien_giai_doan=t["giai_doan"], phien_model=model, phien_may=bo_may.ma(self.cd),
                         viec={**t["viec"], "da_gui": True})
                trangthai.ghi(du_an, t)
            if chu := claude_code.mo_ta(d):
                nk.append(chu)
                self._khi_doi()
        self.bm.chuan_bi(self.cd, du_an, QUY_UOC)
        luot = claude_code.Luot(self._tao_lenh(self.cd, phien, QUY_UOC, model), du_an, loi, su_kien, self.bm.vao, self.bm.dich)
        luot.bat_dau()
        return luot, dem

    def _theo_doi(self, du_an, t, nhan, dem, truoc, cau_hoi, khoa):
        td, het = self._td, threading.Event()

        def thu(viec):
            try:
                viec()
            except Exception:  # đếm sai thì mất con số, không được làm hỏng lượt chạy
                traceback.print_exc()

        def nhip():
            while not het.wait(1):
                thu(td.nhip)
        dem_nhip = threading.Thread(target=nhip, daemon=True)
        if td:
            dem_nhip.start()
        try:
            k = self._luot.cho()
            if k.loi == "mat_phien":
                t.update(session_id=None, phien_giai_doan=None)
                self._luot, dem = self._mo_luot(du_an, t, nhan, cau_hoi, self.nhat_ky[du_an.name])
                k = self._luot.cho()
            muc = "hoi" if cau_hoi is not None else t["giai_doan"]
            for _ in range(getattr(self.bm, "LAM_TIEP_KHI_CHAN", 0)):
                if k.loi or not k.bi_tu_choi or cau_hoi is not None or (du_an / APP / "cho-duyet.json").exists():
                    break
                token_dem.ghi(du_an, muc, k.session_id, dem.model, dem.tong())
                self._luot, dem = self._mo_luot(du_an, t, f"Bị chặn quyền: {_bi_chan(k)}. App không cấp thêm quyền này; đừng thử lại và đừng tìm cách "
                                                "khác để làm đúng việc bị chặn. Làm tiếp phần còn lại bằng công cụ và lệnh được phép. Việc nào thật sự "
                                                "cần quyền đó thì bỏ qua và ghi vào tom_tat. " + self._giao(t), None, self.nhat_ky[du_an.name])
                k = self._luot.cho()
            token_dem.ghi(du_an, muc, k.session_id, dem.model, dem.tong())
            self.han_muc = k.han_muc or self.han_muc
            try:
                t = self._ket_thuc(du_an, t, truoc, cau_hoi, k)
            except Exception as e:
                t = {**t, "trang_thai": "loi", "thong_bao": f"App gặp lỗi khi đọc kết quả: {e}"}
            het.set()
            if td:
                dem_nhip.join(5)
                thu(lambda: td.dung(t["trang_thai"] in ("cho_duyet", "xong")))
            t["thong_bao"] = t["thong_bao"].replace(claude_code.TEN, self.bm.TEN).replace(claude_code.GOI, self.bm.GOI)
            trangthai.ghi(du_an, {**t, "truoc": None})
        finally:
            het.set()
            self.dang_chay = self._luot = self._td = None
            khoa.__exit__()
            self._khi_doi()

    def _ket_thuc(self, du_an, t, truoc, cau_hoi, k) -> dict:
        doi = source.khac(truoc, source.dau_van_tay([Path(f) for f in truoc]))
        if doi:
            return {**t, "trang_thai": "loi", "thong_bao":
                    "DỪNG: file source bị thay đổi trong lúc chạy: " + ", ".join(Path(f).name for f in doi[:5])}
        loi = LOI.get(k.loi) or (f"Claude Code báo lỗi: {k.van_ban[:500]}" if k.loi else "")
        if cau_hoi is not None:
            if not k.loi:
                ghi_json(du_an / APP / "hoi-dap.json", [*self.hoi_dap(du_an), {"ai": "ban", "chu": cau_hoi},
                                                        {"ai": "claude", "chu": k.van_ban}])
            return {**t, "trang_thai": t["truoc"], "thong_bao": loi}
        if k.loi:
            return {**t, "trang_thai": "tam_dung", "thong_bao": loi}
        try:
            kq = trangthai.doc_cho_duyet(du_an, t["luot_bat_dau"])
        except trangthai.KetQuaLoi as e:
            return {**t, "trang_thai": "loi", "viec": None, "thong_bao": f"Claude dừng mà chưa gửi kết quả: {e}. {f'Bị chặn quyền: {_bi_chan(k)}. ' if k.bi_tu_choi else ''}Bấm Chạy tiếp để thử lại."}
        if not t["giai_doan"] <= kq["cong"] <= self._dich(t["giai_doan"], t["muc_duyet"]):
            return {**t, "trang_thai": "loi", "viec": None, "thong_bao": f"Claude gửi kết quả sai giai đoạn ({kq['cong']})."}
        if t["nhac"] in ("goi_y", "nghe") and kq["trang_thai"] != "loi":
            try:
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
