"""Nối brief, trạng thái, source và Claude thành một vòng làm việc."""
import os
import shutil
import threading
import time
from collections import deque
from datetime import date, datetime
from pathlib import Path
from typing import Callable

from . import brief as B
from . import bo_may, claude_code, ghichu, source, token_dem, trangthai
from .tep import doc_json, ghi_chu, ghi_json
from .trangthai import APP, GIAI_DOAN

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
    def __init__(self, cd: dict, khi_doi: Callable[[], None], tao_lenh=None):
        self.cd, self._khi_doi, self.bm = cd, khi_doi, bo_may.chon(cd)
        self._tao_lenh = tao_lenh or self.bm.lenh
        self._khoa = threading.Lock()
        self._luot = self._luong = self.dang_chay = None
        self.nhat_ky, self.han_muc = {}, {}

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
        for f in ("vedit.py", "kiem_kho_tang.py"):
            shutil.copy2(Path(self.cd["skill"]) / "scripts" / f, docs / f)
        ghi_chu(docs / "brief.md", B.ghi_md(b))
        ghi_json(du_an / APP / "brief.json", b)
        trangthai.ghi(du_an, {**trangthai.doc(du_an), "muc_duyet": b["muc_duyet"]})
        return du_an

    def brief(self, du_an: Path) -> dict:
        return doc_json(Path(du_an) / APP / "brief.json", {})

    # --- Lời giao việc ---
    @staticmethod
    def _dich(giai_doan: str, muc: int) -> str:
        return giai_doan if muc == 6 else next(g for g in ("G1", "G3", "G5") if g >= giai_doan)

    def _giao(self, t: dict) -> str:
        a, b = t["giai_doan"], self._dich(t["giai_doan"], t["muc_duyet"])
        viec = f"Làm Giai đoạn {a[1]}" if a == b else f"Làm từ Giai đoạn {a[1]} đến hết Giai đoạn {b[1]}"
        return f"{viec}, ghi cho-duyet.json rồi dừng ở cổng {b}."

    def _lan_dau(self, t: dict) -> str:
        return self._mo_dau(t) + self._giao(t)

    def _mo_dau(self, t: dict) -> str:
        muc = "đủ 6 chốt" if t["muc_duyet"] == 6 else "nhanh 3 chốt"
        return (self.bm.mo_dau(self.cd) + "Dự án này được giao từ app Mebo. "
                f"Thư viện dùng chung: {self.cd['thu_vien']}. Mức duyệt: {muc}. Brief: Project/Docs/brief.md. "
                "App đã chép sẵn vedit.py và kiem_kho_tang.py vào Project/Docs. "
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
            t["viec"] = {"nhan": nhan, "ghi_chu": []}
        self._mo(du_an, t, t["viec"]["nhan"])

    def tra_loi(self, du_an: Path, tra_loi: dict, them: str = "", duyet: bool = True) -> None:
        t = trangthai.doc(du_an)
        if t["trang_thai"] != "cho_duyet" and (duyet or t["trang_thai"] != "loi"):
            raise LoiDieuPhoi("Dự án không ở bước chờ duyệt")
        g, hoi, them = t["giai_doan"], (t["ket_qua"] or {}).get("cau_hoi") or [], them.strip()
        if not duyet and not them and not tra_loi:
            raise LoiDieuPhoi("Ghi điều bạn muốn sửa trước khi gửi")
        if duyet and g == "G1" and not source.da_di_chuyen(du_an):
            raise LoiDieuPhoi("Cần duyệt di chuyển source trước")
        if duyet and g == "G5" and not trangthai.ban_cuoi(du_an):
            raise LoiDieuPhoi("Chưa có bản cuối trong Export/Final")
        if duyet and g == "G5" and not hoi and not them:
            trangthai.ghi(du_an, {**t, "trang_thai": "xong", "thong_bao": ""})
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
        dong.append(self._giao(t))
        self._giao_moi(du_an, t, "\n".join(dong), duyet_cuoi=duyet and g == "G5")

    def gui_ghi_chu(self, du_an: Path, tra_loi: dict | None = None, them: str = "") -> None:
        t, ds = trangthai.doc(du_an), ghichu.chua_gui(du_an)
        if not ds:
            raise LoiDieuPhoi("Chưa có ghi chú nào để gửi")
        if t["trang_thai"] not in ("cho_duyet", "xong"):
            raise LoiDieuPhoi("Chờ Claude làm xong lượt này rồi gửi ghi chú")
        nhan = ("Người dùng xem bản xem thử và ghi chú theo mốc thời gian:\n" + ghichu.thanh_loi_nhan(ds) +
                "".join(f"\n- {h['hoi']} → {tra_loi[h['id']]}" for h in (t["ket_qua"] or {}).get("cau_hoi") or [] if (tra_loi or {}).get(h["id"])) +
                (f"\nLời nhắn thêm: {them.strip()}" if them.strip() else "") +
                "\nSửa theo ghi chú, xuất phiên bản mới (không ghi đè bản cũ). " + self._giao(t))
        self._giao_moi(du_an, t, nhan, [g["id"] for g in ds])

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

    def _giao_moi(self, du_an, t, nhan, ghi_chu_ids=(), duyet_cuoi=False):
        self._mo(du_an, {**t, "viec": {"nhan": nhan, "ghi_chu": list(ghi_chu_ids), "duyet_cuoi": duyet_cuoi}}, nhan)

    def _mo(self, du_an: Path, t: dict, nhan: str, cau_hoi: str | None = None) -> None:
        du_an = Path(du_an)
        khoa = self._mot_minh()
        khoa.__enter__()
        try:
            self.dang_chay = du_an
            truoc = source.dau_van_tay(source.cua_du_an(du_an, self.brief(du_an).get("source") or []))
            if cau_hoi is None:
                f = du_an / APP / "cho-duyet.json"
                if f.exists():
                    os.replace(f, f.with_name(f"cho-duyet.{datetime.now():%Y%m%d-%H%M%S-%f}.json"))
            t = {**t, "trang_thai": "dang_chay", "luot_bat_dau": time.time(), "thong_bao": ""}
            trangthai.ghi(du_an, t)
            nk = self.nhat_ky.setdefault(du_an.name, deque(maxlen=300))

            self._luot, dem = self._mo_luot(du_an, t, nhan, cau_hoi, nk)
            self._luong = threading.Thread(target=self._theo_doi, args=(du_an, t, nhan, dem, truoc, cau_hoi, khoa), daemon=True)
            self._luong.start()
        except BaseException:
            self.dang_chay = self._luot = None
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
            t["thong_bao"] = t["thong_bao"].replace(claude_code.TEN, self.bm.TEN).replace(claude_code.GOI, self.bm.GOI)
            trangthai.ghi(du_an, {**t, "truoc": None})
        finally:
            self.dang_chay = self._luot = None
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
        ghichu.danh_dau(du_an, t["viec"]["ghi_chu"])
        if kq["trang_thai"] == "xong" and not t["viec"].get("duyet_cuoi"):
            kq["trang_thai"] = "cho_duyet"  # chỉ người dùng mới kết thúc được dự án
        return {**t, "giai_doan": kq["cong"], "phien_giai_doan": kq["cong"], "ket_qua": kq, "viec": None, "trang_thai": kq["trang_thai"],
                "thong_bao": kq["tom_tat"] if kq["trang_thai"] == "loi" else ""}
