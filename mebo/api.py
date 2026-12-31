"""Các hàm giao diện được phép gọi. Mọi hàm trả {"ok", "du_lieu" | "loi"}."""
import json
import os
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path
from urllib.parse import urlsplit

from . import bandung, bia, bo_may, bo_sung, brief, caidat, canh, canhphim, capnhat, dieuphoi, ghichu, hocfx, kho, kichban, locgiong, luu, mau, may, nhac, phanloai, phong, phude, song, source, tai_lieu, thungrac, token_dem, trangthai, xem, xuat, xuatphim, xemnhe
from .tep import doc_json, ghi_json

HAM = {"cau_hinh", "danh_sach", "do_xoa", "xoa_du_an", "lay_lai_du_an", "xoa_han_du_an", "chon_lai_source", "dat_ma", "du_an", "kiem_brief", "dem_source", "tao", "chay", "tam_dung", "tra_loi", "hoi",
       "them_nhac", "dung_nhac", "goi_y_lai", "chua_hop", "chon_phuong_an", "khong_nhac", "lam_lai_nhac",
       "duyet_source", "dua_ve", "them_ghi_chu", "xoa_ghi_chu", "nghe_giong", "dat_loc_giong", "gui_ghi_chu", "doc_chu", "hien_file",
       "chon_file", "chon_folder", "kiem_tra_may", "dang_xuat_ai", "tim_ai", "chi_cho_ai", "ban_moi", "cap_nhat", "tin_ban", "da_xem_ban", "mo_lai", "mo_link", "luu", "cac_moc", "ve_moc", "do_chep", "chep", "huy_chep", "do_xuat", "xuat", "mo_xuat", "luu_cai_dat", "dat_ai", "dang_nhap_ai", "kiem_ai", "dat_bo_cuc", "dat_xem_kho", "chon", "xem_clip", "anh_lon", "song_kho", "tien_do", "mau_canh", "song", "cho_doi", "toan_man_hinh", "dong_app"}
HAM |= {"nhap", "luu_nhap", "tao_nhap", "sua_ho_so", "xem_kich_ban", "doc_nhanh", "huy_doc_nhanh", "xac_nhan", "cac_font", "huy_tin", "sua_tin", "xep_canh", "luu_phu_de",
        "mo_dung", "luu_dung", "bo_dung", "ban_nhe", "song_dung", "khung_net", "tep_kho", "them_anh", "dung_hinh", "phong_chu", "kho_chung", "hieu_ung_rieng", "hoc_hieu_ung", "dung_hoc", "nhan_hieu_ung", "bo_hieu_ung", "lay_kho", "them_kho", "bo_kho", "nghe_phu_de", "doc_srt", "ghi_srt", "xong_dung", "dat_phim", "dat_muc_xem",
        "tep_nhac", "xuat_mo", "xuat_tinh", "xuat_them", "xuat_huy", "xuat_don", "xuat_xem", "xuat_luu_mau", "xuat_bo_mau",
        "do_may", "nhan_thiet_lap", "bo_thiet_lap", "bo_sung", "tai_bo_sung", "huy_bo_sung", "go_bo_sung"}
GOC = Path(__file__).resolve().parent.parent
CHU = (".md", ".csv", ".txt")


DA_CHOT = "Source đã vào dự án nên mã cảnh đã chốt. Muốn đổi thì đưa source về chỗ cũ trước"


class LoiApi(Exception):
    pass


def _tu_docs(da: Path, p) -> str:
    """Đường dẫn ghi như trong plan. Tên rút gọn kiểu RUNNER~1 và tên đầy đủ phải về cùng một cách viết trước khi so."""
    return Path(os.path.relpath(Path(p).resolve(), (da / canh.DOCS).resolve())).as_posix()


