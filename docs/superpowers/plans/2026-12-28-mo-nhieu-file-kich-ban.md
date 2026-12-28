# Mở nhiều file kịch bản: kế hoạch

**Spec:** ../specs/2026-12-28-mo-nhieu-file-kich-ban-design.md. Làm trực tiếp trong phiên, soát chung ở cuối.

1. `mebo/kem/pypdf/`: pypdf 7.4.2 nguyên bản kèm LICENSE. Chỉ tiến trình con đọc PDF mới nạp.
2. `mebo/tai_lieu.py`: `doc(p: Path) -> tuple[str, str]` trả (chữ, lưu ý); lỗi là `LoiTaiLieu`. Test: `tests/test_tai_lieu.py` với file tự tạo cho docx, xlsx, csv, pptx, pdf, file hỏng, file đời cũ, PDF scan, PDF có mật khẩu.
3. `mebo/kichban.py`: `mo_cac_file(ds: list[str], kem_ten: bool) -> {"chu", "loi": [{"ten","loi"}], "luu_y": [str]}`; `co_thoai` hiểu dòng bảng; `_loi_nhan` dặn về dòng `=== Tên file ===`.
4. `api.mo_kich_ban(duong: list[str], kem_ten=False)`, `chon_file(nhieu, kich_ban)`.
5. `ui/logic.js`: `laKichBan(ten)`, `xepFile(ds)`, `noiKichBan(cu, moi)`; `ui/kichban.js`: nút trên đầu khung, hộp xếp file.

**Dễ sai:** bảng Excel không có hàng tên cột vẫn giữ đủ chữ; giờ và ngày trong Excel; hai file trùng tên; một file hỏng giữa nhiều file; chữ Việt tổ hợp trong PDF.
