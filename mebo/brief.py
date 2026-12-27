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
    ("Source", [("source", "Source", True, False), ("may_quay", "Máy quay và profile màu", False, True),
                ("da_sao_luu", "Source đã có bản sao lưu", True, False), ("kich_ban", "Kịch bản", False, True),
                ("voice", "Voice", False, True), ("nhac", "Nhạc", False, True), ("logo", "Logo", False, False)]),
    ("Yêu cầu", [("bat_buoc_co", "Người hoặc cảnh bắt buộc có", False, False),
                 ("khong_duoc_co", "Người hoặc cảnh không được xuất hiện", False, False),
                 ("chu", "Chữ trên hình", False, True), ("phu_de", "Phụ đề", False, True),
                 ("ngon_ngu", "Ngôn ngữ", False, True), ("thuong_mai", "Mục đích sử dụng", True, False),
                 ("ghi_chu", "Ghi chú", False, False)]),
]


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


def _gia_tri(k, v) -> str:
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


def ghi_md(b: dict) -> str:
    dong = [f"# Brief: {b['ten']}"]
    for nhom, ds in TRUONG:
        dong += ["", f"## {nhom}"]
        dong += [f"- {nhan}: {_gia_tri(k, b[k])}" for k, nhan, _, _ in ds if not _trong(k, b.get(k))]
    return "\n".join(dong) + "\n"