class Api:
    def __init__(self, f_cai_dat: Path, tao_lenh=None):
        self._f, self._tao_lenh = Path(f_cai_dat), tao_lenh
        self._luong_don = None
        self._dn_ai = None  # cửa sổ đăng nhập AI đang mở
        self._da_xem, self._nhap = self._f.with_name("ban-da-xem.txt"), self._f.with_name("nhap.json")
        self.phien = (GOC / "PHIEN-BAN").read_text(encoding="utf-8").strip()  # bản đang chạy; file trên đĩa có thể đã mới hơn
        self.cd = caidat.doc(self._f)
        caidat.tao_ho_so(self.cd["skill"])
        self._lich_su = self._f.with_name("thoi-gian.json")
        self._v, self._tin, self._cho = 0, [], threading.Condition()
        self.bs = bo_sung.BoSung(GOC, self._doi)
        self._noi_dp()
        self._mau, self._xem = mau.Mau(self._doi), xem.Xem(self._doi, self.cd["ffmpeg"])
        self._nhe = xemnhe.Nhe(self._xem)
        self._huy, self.dang_chep, self._da_xuat = threading.Event(), None, None
        self.hang = xuatphim.HangCho(self._doi)
        self._f_mau = self._f.with_name("mau-xuat.json")  # mẫu xuất người dùng tự lưu, chỉ ở máy này
        self.cua_so, self.dang_thoat, self._to = None, False, False  # mebo.pyw gắn cửa sổ vào
        if Path(self.cd["goc"]).is_dir():
            trangthai.khoi_phuc(self.cd["goc"], self.cd["ngoai"])
        self._lan_don = 0.0
        self._may = None  # kết quả dò máy, giữ tới khi người dùng bấm dò lại
        self._nen(dau=True)

    def _nen(self, dau: bool = False) -> None:
        """Việc nền của màn Dự án: dọn thùng rác hết hạn (mỗi giờ thử một lần) và làm ảnh bìa."""
        if self._luong_don and self._luong_don.is_alive():
            return
        self._luong_don = threading.Thread(target=self._lam_nen, args=(dau,), daemon=True)
        self._luong_don.start()

    def _lam_nen(self, dau: bool) -> None:
        try:
            if dau or time.time() - self._lan_don > 3600:
                self._lan_don = time.time()
                self._don_rac()
            goc = Path(self.cd["goc"])
            ds = trangthai.danh_sach(goc, self.cd["ngoai"]) if goc.is_dir() else []
            if dau and not self.hang.ban():
                for d in ds:
                    xuatphim.don(Path(d["duong"]))
            if any([bia.lam(Path(d["duong"]), self.cd["ffmpeg"]) for d in ds if d["trong_app"] and not thungrac.doc(d["duong"])]):
                self._doi()
        except OSError:  # ổ dự án vừa rút, lần sau làm tiếp
            pass

    def _don_rac(self) -> None:
        goc = Path(self.cd["goc"])
        if not goc.is_dir():
            return
        for g in {goc, *(Path(x).parent for x in self.cd["ngoai"])}:
            if g.is_dir():
                thungrac.don_do(g)
        for d in trangthai.danh_sach(goc, self.cd["ngoai"]):
            da = Path(d["duong"])
            if (r := thungrac.doc(da)) and r["het"]:
                try:
                    with self.dp._mot_minh():
                        if (r := thungrac.doc(da)) and r["het"]:  # vừa được lấy lại thì thôi
                            self._xoa_that(da, r["ca_source"])
                except dieuphoi.DangBan:
                    self._lan_don = 0.0
                except (thungrac.LoiThungRac, source.LoiSource) as e:
                    thungrac.ghi_loi(da, str(e))
                self._doi()

    def _xoa_that(self, da: Path, ca_source: bool) -> None:
        thungrac.xoa_han(da, self.cd["skill"], ca_source)
        if str(da) in self.cd["ngoai"]:
            self.cd["ngoai"] = [x for x in self.cd["ngoai"] if x != str(da)]
            caidat.ghi(self._f, self.cd)

    def _noi_dp(self) -> None:
        self.dp = dieuphoi.DieuPhoi(self.cd, self._doi, self._tao_lenh, self._lich_su, self._f.with_name("han-muc.json"))
        self.dp.kho_rieng = self._f.with_name("cua-toi")
        self.hu = self.dp.hieu_ung = hocfx.Kho(self.dp, self._f.with_name("hieu-ung-rieng.json"), self._tao_lenh)
        self.dp.cong_cu = self.bs.cong_cu
        self.dn = kichban.DocNhanh(self.dp, self._doi, self._tao_lenh, self.bs.whisper)
        self._font = {}
        self.dp.xem_han()
        if (hoi := getattr(self.dp.bm, "hoi_goi", None)) and not self.dp._gia:  # biết gói thì mới báo trước đúng số
            cd = self.cd
            threading.Thread(target=lambda: hoi(cd) and self._doi(), daemon=True).start()

    # --- Cổng gọi ---
    def goi(self, ham: str, ts: dict) -> dict:
        if ham not in HAM or not isinstance(ts, dict):
            return {"ok": False, "loi": "Lệnh không hợp lệ"}
        try:
            return {"ok": True, "du_lieu": getattr(self, ham)(**ts)}
        except (dieuphoi.LoiDieuPhoi, bandung.LoiDung, source.LoiSource, luu.LoiLuu, xuat.LoiXuat, xuatphim.LoiXuatPhim, phanloai.LoiPhanLoai, xem.LoiXem, kichban.LoiKichBan, hocfx.LoiHoc, bo_sung.LoiBoSung, thungrac.LoiThungRac, canhphim.LoiCanh, phude.LoiPhuDe, LoiApi) as e:
            return {"ok": False, "loi": str(e)}
        except Exception as e:
            traceback.print_exc()
            return {"ok": False, "loi": f"Có lỗi ngoài dự kiến: {e}"}

    def _doi(self) -> None:
        with self._cho:
            self._v += 1
            self._cho.notify_all()

    def bao(self, loai: str, du_lieu=None) -> None:
        with self._cho:
            self._v += 1
            self._tin = [*self._tin, {"v": self._v, "loai": loai, "du_lieu": du_lieu}][-20:]
            self._cho.notify_all()

    def cho_doi(self, v: int) -> dict:
        """Chờ tới khi có thay đổi, nhờ vậy giao diện không phải hỏi liên tục."""
        with self._cho:
            self._cho.wait_for(lambda: self._v != v, timeout=0 if v < 0 else 25)
            dang = self.dp.dang_chay
            return {"v": self._v, "tin": [t for t in self._tin if v >= 0 and t["v"] > v],
                    "dang_chay": dang.name if dang else None, "chep": self.dang_chep, "bo_sung": self.bs.dang, "xuat": self.hang.hien(), "han_muc": self.dp.han_muc}

    # --- Dự án ---
    def folder(self, ten: str, ca_rac: bool = False) -> Path | None:
        goc = Path(self.cd["goc"])
        p = next((Path(d["duong"]) for d in trangthai.danh_sach(goc, self.cd["ngoai"]) if d["ten"] == ten), None) if goc.is_dir() else None
        return p if p and (ca_rac or not thungrac.doc(p)) else None

    def _trong_app(self, ten: str) -> Path:
        p = self.folder(ten, True)
        if not p or not (p / trangthai.APP / "trang-thai.json").exists():
            raise LoiApi("Không thấy dự án này trong Mebo")
        return p

    def do_xoa(self, ten: str) -> dict:
        return thungrac.do(self._trong_app(ten))

    def xoa_du_an(self, ten: str, ca_source: bool = False):
        """Chỉ đánh dấu, không đụng file nào."""
        da = self._trong_app(ten)
        self._khong_xuat(ten)
        if da in (self.dp.dang_chay, self.dn.dang) or self.dang_chep:
            raise LoiApi("Dự án đang có việc chạy. Chờ xong hoặc tạm dừng rồi xóa")
        with self.dp._mot_minh():
            thungrac.bo(da, ca_source is True)
        self._doi()

    def lay_lai_du_an(self, ten: str):
        da = self._trong_app(ten)
        with self.dp._mot_minh():
            thungrac.lay_lai(da)
        self._doi()

    def xoa_han_du_an(self, ten: str, ca_source: bool = False):
        da = self._trong_app(ten)
        with self.dp._mot_minh():
            self._xoa_that(da, ca_source is True)
        self._doi()

    def _khong_xuat(self, ten: str) -> None:
        if self.hang.ban_cua(ten):
            raise LoiApi("Phim của dự án này đang xuất. Chờ xong hoặc hủy rồi làm tiếp")

    def _du_an(self, ten: str) -> Path:
        if not (p := self.folder(ten)):
            raise LoiApi("Không thấy dự án này")
        return p

    def _file(self, ten: str, duong_dan: str) -> Path:
        goc = self._du_an(ten).resolve()
        p = (goc / duong_dan).resolve()
        if not p.is_relative_to(goc) or not p.exists():
            raise LoiApi("Không thấy file này trong dự án")
        return p

    def cau_hinh(self) -> dict:
        return {"truong": brief.TRUONG, "giai_doan": dieuphoi.TEN, "cd": self.cd, "ai": self.dp.bm.GOI, "phien": self.phien}

    def danh_sach(self) -> list[dict]:
        goc = Path(self.cd["goc"])
        if not goc.is_dir():
            raise LoiApi(f"Không thấy ổ gốc dự án {goc}. Kiểm tra trong Cài đặt")
        def anh(p):
            return next((f.relative_to(p).as_posix() for f in sorted((p / "Project/Docs/scan/sheets").glob("*.jpg"))), None)
        def luc(p):  # lần cuối dự án có thay đổi, để xếp cái vừa làm lên đầu
            f = p / trangthai.APP / "trang-thai.json"
            return (f if f.exists() else p).stat().st_mtime
        self._nen()
        return [{**d, "luc": luc(p), "rac": thungrac.doc(p) if d["trong_app"] else None, "da_xuat": bool(trangthai.ban_cuoi(p)), "bia": bia.co(p), "ten_goi": self.dp.brief(p).get("ten") or d["ten"], "anh": anh(p), "noi": None if p.parent == goc else str(p.parent)}
                for d in trangthai.danh_sach(goc, self.cd["ngoai"]) for p in [Path(d["duong"])]]

    def du_an(self, ten: str) -> dict:
        da, b = self._du_an(ten), None
        t, b = trangthai.doc(da), self.dp.brief(da)
        doi_kho, kho = self._doi_kho(da, t), phanloai.kho(da)

        def liet(mau, duoi):
            fs = [p for m in mau for p in da.glob(m) if p.suffix.lower() in duoi]
            return [p.relative_to(da).as_posix() for p in sorted(fs, key=lambda p: p.stat().st_mtime, reverse=True)]
        bang = None
        if t["giai_doan"] == "G1" and t["trang_thai"] == "cho_duyet":
            try:
                bang = source.xem_bang(da, b.get("source") or [])
            except source.LoiSource as e:
                bang = {"loi": str(e)}
        dang_hoi = t["trang_thai"] == "dang_chay" and t["truoc"] is not None
        if dang_hoi:  # đang trả lời câu hỏi thì màn hình vẫn ở bước cũ
            t["trang_thai"] = t["truoc"]
        video = liet(["Export/Preview/*", "Export/Final/*"], (".mp4",))
        dai = canh.cac_ban(da, video)
        plan = dai["ban"].get(video[0]) if video else None
        return {"chon_lai_duoc": self.dp.chon_lai_duoc(da, t), **{k: t[k] for k in ("giai_doan", "trang_thai", "thong_bao", "ket_qua", "muc_duyet", "luot_bat_dau")},
                "dang_hoi": dang_hoi, "canh": kho, "canh_kb": phanloai.canh_kb(da, kho), "doi_kho": doi_kho, "doi_ma": doi_kho and not source._nhat_ky(da), "mat_chinh": bandung.mat(da, plan) if plan else [], "bo_ma_dung": phanloai.dung_nham(da, plan) if plan else [], "dai": dai, "nhac": {"phan": canhphim.cac_phan(da), "buoc": t["nhac"], **nhac.doc(da)},
                "ho_so": {**self.dn.trang_thai(da), "thieu": brief.thieu_ho_so(b) if t["trang_thai"] == "nhap" else [], "sua_duoc": self.dp.sua_duoc(da, t)},
                "phim": canhphim.doc(da, kho), "lech_canh": canhphim.lech(da, plan) if plan else [], "nhap": (n["ban"].get("nguon") if (n := bandung.doc_nhap(da)) and n.get("vi") else None), "da_xuat": xuatphim.da_xuat(da), "chua_mau": bandung.chua_mau(da, plan) if plan and t["giai_doan"] in ("G4", "G5") else [], "tin_cho": self.dp.tin_cho(da), "kq_ma": dieuphoi.ma_kq(t), "dang_nhan": self.dp._dang_nhan if self.dp.dang_chay == da else None, "phu_de": phude.doc(da),
                "ten": ten, "brief": b, "bang": bang, "token": token_dem.bang(da), "da_di_chuyen": bool(source._nhat_ky(da)),
                "di_chuyen_du": source.da_di_chuyen(da) if (da / "Project/Docs/bang.csv").exists() else False,
                "video": video,
                "timeline": liet(["Project/PR/*", "Project/DR/*"], (".xml", ".otio", ".prproj")),
                "ghi_chu": ghichu.tat_ca(da), "loc_giong": locgiong.doc(da), "hoi_dap": self.dp.hoi_dap(da), "soat": t["soat"] if (t["soat"] or {}).get("buoc") == "xong" else None,
                "uoc": self.dp.uoc(da, t), "nhat_ky": list(self.dp.nhat_ky.get(ten, []))}

    def song(self, ten: str, video: str = "") -> dict:
        da = self._du_an(ten)
        plan = canh.plan_cua(da, self._file(ten, video).relative_to(da).as_posix()) if video else "plan.csv"
        return song.doc(da, Path(self.cd["thu_vien"]), plan) if plan else {}

    def tien_do(self, ten: str) -> dict | None:
        return self.dp.tien_do(self._du_an(ten))

    def mau_canh(self, ten: str, video: str = "") -> dict:
        """Từng cảnh trước và sau khi chỉnh màu. Không nêu video thì lấy kế hoạch AI vừa viết."""
        da = self._du_an(ten)
        plan = canh.plan_cua(da, self._file(ten, video).relative_to(da).as_posix()) if video else mau.plan_moi(da)
        return self._mau.xem(da, plan, self.cd["ffmpeg"]) if plan else {"canh": [], "dang_lam": False}

    # --- Chọn clip ---
    def _doi_kho(self, da: Path, t: dict) -> bool:
        return phanloai.doi_duoc(t, self.dp._dich(t["giai_doan"], t["muc_duyet"]), any((da / "Export/Preview").glob("*.mp4")))

    def chon(self, ten: str, doi: dict):
        da = self._du_an(ten)
        if not self._doi_kho(da, trangthai.doc(da)):
            raise LoiApi("Phim đã dựng nên không đổi ở đây được. Hãy ghi chú trên bản dựng")
        if source._nhat_ky(da) and any(isinstance(x, dict) and "roll" in x for x in doi.values()):
            raise LoiApi(DA_CHOT)
        phanloai.chon(da, doi)

    def dat_ma(self, ten: str, ids: list[str], ma: str):
        da = self._du_an(ten)
        if source._nhat_ky(da) or not self._doi_kho(da, trangthai.doc(da)):
            raise LoiApi(DA_CHOT)
        phanloai.dat_ma(da, ids, ma)

    def xem_clip(self, ten: str, id: str) -> str:
        return self._xem.clip(self._du_an(ten), id)

    def anh_lon(self, ten: str):
        self._xem.anh_lon(self._du_an(ten))

    def song_kho(self, ten: str) -> dict:
        return self._xem.song(self._du_an(ten))

    def dat_xem_kho(self, kho: dict):
        if not (k := caidat.kho_hop_le(kho)):
            raise LoiApi("Cách xem không hợp lệ")
        self.cd["kho"] = k
        caidat.ghi(self._f, self.cd)

    def kiem_brief(self, b: dict) -> list[str]:
        return brief.thieu_ho_so(b)

    def dem_source(self, duong_dan: list[str]) -> dict:
        return source.dem(duong_dan, Path(self.cd["goc"]))

    def tao(self, b: dict) -> str:
        return self.dp.tao(b).name

    # --- Tab Kịch bản ---
    def nhap(self) -> dict:
        """Bản nháp trước khi có folder dự án. Phần mềm và mức duyệt lấy theo phim gần nhất."""
        try:
            d = doc_json(self._nhap, {})
        except ValueError:
            d = {}
        if isinstance(d, dict) and d:
            return d
        goc = Path(self.cd["goc"])
        ds = trangthai.danh_sach(goc, self.cd["ngoai"]) if goc.is_dir() else []
        b = self.dp.brief(Path(ds[0]["duong"])) if ds else {}
        return {"phan_mem": b.get("phan_mem") or "DaVinci Resolve", "muc_duyet": b.get("muc_duyet") or 6}

    def luu_nhap(self, b: dict):
        ghi_json(self._nhap, b) if b else self._nhap.unlink(missing_ok=True)

    def tao_nhap(self, b: dict) -> str:
        da = self.dp.tao(b, nhap=True)
        self._nhap.unlink(missing_ok=True)
        return da.name

    def sua_ho_so(self, ten: str, doi: dict) -> list[str]:
        return brief.thieu_ho_so(self.dp.sua_ho_so(self._du_an(ten), doi))

    def chon_lai_source(self, ten: str):
        da = self._du_an(ten)
        with self._xem.nghi():  # thả file đang mở để xem thử
            self.dp.chon_lai_source(da)

    def xem_kich_ban(self, duong: list[str]) -> list[dict]:
        return kichban.xem_tep(duong)

    def doc_nhanh(self, ten: str, so: bool = False):
        da = self._du_an(ten)
        if trangthai.doc(da)["trang_thai"] != "nhap":
            raise LoiApi("Phim đã xác nhận, AI sẽ kiểm kỹ ở tab Phân tích")
        self.dn.bat(da, bool(so))

    def huy_doc_nhanh(self, ten: str):
        self.dn.huy(self._du_an(ten))

    def xac_nhan(self, ten: str):
        da = self._du_an(ten)
        self.dn.huy(da)
        self.dp.xac_nhan(da)

    def cac_font(self, thuong_mai: bool = False) -> list[dict]:
        ds = kichban.cac_font(self.cd["thu_vien"], thuong_mai)
        self._font.update({f["ma"]: Path(f["tep"]) for f in ds})
        return [{k: f[k] for k in ("ma", "ten")} for f in ds]

    def phong_chu(self, ten: str) -> list[dict]:
        """Các phông cho phần chữ. Ghi luôn cho lúc tạo phim biết file nằm đâu."""
        da = self._du_an(ten)
        ds = self.dp.phong(da)
        self._font.update({phong.ma(x[k]): x[k] for x in ds for k in ("thuong", "dam")})
        return [{"ten": x["ten"], "kem": x["kem"], "thuong": phong.ma(x["thuong"]), "dam": phong.ma(x["dam"])} for x in ds]

    def nghe_phu_de(self, ten: str, ban: dict) -> list[list]:
        """Nghe lời trong bản đang chỉnh, chạy trên máy này: [[giây đầu, giây cuối, lời, giây của từng từ]]."""
        da = self._du_an(ten)
        if not self.dp.cong_cu(self.dp.brief(da)).get("whisper"):
            raise LoiApi("Máy này chưa có phần nghe lời. Vào Cài đặt, bấm Tải và cài ở mục faster-whisper")
        self.dp.ghi_cong_cu(da)
        docs = da / canh.DOCS
        plan, ra = docs / "plan-dang-nghe.csv", docs / "app/dang-nghe.srt"
        try:
            bandung.ghi_plan({**ban, "clip": [c for c in ban["clip"] if c["lop"] == "A1"]}, plan)
            r = subprocess.run([self.cd["python"], "-X", "utf8", str(docs / "tieng_noi.py"), "srt", str(plan), str(ra)], cwd=da, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if r.returncode:
                raise LoiApi("Không nghe được lời trong phim: " + ((r.stderr or r.stdout).strip().splitlines() or ["không rõ"])[-1].removeprefix("LOI: ")[:200])
            return [list(x) for x in source._nap(str(phude._T)).bung(ra)]
        finally:
            for f in (plan, ra, ra.with_suffix(".tu.json")):
                f.unlink(missing_ok=True)

    def doc_srt(self, ten: str) -> list[list] | None:
        """Người dùng chọn file phụ đề trên máy: [[giây đầu, giây cuối, lời]]."""
        self._du_an(ten)
        f = next(iter(self._hop_thoai("OPEN", False, ("Phụ đề (*.srt)",))), None)
        if not f:
            return None
        if not (ds := phude.doc_file(f)):
            raise LoiApi("Không đọc được câu nào trong file này")
        return [list(x) for x in ds]

    def ghi_srt(self, ten: str, dong: list) -> str | None:
        self._du_an(ten)
        chu = phude.thanh_srt(dong)
        if not self.cua_so:
            raise LoiApi("Chỉ lưu được file khi mở bằng cửa sổ app")
        import webview
        f = self.cua_so.create_file_dialog(webview.FileDialog.SAVE, save_filename="phu-de.srt", file_types=("Phụ đề (*.srt)",))
        if not f:
            return None
        p = Path(f if isinstance(f, str) else f[0])
        p = p if p.suffix.lower() == ".srt" else p.with_name(p.name + ".srt")
        p.write_text(chu, encoding="utf-8-sig", newline="\n")
        return p.name

    # --- Hiệu ứng học từ link ---
    def hieu_ung_rieng(self, ten: str) -> list[dict]:
        self.hu.ghi_du_an(da := self._du_an(ten))
        return self.hu.ds(da)

    def hoc_hieu_ung(self, ten: str, link: str, mo_ta: str, loai: str, cu: str = "", loi: str = "") -> dict:
        return self.hu.hoc(self._du_an(ten), link, mo_ta, loai, cu, loi)

    def dung_hoc(self) -> None:
        self.hu.dung()

    def nhan_hieu_ung(self, ten: str, x: dict) -> None:
        self.hu.nhan(x)
        self.hu.ghi_du_an(self._du_an(ten))

    def bo_hieu_ung(self, ten: str, ma: str) -> None:
        self.hu.ghi_du_an(self._du_an(ten))
        self.hu.bo(ma)

    # --- Kho âm thanh, sticker ---
    def _kho(self) -> dict[str, dict]:
        return {x["ma"]: x for x in kho.tat_ca(self._f.with_name("cua-toi"))}

    def kho_chung(self) -> list[dict]:
        return [{k: v for k, v in x.items() if k != "tep"} for x in self._kho().values()]

    def tep_kho_chung(self, ma: str) -> Path | None:
        x = self._kho().get(ma)
        return x and x["tep"]

    def lay_kho(self, ten: str, ma: str, fps: list[int]) -> dict:
        """Chép một món trong kho vào dự án, trả về đường dẫn như trong plan."""
        da, x = self._du_an(ten), self._kho().get(ma)
        if not x:
            raise LoiApi("Món này không còn trong kho")
        r = self._tt_anh(da, kho.vao_du_an(da, x), fps)
        if r["tt"].get("mat"):
            raise LoiApi("Không mở được file này. Có thể file bị hỏng")
        return r

    def them_kho(self, folder: bool = False) -> dict | None:
        ds = self._hop_thoai("FOLDER", False) if folder else self._hop_thoai("OPEN", True, (f"Âm thanh, hình ({';'.join('*' + d for d in kho.AM + kho.HINH)})",))
        return kho.them(self._f.with_name("cua-toi"), ds) if ds else None

    def bo_kho(self, ma: str) -> None:
        """Chỉ bỏ bản chép trong Của tôi; phim đã dùng vẫn có bản riêng."""
        if (x := self._kho().get(ma)) and x["rieng"]:
            x["tep"].unlink(missing_ok=True)

    def tep_font(self, ma: str) -> Path | None:
        """Chỉ những file đã liệt kê ở trên mới được đưa cho trang."""
        return self._font.get(ma)

    # --- Chat và cảnh ---
    def huy_tin(self, ten: str, id: str):
        self.dp.huy_tin(self._du_an(ten), id)

    def sua_tin(self, ten: str, chu: str):
        self.dp.sua_tin(self._du_an(ten), chu)

    def xep_canh(self, ten: str, thu_tu: list[str] | None = None):
        self.dp.xep_canh(self._du_an(ten), thu_tu)

    def luu_phu_de(self, ten: str, dong: list):
        with self.dp._mot_minh():
            phude.luu(self._du_an(ten), dong)
        self._doi()

    # --- Phần bổ sung ---
    def bo_sung(self) -> dict:
        return self.bs.trang_thai()

    def tai_bo_sung(self, ten: str, kieu: str = "chuan"):
        self.bs.tai(ten, kieu)

    def huy_bo_sung(self):
        self.bs.huy()

    def go_bo_sung(self, ten: str):
        self.bs.go(ten)

    def chay(self, ten: str):
        self.dp.chay(self._du_an(ten))

    def tam_dung(self, ten: str):
        self.dp.tam_dung(self._du_an(ten))

    def tra_loi(self, ten: str, tra_loi: dict, them: str = "", duyet: bool = True):
        self.dp.tra_loi(self._du_an(ten), tra_loi, them, duyet)

    def hoi(self, ten: str, chu: str):
        self.dp.hoi(self._du_an(ten), chu)

    def duyet_source(self, ten: str, xac_nhan: bool = False) -> int:
        with self._xem.nghi():
            n = self.dp.duyet_source(self._du_an(ten), xac_nhan)
        self._doi()
        return n

    def dua_ve(self, ten: str) -> int:
        self._khong_xuat(ten)
        with self._xem.nghi():
            n = self.dp.dua_ve(self._du_an(ten))
        self._doi()
        return n

    # --- Nhạc ---
    def them_nhac(self, ten: str, files: list[str], xac_nhan: bool = False) -> dict:
        da = self._du_an(ten)
        if self.dp.brief(da).get("thuong_mai") and not xac_nhan:
            raise LoiApi("Dự án thương mại: cần xác nhận bạn có quyền dùng nhạc này")
        r = nhac.them(da, files)
        self._doi()
        return r

    def dung_nhac(self, ten: str, files: list[str], gan: dict | None = None):
        self.dp.dung_nhac(self._du_an(ten), files, gan)

    def goi_y_lai(self, ten: str, them: str = ""):
        self.dp.goi_y_lai(self._du_an(ten), them)

    def chua_hop(self, ten: str, them: str = ""):
        self.dp.chua_hop(self._du_an(ten), them)

    def chon_phuong_an(self, ten: str, id: str):
        self.dp.chon_phuong_an(self._du_an(ten), id)

    def khong_nhac(self, ten: str):
        self.dp.khong_nhac(self._du_an(ten))

    def lam_lai_nhac(self, ten: str):
        self.dp.lam_lai_nhac(self._du_an(ten))

    # --- Lưu ---
    def luu(self, ten: str, ghi: str = "") -> str:
        with self.dp._mot_minh():
            return luu.luu(self._du_an(ten), ghi)

    def cac_moc(self, ten: str) -> list[dict]:
        return luu.cac_moc(self._du_an(ten))

    def ve_moc(self, ten: str, id: str):
        with self.dp._mot_minh():
            luu.ve_moc(self._du_an(ten), id)
        self._doi()

    def do_chep(self, ten: str, dich: str | None = None) -> dict:
        da, dich = self._du_an(ten), Path(dich or self.cd["goc"])
        if not dich.is_dir():
            raise LoiApi(f"Không thấy folder {dich}")
        return luu.do(da, dich, self.dp.brief(da).get("source") or [])

    def _bao_chep(self, phan: float, viec: str = "luu") -> None:
        if phan - self.dang_chep["phan"] >= .01 or viec != self.dang_chep["viec"]:
            self.dang_chep = {**self.dang_chep, "phan": round(phan, 3), "viec": viec}
            self._doi()

    def chep(self, ten: str, dich: str | None = None) -> str:
        """Không có nơi đến: bản copy nằm cạnh các dự án khác. Có nơi đến: lưu dự án vào đó."""
        da, goc = self._du_an(ten), Path(self.cd["goc"])
        with self.dp._mot_minh():
            self._huy.clear()
            self.dang_chep = {"ten": ten, "phan": 0, "viec": "luu"}
            self._doi()
            try:
                moi = luu.chep(da, Path(dich or goc), trangthai.so_tiep(goc, self.cd["ngoai"]), "" if dich else " (bản copy)", lambda x: self._bao_chep(x), self._huy.is_set)
                if moi.parent != goc.resolve():
                    self.cd["ngoai"] = [*self.cd["ngoai"], str(moi)]
                    caidat.ghi(self._f, self.cd)
            finally:
                self.dang_chep = None
        self._doi()
        return moi.name

    def huy_chep(self):
        self._huy.set()

    # --- Xuất project ---
    def do_xuat(self, ten: str, video: str, dich: str | None = None) -> dict:
        self._file(ten, video)
        return xuat.do(self._du_an(ten), video, dich)

    def xuat(self, ten: str, video: str, phan_mem: str, dich: str | None = None) -> str:
        da = self._du_an(ten)
        self._file(ten, video)
        with self.dp._mot_minh():  # AI đang chạy thì kế hoạch dựng có thể đang đổi
            self._huy.clear()
            self.dang_chep = {"ten": ten, "phan": 0, "viec": "chep"}
            self._doi()
            try:
                self._da_xuat = xuat.xuat(da, video, phan_mem, dich, self.dp.brief(da).get("ten") or da.name, self._bao_chep, self._huy.is_set)
            finally:
                self.dang_chep = None
        self._doi()
        return self._da_xuat.name

    def mo_xuat(self):
        if not self._da_xuat or not self._da_xuat.parent.is_dir():
            raise LoiApi("Chưa có folder nào vừa xuất")
        subprocess.Popen(f'explorer "{self._da_xuat}"')

    # --- Xuất phim: Mebo tự làm, không gọi AI ---
    def xuat_mo(self, ten: str, video: str) -> dict:
        da = self._du_an(ten)
        self._file(ten, video)
        d = xuatphim.mac_dinh(da, video, self.dp.brief(da).get("ten") or da.name, doc_json(self._f_mau, []))
        if self.cd.get("ban_cuoi") == "ky" and not (da / xuatphim.F_NHO).exists():  # người dùng bản trước đã chọn nén kỹ trong Cài đặt
            d["ts"]["nen"] = "khong"
        return d

    def xuat_tinh(self, ten: str, video: str, ts: dict, folder: str = "") -> dict:
        da = self._du_an(ten)
        self._file(ten, video)
        return xuatphim.tinh(ts, xuatphim.phim_cua(da, video), folder or str(da / "Export/Final"))

    def xuat_them(self, ten: str, video: str, ts: dict, ten_file: str, folder: str = "") -> list[str]:
        self._file(ten, video)
        return self.hang.them(self._du_an(ten), video, ts, ten_file, folder)

    def xuat_huy(self, id: str):
        self.hang.huy(id)

    def xuat_don(self):
        self.hang.bo_xong()

    def xuat_xem(self, ten: str, file: str, mo: bool = False):
        """Chỉ mở file do chính Mebo xuất ra."""
        p = Path(file)
        if file not in [x["file"] for x in xuatphim.da_xuat(self._du_an(ten))] or not p.is_file():
            raise LoiApi("Không còn thấy file này")
        if mo:
            os.startfile(p)
        else:
            subprocess.Popen(f'explorer /select,"{p}"')

    def xuat_luu_mau(self, ten_mau: str, ts: dict):
        chu = " ".join(str(ten_mau).split())[:40]
        if not chu:
            raise LoiApi("Đặt tên cho mẫu trước")
        ghi_json(self._f_mau, [*[m for m in doc_json(self._f_mau, []) if m["ten"] != chu], {"ten": chu, "ts": {**xuatphim.hop_le(ts), "tu": 0, "den": 0}}][-20:])

    def xuat_bo_mau(self, ten_mau: str):
        ghi_json(self._f_mau, [m for m in doc_json(self._f_mau, []) if m["ten"] != ten_mau])

    # --- Tự chỉnh ---
    def mo_dung(self, ten: str, video: str, moi: bool = False) -> dict:
        """Bản dựng để chỉnh. Có bản nháp của chính bản này thì mở lại nháp; nháp của bản khác thì báo để người dùng chọn."""
        da = self._du_an(ten)
        nhap = None if moi else bandung.doc_nhap(da)
        if nhap and nhap["ban"].get("nguon") != video:
            return {"nhap_cu": nhap["ban"].get("nguon", ""), "luc": nhap.get("luc", 0)}
        self._file(ten, video)
        ban = bandung.mo(da, video)
        lich = {"lich": [], "vi": 0}
        if nhap:
            tep = list(dict.fromkeys(c["tep"] for c in nhap["ban"]["clip"]))
            ban = {**nhap["ban"], "tep": {**ban["tep"], **bandung.thong_tin(da, [t for t in tep if t not in ban["tep"]], bandung.Fraction(*ban["fps"]))}}
            lich = {"lich": nhap.get("lich") or [], "vi": nhap.get("vi") or 0}
        lut = {x: d for x in {c["lut"] for c in ban["clip"] if c["lut"]} if (d := bandung.doc_lut(da, x))}
        return {"ban": ban, **lich, "lut": lut, "phim": self.cd["phim"], "muc": self.cd["muc_xem"], "nhan": os.cpu_count() or 2}

    def luu_dung(self, ten: str, nhap: dict):
        bandung.luu_nhap(self._du_an(ten), nhap)

    def bo_dung(self, ten: str):
        bandung.bo_nhap(self._du_an(ten))

    def ban_nhe(self, ten: str, tep: list[str], muc: str) -> dict:
        return self._nhe.xin(self._du_an(ten), tep, muc)

    def song_dung(self, ten: str, tep: str) -> list[int]:
        return self._nhe.song(self._du_an(ten), tep)

    def khung_net(self, ten: str, tep: str, giay: float) -> str:
        return self._nhe.khung(self._du_an(ten), tep, giay)

    def tep_kho(self, ten: str, id: str, fps: list[int]) -> dict:
        """Một clip trong kho, ghi đường dẫn như trong plan."""
        da = self._du_an(ten)
        if not (d := phanloai.file_goc(da).get(id)) or not Path(d["file"]).is_file():
            raise LoiApi("Không thấy file gốc. Kiểm tra ổ chứa source")
        try:
            tep = _tu_docs(da, d["file"])
        except ValueError:  # khác ổ
            tep = Path(d["file"]).as_posix()
        tt = bandung.thong_tin(da, [tep], bandung.Fraction(*fps))[tep]
        if tt.get("mat"):
            raise LoiApi("Không mở được file này. Có thể file bị hỏng")
        return {"tep": tep, "tt": tt}

    def tep_nhac(self, ten: str, file: str, fps: list[int]) -> dict:
        """Một bài trong Sound/Music, ghi đường dẫn như trong plan."""
        da, p = self._du_an(ten), self._file(ten, file)
        if p.parent != (da / nhac.NHAC).resolve():
            raise LoiApi("Không thấy bài này trong dự án")
        r = self._tt_anh(da, p, fps)
        if r["tt"].get("mat"):
            raise LoiApi("Không mở được bài này. Có thể file bị hỏng")
        return r

    def _tt_anh(self, da: Path, p: Path, fps: list[int]) -> dict:
        tep = _tu_docs(da, p)
        return {"tep": tep, "tt": bandung.thong_tin(da, [tep], bandung.Fraction(*fps))[tep]}

    def them_anh(self, ten: str, fps: list[int]) -> list[dict]:
        """Người dùng chọn ảnh trên máy, app chép vào dự án để đi cùng dự án."""
        da, ra = self._du_an(ten), []
        for f in map(Path, self._hop_thoai("OPEN", True, (f"Ảnh ({';'.join('*' + d for d in sorted(bandung.ANH))})",))):
            p = bandung.nhap_anh(da, f)
            if p:
                ra.append(self._tt_anh(da, p, fps))
            else:
                raise LoiApi(f"Không mở được ảnh {f.name}")
        return ra

    def dung_hinh(self, ten: str, tep: str, giay: float, fps: list[int], lut: str = "") -> dict:
        """Lấy một khung của clip thành ảnh nét đủ, để đặt vào timeline."""
        da = self._du_an(ten)
        l = (da / canh.DOCS / lut).resolve() if lut else None
        p = bandung.nhap_anh(da, (da / canh.DOCS / tep).resolve(), max(0.0, float(giay)), l if l and l.suffix.lower() == ".cube" and l.is_file() else None)
        if not p:
            raise LoiApi("Không lấy được khung hình này")
        return self._tt_anh(da, p, fps)

    def xong_dung(self, ten: str, ban: dict) -> str:
        """Tạo phim từ bản đã chỉnh, rồi quay về đúng bước để người dùng duyệt tiếp."""
        da = self._du_an(ten)
        with self.dp._mot_minh():
            t = trangthai.doc(da)
            if t["trang_thai"] not in ("cho_duyet", "xong") or t["giai_doan"] not in ("G3", "G4", "G5") or t["nhac"] in ("goi_y", "nghe"):
                raise LoiApi("Chờ AI làm xong lượt này rồi mới tạo phim được. Bản nháp vẫn còn")
            self._huy.clear()
            self.dang_chep = {"ten": ten, "phan": 0, "viec": "dung"}
            self._doi()
            may = da / trangthai.APP / "may/preview.json"
            may.unlink(missing_ok=True)

            def huy():
                try:
                    d = json.loads(may.read_text("utf-8"))
                    p = min(1, d["xong"] / max(d["tong"], .01))
                    self._bao_chep(p * .5 if d["viec"] == "ghep" else .5 + p * .5, "dung")
                except (OSError, ValueError, KeyError):
                    pass
                return self._huy.is_set()
            try:
                video = bandung.tao_phim(da, ban, lambda plan, ra, fps, co: xuat._chay(xuat._lenh("preview", plan, ra, "--fps", fps, "--size", co), huy), self._huy.is_set)
            except xuat.LoiXuat as e:
                raise LoiApi("Đã hủy, bản nháp vẫn còn" if self._huy.is_set() else str(e).replace("timeline", "phim")) from None
            finally:
                self.dang_chep = None
                self._doi()
        self._doi()
        return video

    def dat_phim(self, phim: dict):
        if not (p := caidat.phim_hop_le(phim)):
            raise LoiApi("Bộ phím không hợp lệ")
        self.cd["phim"] = p
        caidat.ghi(self._f, self.cd)

    def dat_muc_xem(self, v: str):
        if v not in caidat.MUC_XEM:
            raise LoiApi("Mức xem không hợp lệ")
        self.cd["muc_xem"] = v
        caidat.ghi(self._f, self.cd)

    # --- Ghi chú ---
    def them_ghi_chu(self, ten: str, video: str, giay: float, loi: str, den: float | None = None) -> dict:
        try:
            g = ghichu.them(self._du_an(ten), video, giay, loi, den)
        except ValueError as e:
            raise LoiApi(str(e)) from None
        self._doi()
        return g

    def nghe_giong(self, ten: str, video: str, giay: float) -> dict:
        da = self._du_an(ten)
        if not (plan := canh.plan_cua(da, self._file(ten, video).relative_to(da).as_posix())):
            raise LoiApi("Bản này không có thông tin layer")
        try:
            return locgiong.nghe(da, plan, float(giay), self.cd["python"], Path(self.cd["skill"]) / "scripts/vedit.py")
        except locgiong.LoiLoc as e:
            raise LoiApi(str(e)) from None

    def dat_loc_giong(self, ten: str, muc: str, video: str = ""):
        try:
            locgiong.dat(self._du_an(ten), muc, video)
        except locgiong.LoiLoc as e:
            raise LoiApi(str(e)) from None
        self._doi()

    def xoa_ghi_chu(self, ten: str, id: str):
        ghichu.xoa(self._du_an(ten), id)
        self._doi()

    def gui_ghi_chu(self, ten: str, tra_loi: dict | None = None, them: str = ""):
        self.dp.gui_ghi_chu(self._du_an(ten), tra_loi, them)

    # --- File ---
    def doc_chu(self, ten: str, duong_dan: str) -> str:
        p = self._file(ten, duong_dan)
        if p.suffix.lower() not in CHU:
            raise LoiApi("Chỉ đọc được file chữ ở đây")
        with open(p, encoding="utf-8-sig", errors="replace") as f:
            return f.read(200_000)

    def hien_file(self, ten: str, duong_dan: str = "."):
        p = self._file(ten, duong_dan)
        subprocess.Popen(f'explorer "{p}"' if p.is_dir() else f'explorer /select,"{p}"')

    def _hop_thoai(self, kieu: str, nhieu: bool, loc: tuple = ()) -> list[str]:
        if not self.cua_so:
            raise LoiApi("Chỉ chọn được file khi mở bằng cửa sổ app")
        import webview
        return list(self.cua_so.create_file_dialog(webview.FileDialog[kieu], allow_multiple=nhieu, file_types=loc) or [])

    def chon_file(self, nhieu: bool = True, kich_ban: bool = False) -> list[str]:
        return self._hop_thoai("OPEN", nhieu, (f"Kịch bản ({';'.join('*' + d for d in tai_lieu.DUOI)})", "Mọi file (*.*)") if kich_ban else ())

    def chon_folder(self) -> list[str]:
        return self._hop_thoai("FOLDER", False)

    # --- Máy ---
    def kiem_tra_may(self) -> list[dict]:
        ai = bo_may.chon(self.cd).kiem(self.cd)
        if all(x["dat"] for x in ai) and not self.dp.han_muc:  # vừa đăng nhập xong thì hiện luôn hạn mức
            self.dp.xem_han()
        return ai + caidat.kiem_tra(self.cd)

    def kiem_ai(self) -> dict:
        """AI đang chọn chạy được chưa, chưa thì việc phải làm trước."""
        ds = [] if self.dp._gia else bo_may.chon(self.cd).kiem(self.cd)
        x = next((x for x in ds if not x["dat"]), None)
        if not x and not self.dp.han_muc:
            self.dp.xem_han()
        return {"san": not x, "viec": x["viec"] if x else "", "link": x.get("link", "") if x else "", "lenh": x.get("lenh", "") if x else ""}

    def do_may(self, goi: str = "", moi: bool = False) -> dict:
        """Dò máy và đề xuất. Chỉ trả lời, không đổi thiết lập nào."""
        if moi or not self._may:
            self._may = may.do(self.cd)
        ai, bm = bo_may.ma(self.cd), bo_may.chon(self.cd)
        if ai == "claude":
            goi = "" if self.dp._gia else bm.hoi_goi(self.cd)
        elif goi not in caidat.GOI_GEMINI:
            raise LoiApi("Gói này không có trong danh sách")
        x = may.de_xuat(self._may, ai, goi, self.cd["goc"])
        if x["goc"] != self.cd["goc"] and Path(self.cd["goc"]).is_dir() and trangthai.danh_sach(Path(self.cd["goc"]), self.cd["ngoai"]):
            x["goc"] = self.cd["goc"]  # đổi folder thì dự án đang có biến khỏi danh sách
        return {"may": self._may, "goi": goi, "de_xuat": x, "nen_co": may.NEN_CO, "o": next((o for o in self._may["o"] if o["o"][:2].lower() == x["goc"][:2].lower()), None)}

    def nhan_thiet_lap(self, v: dict):
        self._ranh()
        if v.get("che_do") not in caidat.CHE_DO or v.get("muc_xem") not in caidat.MUC_XEM or v.get("goi_gemini", "") not in caidat.GOI_GEMINI:
            raise LoiApi("Thiết lập không hợp lệ")
        goc = Path(str(v.get("goc") or self.cd["goc"]))
        try:
            goc.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise LoiApi(f"Không tạo được folder {goc}: {e.strerror}") from None
        moi = {**self.cd, "che_do": v["che_do"], "ban_cuoi": "nhanh", "muc_xem": v["muc_xem"], "goi_gemini": v.get("goi_gemini", ""), "goc": goc.as_posix(), "da_thiet_lap": True}
        caidat.ghi(self._f, moi)
        self.cd = moi
        self._noi_dp()
        self._doi()

    def bo_thiet_lap(self):
        self.cd["da_thiet_lap"] = True
        caidat.ghi(self._f, self.cd)

    def tim_ai(self) -> dict:
        return bo_may.chon(self.cd).tim(self.cd)

    def chi_cho_ai(self, duong: str):
        """Người dùng tự chỉ file CLI khi Mebo tìm không ra."""
        self._ranh()
        bm = bo_may.chon(self.cd)
        if Path(duong).name.lower() != bm.LENH or not Path(duong).is_file():
            raise LoiApi(f"Hãy chọn đúng file {bm.LENH}")
        moi = {**self.cd, bm.O: str(duong)}
        caidat.ghi(self._f, moi)
        self.cd = moi
        self._noi_dp()

    def dang_nhap_ai(self):
        """Mở trình đăng nhập của hãng trong cửa sổ riêng, chỉ khi người dùng bấm."""
        bm = bo_may.chon(self.cd)
        if self._dn_ai and self._dn_ai.poll() is None:
            return
        lenh = bm.lenh_dang_nhap(self.cd)
        if not lenh:
            raise LoiApi(f"Chưa cài {bm.TEN}")
        try:
            self._dn_ai = subprocess.Popen(lenh, creationflags=subprocess.CREATE_NEW_CONSOLE, cwd=Path.home())
        except OSError as e:
            raise LoiApi(f"Không mở được {bm.TEN}: {e}") from None

    def dang_xuat_ai(self):
        """Gọi lệnh đăng xuất của chính hãng rồi hỏi lại, để không báo xong khi tài khoản vẫn còn."""
        self._ranh()
        bm = bo_may.chon(self.cd)
        lenh = bm.lenh_dang_xuat(self.cd)
        if not lenh:
            raise LoiApi(f"Chưa cài {bm.TEN}")
        with self.dp._mot_minh():
            try:
                r = subprocess.run(lenh, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW, cwd=Path.home())
            except (OSError, subprocess.TimeoutExpired) as e:
                raise LoiApi(f"Không đăng xuất được {bm.TEN}: {e}") from None
            if bm.kiem(self.cd)[-1]["dat"]:
                raise LoiApi(f"{bm.TEN} chưa đăng xuất được. Thử lại sau ít phút" if r.returncode else f"{bm.TEN} vẫn dùng được vì máy này có API key. Muốn ngắt hẳn thì gỡ API key khỏi biến môi trường của Windows")
        self.dp.han_muc, self._dn_ai = {}, None
        self._doi()

    def ban_moi(self) -> str | None:
        return capnhat.ban_moi(GOC)

    def cap_nhat(self) -> str:
        try:
            with self.dp._mot_minh():  # không thay file quy trình trong lúc AI đang đọc
                return capnhat.cap_nhat(GOC)
        except capnhat.LoiCapNhat as e:
            raise LoiApi(str(e)) from None

    def tin_ban(self) -> dict | None:
        return capnhat.tin_ban(GOC, self._da_xem, self.phien)

    def da_xem_ban(self):
        self._da_xem.write_text(self.phien, encoding="utf-8")

    def mo_lai(self):
        if self.dp.dang_chay or self.dang_chep or self.dn.dang or self.bs.dang:
            raise LoiApi("Chờ AI làm xong hoặc chép, tải xong rồi hãy mở lại")
        if self.cua_so:
            subprocess.Popen([sys.executable, str(GOC / "mebo.pyw"), "--mo-lai"], cwd=GOC)
            self.dong_app("thoat")

    def mo_link(self, url: str):
        """Link nằm trong lời AI: chỉ mở trang web, và chỉ khi người dùng bấm."""
        p = urlsplit(url)
        if p.scheme not in ("http", "https") or not p.hostname or "@" in p.netloc or any(c.isspace() for c in url):
            raise LoiApi("Link này không mở được")
        webbrowser.open(url)

    def dat_bo_cuc(self, v: str):
        """Chỉ đổi cách bày màn hình, nên đổi được cả khi AI đang chạy."""
        if v not in caidat.BO_CUC:
            raise LoiApi("Bố cục không hợp lệ")
        self.cd["bo_cuc"] = v
        caidat.ghi(self._f, self.cd)

    def _ranh(self):
        if self.dp.dang_chay or self.dang_chep or self.dn.dang:
            raise LoiApi("Chờ AI làm xong hoặc tạm dừng rồi mới đổi cài đặt")

    def dat_ai(self, v: str):
        """Chọn AI có tác dụng ngay, để phần kiểm tra và đăng nhập luôn đúng AI đang chọn."""
        self._ranh()
        if v not in bo_may.BO_MAY:
            raise LoiApi("AI này chưa được hỗ trợ")
        moi = {**self.cd, "bo_may": v}
        caidat.ghi(self._f, moi)
        self.cd = moi
        self._noi_dp()
        self._doi()

    def luu_cai_dat(self, cd: dict):
        self._ranh()
        moi = {**self.cd, **{k: str(v).strip() for k, v in cd.items() if k in caidat.MAC_DINH and k not in ("ngoai", "bo_cuc", "kho", "phim", "muc_xem", "goi_gemini", "da_thiet_lap")}}
        if moi["bo_may"] not in bo_may.BO_MAY:
            raise LoiApi("AI này chưa được hỗ trợ")
        if moi["che_do"] not in caidat.CHE_DO:
            raise LoiApi("Chế độ chạy không hợp lệ")
        if moi["ban_cuoi"] not in ("nhanh", "ky"):
            raise LoiApi("Cách nén bản cuối không hợp lệ")
        for k in ("goc", "thu_vien", "skill"):
            if not Path(moi[k]).is_dir():
                raise LoiApi(f"Không thấy folder: {moi[k]}")
        caidat.ghi(self._f, moi)
        self.cd = moi
        self._xem.ffmpeg = moi["ffmpeg"]
        self._noi_dp()
        self._doi()

    def toan_man_hinh(self, bat: bool):
        """Trang chỉ phủ được trong cửa sổ, nên cửa sổ phải tự phóng ra cả màn hình."""
        if self.cua_so and bool(bat) != self._to:
            self._to = bool(bat)
            self.cua_so.toggle_fullscreen()

    def dong_app(self, kieu: str):
        if not self.cua_so:
            return
        if kieu == "thu_nho":
            self.cua_so.minimize()
        elif kieu == "thoat":
            self.dang_thoat = True
            self.hang.tat()
            self._huy.set()
            for _ in range(100):  # chờ dọn bản chép dở rồi mới đóng
                if not self.dang_chep:
                    break
                time.sleep(.1)
            self.bs.huy()
            self.dn.huy()
            if self.dp.dang_chay:
                self.dp.tat()
            self.cua_so.destroy()
