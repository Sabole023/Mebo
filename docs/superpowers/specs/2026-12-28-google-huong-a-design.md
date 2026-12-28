# Chạy đúng với Google (hướng A)

**Mục đích:** người chỉ có tài khoản Google dùng được Mebo từ kịch bản tới bản cuối, không cần Claude.

**Không làm:** không viết lại quy trình cho gọn, không trộn hai hãng trong một phim, không tự bật AI credits, không đụng tới cách chạy bằng Claude.

## Đã cân nhắc

- **A. Sửa cho chạy đúng, giữ nguyên quy trình.** Ít việc nhất. Hạn mức thấp thì phim có thể phải dừng giữa chừng chờ nạp lại. **Người dùng chọn.**
- B. Bản gọn riêng cho Google. Tốn ít hạn mức hơn, nhiều việc hơn, có thể kém tinh.
- C. Google làm việc nhẹ, Claude dựng. Cần hai tài khoản.

## Sẽ làm

1. **Hạn mức**
   - Góc trên hiện "AI còn 51%", như khi dùng Claude; rê chuột vào thì thấy ngày nạp lại. Lấy từ `agy usage --json`, hỏi khi mở app và sau mỗi lượt, không tốn hạn mức.
   - Hết hạn mức: báo rõ ngày có lại. Tiến độ và câu trả lời giữ nguyên, bấm Chạy tiếp là làm nốt.
   - Còn dưới 15% mà sắp dựng hay chỉnh màu thì hỏi: chạy luôn hay để sau. (15% là số tạm, chỉnh lại sau khi đo.)
2. **Tự chọn model**
   - Việc nhẹ (đọc nhanh, phân loại, chat) dùng Gemini Helium mức vừa. Dựng và màu dùng mức cao.
   - Mebo xem danh sách model của tài khoản trước khi chọn. Không có model đó thì để Antigravity tự chọn. Người dùng đã tự ghi tên model thì theo họ.
3. **Kịch bản, chat, danh sách cảnh, phụ đề:** sửa lời giao việc cho hợp công cụ của Gemini. Đọc nhanh vẫn chỉ được đọc, không ghi file, không chạy lệnh.
4. **Nhạc:** thử xem Gemini có tìm được trang nghe nhạc không. Không được thì bỏ bước gợi ý và nói rõ: "Bản Google chưa tìm nhạc được. Thêm nhạc của bạn, hoặc dựng không nhạc." Không cho AI đoán link.
5. **Quyền chạy lệnh:** thử đưa ba quyền python, ffmpeg, ffprobe theo từng lần chạy, để người dùng khỏi sửa file. Quyền không rộng hơn hiện nay, không lưu lại, không dùng chế độ bỏ qua hỏi quyền. Antigravity không nhận thì giữ cách cũ, thêm nút chép sẵn đoạn cần dán.
6. **Lượng đọc:** chỉ bỏ phần thừa: không đọc lại file đã đọc, không mở file của bước khác. Không cắt nội dung quy trình.

## Riêng tư

Ảnh trích từ phim được gửi tới Google. Điều khoản Antigravity cho phép Google dùng nội dung để cải thiện sản phẩm, trừ khi người dùng tắt chia sẻ. Mebo ghi điều này cạnh ô chọn AI. Thử nghiệm chỉ dùng phim giả.

## Kiểm

- Kiểm thử tự động với Antigravity giả: còn nhiều, gần hết, hết giữa lượt, bị chặn lệnh, thiếu model, `agy usage` lỗi.
- Chạy thật một phim giả 20 giây, sáu clip, từ Kịch bản tới Xuất file. Ghi phần trăm hạn mức mất ở từng bước.
- Dừng việc thử khi hạn mức tuần còn 15%, để người dùng vẫn còn mà dùng. Bước nào chưa kịp thử thì ghi là chưa thử.
- Ghi số đo thật vào README. Chỉ bỏ nhãn "thử nghiệm" khi cả phim giả chạy trọn.

## Người làm tự quyết

Chữ trên nút, tên hàm, cách nhớ tạm hạn mức và danh sách model.
