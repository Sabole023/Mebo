# Thiết kế phần 4: Kịch bản và Phân tích dạng chat

Ngày 27/12/2026. Đã duyệt ngày 27/12/2026.

## Vì sao làm

- Form "Dự án mới" hiện chỉ nhận đường dẫn tới file kịch bản. AI đọc nó rất muộn, nên thiếu cảnh nào bạn cũng biết muộn.
- Tab Phân tích hiện là một trang chữ dài, còn chỗ nhắn cho AI nằm ở cửa sổ khác.
- Mebo chưa nghe được lời nói trong clip. Auto Editor chỉ chạy nếu máy tình cờ có sẵn.

Xong phần này, bạn khai báo mọi thứ một lần ở đầu, biết ngay cảnh nào thiếu, rồi chốt phim với AI bằng cách nhắn tin.

## Tab Kịch bản

Tab đầu tiên, thay cho form "Dự án mới". Thứ tự: **Kịch bản**, Phân loại, Phân tích, Dựng phim, Chỉnh màu, Xuất file.

**1. Chọn cách bắt đầu**

- **Có kịch bản:** viết, dán, hoặc mở file Word (.docx) hay TXT.
- **Chỉ có source:** AI tự nghĩ phim. Dàn ý hiện ở tab Phân tích để bạn duyệt.

**2. AI đọc nhanh, bằng model nhẹ**

- Đoán kiểu video, cảm xúc, nơi đăng, độ dài. Thẻ AI đoán có chữ "AI". Bấm vào để đổi; thẻ bạn đã đổi thì AI không đổi lại.
- Chia kịch bản thành cảnh và so với source. Mỗi cảnh ghi **Đủ**, **Chưa chắc** hoặc **Thiếu**, kèm ảnh clip khớp.
- Nếu máy có faster-whisper, lời thoại trong kịch bản được so với lời nói thật trong clip.
- Đây là bước xem nhanh qua ảnh nhỏ nên có thể nhầm. Tab Phân tích kiểm lại kỹ hơn.

**3. Chuẩn bị**

| Ô | Chọn gì |
|---|---|
| Source | Folder hoặc file, đã sao lưu chưa |
| Font chữ | 3 gợi ý theo cảm xúc phim, cả kho font, hoặc font của bạn |
| Màu máy quay | Màu thường, S-Log3, V-Log, C-Log3, LUT của bạn, hoặc không rõ |
| Phụ đề | Nghe và chép lời, lấy từ kịch bản, file .srt, hoặc không |
| Khoảng lặng | Không cắt, Vừa, Gắt |
| Nhạc | AI gợi ý, nhạc của bạn, hoặc không |
| Yêu cầu khác | Phần mềm dựng, mức duyệt, tỷ lệ khung, ai phải có hoặc không được có, video mẫu, logo, hạn giao, dùng thương mại |

Ô viền đỏ là còn cần chọn. Những gì đọc được từ file thì Mebo điền sẵn. Đủ rồi thì nút **Xác nhận** sáng và phim qua Phân loại.

Sau khi xác nhận, bạn vẫn mở lại tab này để xem và sửa cho tới lúc dựng. Phần đã sửa được gửi kèm lần AI chạy kế tiếp.

## Tab Phân tích dạng chat

**Giữa là cuộc trò chuyện**

- AI báo ngắn, rồi hỏi từng câu. Mỗi câu có 2 đến 4 thẻ hình để bấm, thẻ AI đề xuất có nhãn.
- Trả lời xong một câu thì hiện câu kế ngay, vì AI đã soạn sẵn cả loạt. Câu trả lời gửi chung một lần nên không tốn thêm token.
- **Sửa** một câu đã chọn: chỉ câu đó mở lại, các câu khác giữ nguyên.
- Ô nhắn tin có nút biểu cảm và nút gửi. Enter để gửi, Shift + Enter để xuống dòng.
- **Sửa tin vừa gửi:** chữ trở lại ô nhắn, và AI làm theo tin mới thay cho tin cũ.
- Nhắn lúc AI đang làm thì tin nằm chờ, có nút hủy, và được gửi khi AI xong lượt.

**Phải là phim theo từng cảnh**

- Kéo để đổi thứ tự, bấm dấu nhân để bỏ cảnh. Bàn phím: Alt và mũi tên. Có Hoàn tác.
- Thứ tự bạn xếp là quyết định, AI phải dựng theo. Nếu thấy chưa ổn, AI chỉ được nói, không tự đổi.
- Trả lời hết câu hỏi thì nút **Duyệt, bắt đầu dựng** mới sáng.

**Nhắn được gì:** hỏi, hoặc yêu cầu đổi dàn ý. AI sửa dàn ý và cột cảnh đổi theo. Trong chat, AI không đụng source và không tự qua bước dựng.

Ở các tab khác, "Cửa sổ AI" dùng cùng kiểu chat nhưng vẫn chỉ hỏi đáp. Muốn sửa bản dựng thì vẫn dùng ghi chú trên phim.

## faster-whisper

Nghe lời nói và chép thành chữ, chạy ngay trên máy, không gửi âm thanh đi đâu.

- **Dùng để:** so lời thoại với kịch bản, làm phụ đề, và giúp AI cắt đúng câu.
- **Tùy chọn:** chỉ tải khi bạn chọn "Nghe và chép lời". Bấm "Tải và cài" rồi mới tải. Gỡ được trong Cài đặt.

| Máy | Tải một lần |
|---|---|
| Có card NVIDIA | Khoảng 3,1 GB |
| Không có card NVIDIA | Khoảng 1,7 GB, hoặc bản nhẹ khoảng 0,6 GB, dễ sai hơn |
| Máy của bạn | Dùng lại bản đã có, không tải gì |

