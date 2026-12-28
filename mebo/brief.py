"""Brief: còn thiếu gì, và viết ra brief.md cho Claude đọc."""
import unicodedata

DE_XUAT = "de_xuat"
# (khóa, nhãn, bắt buộc, cho phép "Để Claude đề xuất")
TRUONG = [
    ("Dự án", [("ten", "Tên", True, False), ("to_chuc", "Tổ chức", False, False),
               ("phan_mem", "Phần mềm", True, False), ("muc_duyet", "Mức duyệt", True, False)]),
    ("Video", [("the_loai", "Thể loại", True, True), ("muc_dich", "Mục đích và người xem", False, True),
               ("cam_xuc", "Cảm xúc cần đọng lại", False, True), ("video_mau", "Video mẫu", False, True)]),
    ("Đầu ra", [("noi_dang", "Nơi đăng", True, True), ("ty_le", "Tỷ lệ khung", True, True),
                ("thoi_luong", "Thời lượng", True, True), ("han", "Hạn", False, False)]),
    ("Source", [("source", "Source", True, False), ("may_quay", "Màu máy quay", False, True), ("lut", "LUT của người dùng", False, False),
                ("da_sao_luu", "Source đã có bản sao lưu", True, False), ("kich_ban", "Kịch bản", False, True),
                ("voice", "Voice", False, True), ("nhac", "Nhạc", False, True), ("logo", "Logo", False, False)]),
    ("Yêu cầu", [("bat_buoc_co", "Người hoặc cảnh bắt buộc có", False, False),
                 ("khong_duoc_co", "Người hoặc cảnh không được xuất hiện", False, False),
                 ("chu", "Chữ trên hình", False, True), ("font", "Font chữ", False, True), ("phu_de", "Phụ đề", False, True), ("file_phu_de", "File phụ đề", False, False),
                 ("khoang_lang", "Khoảng lặng trong lời nói", False, False),
                 ("ngon_ngu", "Ngôn ngữ", False, True), ("thuong_mai", "Mục đích sử dụng", True, False),
                 ("ghi_chu", "Ghi chú", False, False)]),
]


# Lựa chọn bấm ở tab Kịch bản, viết thành lời cho AI
NGHIA = {
    "phu_de": {"nghe": "Nghe và chép lời bằng tieng_noi.py", "kich_ban": "Lấy lời từ kịch bản, khớp với tiếng trong phim", "file": "Dùng file .srt của người dùng", "khong": "Không làm phụ đề"},
    "khoang_lang": {"khong": "Không cắt", "vua": "Cắt vừa, giữ hơi thở", "gat": "Cắt gắt, sát lời"},
    "nhac": {"khong": "Không dùng nhạc"},
    "may_quay": {"thuong": "Màu thường (Rec.709)", "slog3": "S-Log3", "vlog": "V-Log", "clog3": "C-Log3", "lut": "Dùng LUT của người dùng", "khong_ro": "Không rõ, tự xem trên hình"},
}
CHUAN_BI = ("font", "may_quay", "phu_de", "khoang_lang", "nhac")  # tab Kịch bản hỏi thêm, dự án cũ không có


def _co_chu(x: str) -> bool:
    x = unicodedata.normalize("NFD", x.replace("đ", "d").replace("Đ", "D"))
    return any(c.isascii() and c.isalnum() for c in x)


def _trong(khoa, v) -> bool:
    if v is None or v == []:
        return True
    if isinstance(v, str):
        return not v.strip() or (khoa == "ten" and not _co_chu(v))
    return False


def thieu(b: dict) -> list[str]:
    return [k for _, ds in TRUONG for k, _, bat_buoc, de_xuat in ds
            if bat_buoc and (_trong(k, b.get(k)) or (b.get(k) == DE_XUAT and not de_xuat))]


def thieu_ho_so(b: dict) -> list[str]:
    """Còn gì phải chọn trước khi xác nhận ở tab Kịch bản."""
    kb, ra = b.get("kb") or {}, thieu(b)
    if kb.get("kieu") not in ("co", "khong") or (kb["kieu"] == "co" and not str(kb.get("chu") or "").strip()):
        ra.append("kb")
    ra += [k for k in CHUAN_BI if _trong(k, b.get(k))]
    if b.get("may_quay") == "lut" and _trong("lut", b.get("lut")):
        ra.append("lut")
    if b.get("phu_de") == "file" and _trong("file_phu_de", b.get("file_phu_de")):
        ra.append("file_phu_de")
    return ra


def khac(cu: dict, moi: dict) -> list[str]:
    """Những dòng đã đổi giữa hai lần gửi cho AI."""
    ra = []
    for _, ds in TRUONG:
        for k, nhan, _, _ in ds:
            if cu.get(k) != moi.get(k) and not (_trong(k, cu.get(k)) and _trong(k, moi.get(k))):
                ra.append(f"- {nhan}: " + ("bỏ trống" if _trong(k, moi.get(k)) else _gia_tri(k, moi[k])))
    if (cu.get("kb") or {}) != (moi.get("kb") or {}):
        ra.append("- Kịch bản: đã sửa, đọc lại Project/Docs/kich-ban.txt" if (moi.get("kb") or {}).get("kieu") == "co" else "- Kịch bản: không dùng nữa, dựng theo source")
    return ra


def _gia_tri(k, v) -> str:
    if isinstance(v, str) and v in NGHIA.get(k, {}):
        return NGHIA[k][v]
    if k == "thuong_mai":
        return ("Có thu tiền hoặc quảng cáo: không dùng tài sản _ChiCaNhan" if v
                else "Chỉ dùng cá nhân: được dùng tài sản _ChiCaNhan")
    if v == DE_XUAT:
        return "Để Claude đề xuất"
    if k == "muc_duyet":
        return "Đủ 6 chốt" if v == 6 else "Nhanh 3 chốt"
    if isinstance(v, bool):
        return "Có" if v else "Chưa"
    if isinstance(v, list):
        return "".join(f"\n  - {x}" for x in v)
    return str(v).strip().replace("\n", "\n  ")


def da_chon(b: dict) -> str:
    """Những thẻ người dùng tự chọn, để AI đọc nhanh nhận xét và đề xuất cho hợp. Bỏ thẻ do chính AI đoán."""
    bo = set(b.get("ai_the") or [])
    return "; ".join(f"{nhan}: {str(b[k]).strip()[:80]}" for _, ds in TRUONG for k, nhan, _, _ in ds
                     if k in ("the_loai", "cam_xuc", "noi_dang", "ty_le", "thoi_luong") and k not in bo and not _trong(k, b.get(k)) and b[k] != DE_XUAT)


def ghi_md(b: dict) -> str:
    dong = [f"# Brief: {b['ten']}"]
    for nhom, ds in TRUONG:
        dong += ["", f"## {nhom}"]
        dong += [f"- {nhan}: {_gia_tri(k, b[k])}" for k, nhan, _, _ in ds if not _trong(k, b.get(k))]
    return "\n".join(dong) + "\n"
