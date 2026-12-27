# Kịch bản và Phân tích dạng chat: kế hoạch làm

**Mục tiêu:** tab Kịch bản thay form Dự án mới, tab Phân tích thành chat có danh sách cảnh, thêm Auto Editor và faster-whisper tải khi cần.

**Thiết kế:** `docs/superpowers/specs/2026-12-27-kich-ban-va-chat-design.md`

**Cách làm:** một phiên làm hết, kiểm thử viết trước, soát tổng một lần ở cuối. Hỏi người dùng trước khi phát hành.

## Ràng buộc

- Chỉ thư viện chuẩn của Python trong app; trang không tải gì từ ngoài; chữ của AI đưa vào trang bằng `textContent`.
- Tải phần bổ sung chỉ khi người dùng bấm, đúng địa chỉ và SHA-256 trong `mebo/bo-sung.json`.
- Bước đọc nhanh chỉ được đọc trong folder dự án, không chạy lệnh, không ghi file.
- Dự án từ 0.9.1 mở và chạy như cũ.

## Các phần

1. `mebo/kichban.py`: đọc docx, txt; gom ảnh có đánh số; gọi AI nhẹ; kiểm kết quả; danh sách font. Kiểm: `tests/test_kichban.py`.
2. `mebo/brief.py`, `mebo/dieuphoi.py`: `tao(b, nhap=True)`, `sua_ho_so`, `xac_nhan` (bỏ qua G0, vào G1), phần đã đổi gửi kèm lượt sau. Kiểm: `tests/test_ho_so.py`.
3. `mebo/bo_sung.py`, `mebo/bo-sung.json`: tải tiếp, kiểm mã, giải nén, gỡ, tìm bản có sẵn; ô chọn trong bộ cài. Kiểm: `tests/test_bo_sung.py` với máy chủ giả.
4. `scripts/tieng_noi.py`: `lang` (mốc cắt), `nghe` (chép lời), `srt` (theo plan), `gan` (lớp phụ đề trong suốt). Kiểm: `scripts/test_tieng_noi.py`.
5. `mebo/canhphim.py`: `canh-phim.json`, đổi thứ tự, bỏ, hoàn tác, đối chiếu với plan. Kiểm: `tests/test_canhphim.py`.
6. Chat ở G2 sửa được dàn ý; tin chờ, hủy, sửa tin vừa gửi; soát phụ đề trước khi qua G3. Kiểm: `tests/test_chat.py`.
7. `quy-uoc-app.md`: luật cho AI về các file trên.
8. `ui/kichban.js`, `ui/phantich.js`, CSS. Xem ở 1440x860, 1280x760, 1100x680, và chỉ dùng bàn phím.
9. Chạy toàn bộ kiểm thử, chạy AI thật trên phim giả, soát tổng.

## Chỗ dễ hỏng cần có kiểm thử

- Word có bảng, file rỗng, file quá lớn, txt mã hóa cũ.
- AI trả chữ thay vì JSON, số clip không có thật, hết hạn mức: giữ nguyên thứ người dùng đã nhập.
- Mất mạng giữa chừng, sai mã, ổ đầy, bấm hủy.
- Tin nhắn gửi lúc AI đang chạy, rồi người dùng tạm dừng.
- AI viết `canh-phim.json` hỏng trong lúc chat: trả lại bản trước.