**Đã đo trên máy của bạn**, giọng máy tiếng Anh, model lớn nhất:

| Cách chạy | Âm thanh | Thời gian | Kết quả |
|---|---|---|---|
| Card NVIDIA, từng đoạn | 156 giây | 10 giây | Đúng 100% số từ |
| Card NVIDIA, gộp đoạn | 156 giây | 4 giây | Giống 99% |
| Chỉ CPU | 13 giây | 7 giây | Đủ số từ |

- Khi lời bị lặp nhiều lần, cách gộp đoạn mất hơn nửa số từ. Mebo vì vậy chạy từng đoạn.
- Chưa đo tiếng Việt, giọng thật hay chỗ có nhạc nền. Whisper cũng có thể tự bịa chữ ở đoạn chỉ có nhạc, nên phụ đề luôn được đưa bạn soát trước khi gắn vào phim.

## Auto Editor

Tìm khoảng lặng trong clip có người nói. Phần mềm miễn phí, bản Windows khoảng 44 MB.

- **Máy cài mới:** bộ cài có ô "Auto Editor", tích sẵn, tải từ trang GitHub chính thức.
- **Máy đang có Mebo:** tự cập nhật rồi hiện nút "Tải và cài" ở ô Khoảng lặng.
- Mebo chỉ lấy **các mốc cắt**, không để nó xuất video. Nhờ vậy source không bị đụng và chất lượng không giảm.
- **Vừa** giữ hơi thở, **Gắt** cắt sát kiểu TikTok. Chỉ áp dụng cho clip có người nói, không cắt cảnh thường.
- Không cài thì Mebo tìm khoảng lặng bằng FFmpeg, kém tinh hơn nhưng vẫn dựng được.

## Bên trong

- `mebo/kichban.py` (mới): đọc .docx và .txt bằng thư viện có sẵn của Python, gọi AI đọc nhanh, kiểm kết quả trước khi hiện.
- `mebo/bo_sung.py` (mới): tải, kiểm và gỡ Auto Editor, faster-whisper. Chỉ tải từ GitHub, PyPI và Hugging Face, đúng phiên bản và mã SHA-256 ghi trong app. Tải dở thì tải tiếp, sai mã thì xóa file vừa tải. Đặt trong folder riêng của Mebo, không sửa Python của máy.
- `ui/kichban.js` và `ui/phantich.js` (mới): hai tab. Thẻ câu hỏi dùng lại phần đang có.
- Model nhẹ: Claude dùng Haiku; Gemini dùng ô "Gemini bước nhẹ" trong Cài đặt. Bước này chỉ được đọc, không chạy lệnh hay ghi file.
- Folder dự án được tạo khi bạn bấm "AI đọc nhanh" hoặc "Xác nhận", cần có tên và source. Trước đó bản nháp lưu trong dữ liệu riêng của app.
- Thứ tự cảnh lưu ở `Project/Docs/app/canh-phim.json`. Trước khi hiện bản dựng, app đối chiếu với thứ tự này; lệch thì báo trên màn duyệt.
- Lưu mốc và chép dự án có kèm kịch bản, cảnh và cuộc chat.
- Kịch bản và ảnh nhỏ được gửi tới hãng AI bạn chọn, như các bước hiện nay. Âm thanh không gửi, nhưng chữ chép ra thì có, để AI so với kịch bản. Điều này ghi rõ ở dấu `?`.
- **Dự án cũ mở bình thường.** Chưa có danh sách cảnh thì tab Phân tích hiện bản chữ như cũ, kèm ô chat.

## Các cách đã cân nhắc

**Cách làm tab Phân tích**

1. **Chat ở giữa, danh sách cảnh bên phải** (đề xuất). Vừa nói chuyện vừa thấy phim thay đổi.
2. **Toàn màn là chat.** Đơn giản hơn, nhưng không có chỗ kéo cảnh và phải cuộn tìm lại.
3. **Giữ trang chữ, thêm ô chat bên cạnh.** Nhanh nhất, nhưng vẫn là phần bạn đang chê.

**Cách đưa hai công cụ tới máy khác**

1. **Tải khi cần** (đề xuất). Bộ cài vẫn nhẹ, khoảng 30 MB.
2. **Gói hết vào bộ cài.** Không phải chờ về sau, nhưng ai cũng phải tải hơn 3 GB dù không dùng.

Auto Editor có sẵn chức năng chép lời, nhưng cũng phải tải model riêng. Bạn đã chọn faster-whisper nên thiết kế này chỉ dùng một công cụ cho việc đó.

## Không làm lần này

- AI viết kịch bản hộ từ đầu; đọc kịch bản PDF hoặc ảnh chụp.
- Đổi giao diện sang tiếng Anh: thuộc phần 5.
- Dịch phụ đề, tách tên người nói.
- Kéo dài hay cắt ngắn từng cảnh bằng chuột ở tab Phân tích; nhắn AI là được.

## Kiểm trước khi phát hành

- Kịch bản trống, rất dài, file Word có bảng, tên tiếng Việt, source chỉ có âm thanh.
- AI trả kết quả hỏng hoặc hết hạn mức giữa chừng: kịch bản và lựa chọn vẫn còn.
- Mất mạng khi tải, ổ đầy, file sai mã, máy không có card NVIDIA.
- AI thật làm một phim giả từ kịch bản: phát hiện đúng cảnh thiếu, giữ thứ tự bạn kéo, làm theo tin nhắn. Đo luôn token của bước đọc nhanh.
- Chép lời một đoạn tiếng Việt thật. Cần bạn cho một đoạn ngắn, và nó không rời máy.
- Dự án từ bản 0.9.1, ba cỡ cửa sổ, và làm hết bằng bàn phím.
