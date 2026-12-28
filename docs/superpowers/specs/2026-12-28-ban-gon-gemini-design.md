# Bản gọn cho Gemini, và hai chỗ lãng phí của Claude

Đã duyệt 28/12/2026. Người dùng thêm: Mebo phải đọc hết kịch bản rồi lọc đủ mục kho tàng liên quan; giữ đúng cấu trúc, tính chuyên nghiệp, định hướng nghệ thuật và các cách edit.

## Vì sao
Đo trên phim giả 6 clip: phân loại tốn 9,4% hạn mức tuần của gói Pro dùng thử. Gần nửa là đọc tài liệu và ảnh, gần nửa là chữ AI viết ra.

## Cách làm
- A. **Mebo lọc sẵn (chọn).** Giữ nguyên lời kho tàng, chỉ gửi mục hợp giai đoạn và phim. Đổi lại phải giữ một bảng chọn mục.
- B. Viết lại kho tàng bản ngắn: mất chi tiết, phải giữ hai bản.
- C. Chỉ bắt AI viết ngắn: phần đọc vẫn nặng.

## Gemini, chế độ Tiết kiệm token
1. Mebo đọc trọn kịch bản, brief, bảng cảnh của bước đọc nhanh và bảng quét source để biết phim thuộc loại nào, có gì.
2. Mỗi giai đoạn gồm: luật chung, quy trình của giai đoạn, **mục cốt lõi luôn có** (chuyện, nhịp, kiểu cắt, âm thanh, mối nối, tự soát), **mục hợp phim** kèm lý do, và **mục lục phần còn lại** để AI mở thêm tối đa 3 mục.
   - **Preset theo thể loại** (15 loại) chỉ là nền. Thể loại người dùng chọn quyết định nhóm; kịch bản chọn trong nhóm, thêm nền phụ, thêm bớt mục. Tính lại ở mỗi giai đoạn, không nhớ lựa chọn cũ. Loại nào kho tàng chưa đo thì nói rõ.
3. Tất cả nằm trong lời giao việc. Bản lưu ở `Project/Docs/app/huong-dan-G*.md`.
4. AI viết ngắn: mỗi file kho tàng 1 đến 2 dòng, bản tiếp nối tối đa 25 dòng.
5. Cổng duyệt, luật source, soát riêng tư, `kiem_kho_tang.py` giữ nguyên.
6. "Chất lượng cao nhất", hoặc kho tàng riêng của người dùng thiếu mục trong bảng chọn: đọc đủ như trước.

## Cả hai AI
- Nghỉ quá 55 phút, phiên đã lớn, lượt trước đã xong: mở phiên mới từ `tiep-noi.md`. Lượt bị ngắt giữa chừng và tin nhắn thì vẫn nối phiên cũ.
- Chốt nhạc xong: dựng ở phiên mới.

## Không làm
Không cắt kho tàng của Claude. Không thêm nút.
