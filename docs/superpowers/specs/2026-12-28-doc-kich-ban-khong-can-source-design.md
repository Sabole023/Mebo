# AI đọc kịch bản không cần source, và bảng cài, đăng nhập AI

Người dùng duyệt ngày 28/12/2026.

**Vì sao:** cần AI xem và góp ý kịch bản từ trước khi quay. Hiện bước đọc nhanh đòi source, quét source rồi mới gọi AI, và máy chưa có AI thì chỉ báo lỗi ở cuối.

**Cách đã cân nhắc**
- Chọn: tạo dự án ngay từ tên và kịch bản. Kết quả lưu cùng dự án, tắt app mở lại vẫn còn.
- Bỏ: đọc trong bản nháp. Mỗi lúc chỉ giữ được một phim, và phải chuyển kết quả sang khi tạo dự án.

**Hành vi**
1. "AI đọc kịch bản": chỉ cần tên và kịch bản, không quét source dù đã có. Trả nhận xét, danh sách cảnh (mỗi cảnh cần quay gì), đề xuất chuẩn bị. Máy quay là "Không rõ".
2. "So với source": quét source, gửi ảnh nhỏ, giữ nguyên nhận xét và tên cảnh đã chia, chỉ thêm đủ, chưa chắc, thiếu. Chưa có source thì mở hộp Source trước.
3. Đổi source thì nhận xét và cảnh còn đúng, chỉ phần so là cũ. Đổi kịch bản thì tất cả là cũ.
4. Source chỉ bắt buộc khi Xác nhận. Phim không có kịch bản vẫn cần source như trước.
5. Trước khi gọi AI (đọc, so, xác nhận), Mebo kiểm AI đang chọn. Chưa sẵn sàng thì hiện bảng: chọn Gemini hoặc Claude, nút Mở trang tải hoặc Đăng nhập, tự kiểm lại mỗi 3 giây, xong thì chạy tiếp.
6. Đăng nhập Claude: mở chính Claude Code trong cửa sổ riêng để người dùng tự chọn loại tài khoản. Mebo không thấy và không giữ thông tin đăng nhập.

**Không làm:** nhập hay lưu API key trong Mebo; tự cài AI hộ người dùng.

**Dễ sai:** kết quả lưu từ bản cũ; lỗi giữa chừng khi so thì không mất nhận xét; đóng bảng AI thì thôi kiểm; AI vừa cài mà PATH chưa đổi.
