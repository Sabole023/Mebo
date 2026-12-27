# Thiết kế phần 3: tab Phân loại

Ngày 27/12/2026. Đã duyệt ngày 27/12/2026, thêm phần chia loại âm thanh theo ý bạn.

## Vì sao làm

Bạn quay nhiều clip và cần tự quyết clip nào vào phim. Hiện tab này chỉ cho xem: AI xếp nhóm, muốn đổi một clip bạn phải nhắn AI, vừa lâu vừa tốn token. Clip không sắp xếp được, và file âm thanh nằm lẫn trong lưới mà không có hình.

Xong phần này, bạn tự lướt, sắp xếp, chọn clip bằng cách bấm, và AI phải làm theo lựa chọn đó.

## Bạn sẽ thấy gì

**Bên trái, lọc:** Tất cả, Đã chọn, Không chọn, kèm số lượng.

**Phía trên, công cụ xem:**

| Nút | Có gì |
|---|---|
| Sắp xếp | Tên, Ngày quay, Độ dài, Nhóm AI xếp |
| Thứ tự | Đảo chiều: A đến Z hoặc Z đến A, cũ hoặc mới trước, ngắn hoặc dài trước. C2 đứng trước C10 |
| Chọn hết | Chọn hoặc bỏ chọn mọi clip đang hiện |
| Kiểu xem | Danh sách, Lưới nhỏ, Ảnh vừa, Ảnh lớn |

App nhớ kiểu xem và cách sắp xếp cho lần sau.

**Phía dưới, hai tab:** Video và Âm thanh, mỗi tab có bộ lọc và sắp xếp riêng.

**Bên phải:** tổng số đã chọn, bạn đã đổi bao nhiêu file so với AI, nút duyệt.

## Chọn clip

- Bấm vào clip để chọn hoặc bỏ. Giữ Shift bấm để đổi cả dải.
- Đã chọn: viền đỏ và dấu tích. Không chọn: ảnh tối đi, kèm lý do của AI như "mờ", "rung", "dự phòng".
- Mở tab ra là đã chọn sẵn theo AI, bạn chỉ sửa chỗ không ưng.
- Đang lọc mà bấm đổi một clip, clip đó ở yên tại chỗ tới khi bạn đổi bộ lọc, để không mất dấu.
- Bàn phím: phím mũi tên để di chuyển, Enter để chọn, Space để xem.

**AI làm gì với lựa chọn của bạn:**

| Clip | AI được làm gì |
|---|---|
| Bạn hoặc AI chọn | Dùng để dựng |
| AI xếp "dự phòng", bạn để yên | Chỉ lấy khi thiếu cảnh, và phải báo bạn |
| Bạn tự bỏ chọn | Không được dùng |
| AI loại, bạn để yên | Không dùng |

Lựa chọn của bạn luôn thắng, kể cả khi AI chạy lại phân loại. Không clip nào bị xóa hay di chuyển vì bỏ chọn.

## Xem và nghe

- Rê chuột trên ảnh là lướt qua 9 khung hình của clip. Ảnh này đã có sẵn từ lúc quét nên hiện ngay.
- Bấm nút phát ở góc ảnh để xem cả clip có tiếng, có nút Trước, Sau và Chọn ngay trong đó.
- Clip gốc thường nặng hoặc máy không phát trực tiếp được, nên app làm một bản nhẹ đúng lúc bạn bấm xem. Lần đầu phải chờ một chút, lần sau mở ngay. Bản nhẹ nằm trong dự án và tự xóa khi chốt phim.
- Tab Âm thanh: mỗi file có sóng tiếng, nút nghe, độ dài, dấu chọn. Sắp xếp và lọc như tab Video, có hai kiểu xem: Danh sách và Thẻ sóng tiếng. Gồm file mic rời, tiếng nền và nhạc có trong source.
- **Âm thanh chia theo loại:** Music, Soundfx, Ambience, Others. Tab mở ra là đã gom theo loại, mỗi loại một tiêu đề kèm số lượng. Vẫn đổi được sang xếp theo tên, ngày hoặc độ dài.
- Loại được đoán từ tên file, folder và nhãn AI ghi; Mebo không nghe được nội dung nên có thể đoán sai. File không đoán được, như mic cài áo, nằm ở Others. Bạn đổi loại ngay trên từng file, và lựa chọn đó thắng.
- Không có file âm thanh rời thì tab ghi rõ như vậy; tiếng trong video vẫn nghe được ở tab Video.

## Dùng được lúc nào

- **Ngay khi quét xong**, không cần đợi AI phân loại. Tiến độ thu về bên trái, clip hiện bên phải, giống tab Chỉnh màu.
- **Đổi được cho tới trước khi dựng.** Thay đổi đi kèm lần duyệt kế tiếp, không gọi AI riêng nên gần như không tốn thêm token.
- **Khi đã dựng** thì tab chỉ để xem. Muốn thay clip, bạn ghi chú trên bản dựng.

## Bên trong

- Lựa chọn của bạn lưu riêng ở `Project/Docs/app/chon.json`, chỉ gồm những file bạn đã đổi, kể cả loại âm thanh. AI không ghi vào file này.
- Lúc gửi cho AI, app ghi các thay đổi vào cột `verdict` của bảng quét và liệt kê ngắn trong lời nhắn. Quy trình `dung-video` thêm một luật: không đổi lại những file người dùng đã quyết.
- Trước khi dựng xong, app đối chiếu kế hoạch dựng với danh sách. Có clip bạn đã bỏ thì báo ngay trên màn duyệt.
- Ngày quay và cỡ khung lấy từ bảng quét sẵn có. Ảnh lớn lấy thêm ở nền, cùng cách với tab Chỉnh màu.
- Sóng tiếng dùng lại phần đang vẽ ở màn xem layer. Không thêm thư viện.
- Lưu mốc và chép dự án có kèm `chon.json`, không kèm bản xem nhẹ.
- Source chỉ được đọc.

## Các cách đã cân nhắc

1. **Chọn là quyết định, AI phải theo** (đề xuất). Bấm một cái là xong, không tốn token. Đổi lại phải viết thêm phần đối chiếu để chắc AI làm đúng.
2. **Chọn chỉ để lọc cho dễ nhìn.** Làm nhanh hơn, nhưng muốn đổi clip vẫn phải nhắn AI, nên không giải quyết được chỗ vướng.
3. **Bốn nhóm như hiện nay, kéo thả giữa các nhóm.** Chi tiết hơn, nhưng nhiều thao tác hơn và khác ý "được chọn, không được chọn" của bạn.

## Không làm lần này

- Kéo clip để tự xếp thứ tự trong phim: việc đó thuộc bước kịch bản và dựng.
- Gắn sao, đặt màu, tạo folder riêng, đổi tên file.
- Cắt đoạn đầu cuối của clip ngay trong tab này.

## Kiểm trước khi phát hành

- 300 clip giả: cuộn và đổi kiểu xem không giật, chọn hết không quá nửa giây.
- Tên tiếng Việt, tên trùng nhau ở hai folder, clip hỏng, clip dọc, source không có âm thanh, source toàn âm thanh.
- Bạn bỏ chọn một clip, AI chạy lại phân loại: clip vẫn bị bỏ.
- AI thật dựng một phim giả sau khi đổi 3 clip: bản dựng không có clip đã bỏ.
- Ba cỡ cửa sổ, chỉ dùng bàn phím, và lần xem đầu của clip 4K mất bao lâu.
