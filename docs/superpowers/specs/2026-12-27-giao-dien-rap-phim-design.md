# Thiết kế: giao diện Rạp phim (Mebo 0.7.0)

Ngày 27/12/2026. Trạng thái: chờ duyệt.

Chỗ ghi **[đề xuất]** là tôi tự quyết, người dùng chưa nói tới.

## Vì sao làm

Người dùng nói: nút nhỏ và dàn hàng nên không ai để ý; phần hỏi nhiều chữ, chồng lớp, đọc ngán; muốn một nút để chỉ thấy các layer rồi quay lại như cũ; muốn câu hỏi giống trò chơi lựa chọn.

Soi các màn hiện tại thấy bốn nguyên nhân:

1. Cột phải chứa cả tóm tắt, câu hỏi, ghi chú và nút, nên phải cuộn trong một khung hẹp.
2. Mở timeline, Hỏi Claude, Mở folder, Hiện chữ và âm thanh đều là chữ xám nhỏ.
3. Danh sách cảnh cạnh phim dọc lặp lại dải cảnh ở dưới.
4. AI viết câu hỏi và lựa chọn dài, vì quy ước chưa giới hạn số chữ.

## Các hướng đã cân nhắc

| Hướng | Được | Mất |
|---|---|---|
| **A. Rạp phim (đã chọn)** | Phim lớn nhất, nút lớn hai bên, màn hình thoáng | Xem layer phải bấm một nút |
| **B. Bàn dựng (tùy chọn trong Cài đặt)** | Layer luôn hiện | Phim nhỏ hơn, nhiều thứ cùng lúc |
| C. Từng màn | Rất ít lựa chọn mỗi lúc | Phim nhỏ nhất, nút phụ chìm |

## Luật chung cho mọi màn

- Mỗi màn có **đúng một nút đỏ**, là việc cần làm tiếp theo. Nút phụ màu xám. Không còn hành động nào là chữ xám trơn.
- Nút hành động cao ít nhất 44px, có hình và chữ. Chữ nhỏ nhất 14px.
- Giữ đen đỏ, Be Vietnam Pro và logo. Lời giải thích dài nằm trong dấu `?`.
- Thanh trên: tên dự án, nút **Lưu** (mở ra Lưu mốc, Lưu vào nơi khác, Lưu bản copy), nút **Mở folder**, hạn mức AI, Cài đặt. Ctrl+S vẫn chạy.
- Năm mục ở đáy giữ nguyên. Ô sáng của mục đang xem chỉ trượt khi người dùng bấm; mở dự án khác hoặc đổi cỡ cửa sổ thì nằm đúng chỗ ngay, không trượt qua mục khác.
- Dùng được ở cửa sổ 820 x 560, bằng bàn phím, và tôn trọng cài đặt giảm chuyển động của Windows.

## Dựng phim, Chỉnh màu, Xuất file

Phim ở giữa, to hết mức chỗ trống cho phép. Dải cảnh chạy suốt chiều ngang bên dưới, có số ghi chú. Bỏ danh sách cảnh bên cạnh phim.

**Trái, các nút lớn:**

| Nút | Làm gì |
|---|---|
| Ghi chú | Dừng phim và mở ô ghi tại giây đang xem (phím M) |
| Xem layer | Mở màn chỉ có layer (phím V) |
| Làm lại nhạc | Chỉ ở Dựng phim, như bản 0.6.0 |
| Claude | Một cửa sổ: lời Claude báo cáo ở trên, hỏi đáp ở dưới. Có chấm đỏ khi có lời mới chưa đọc |
| Mở trong Premiere | Mở timeline; tên đổi theo phần mềm của dự án. Chưa có timeline thì không hiện |

**Phải, hai nút quyết định:**

- Nút đỏ đổi theo tình huống: **Trả lời câu hỏi (2)**, rồi **Duyệt bản dựng**. Có ghi chú chưa gửi thì là **Sửa theo 2 ghi chú**, và nút xám thành **Duyệt, không sửa**.
- Nút xám **Cần sửa** mở tấm lớn gồm danh sách ghi chú (bấm để tua tới, xóa được) và một ô nhắn thêm.
- Lỗi hoặc cảnh báo hiện thành một dòng rõ phía trên hai nút, không giấu trong cửa sổ Claude.

Có nhiều bản dựng thì một nút nhỏ phía trên phim ghi "Bản 2, mới nhất" để đổi bản.

## Chọn bố cục trong Cài đặt

Người dùng yêu cầu thêm: Cài đặt có mục **Bố cục** với hai thẻ có hình, chọn một trong hai.

- **Rạp phim** (mặc định): như phần trên.
- **Bàn dựng:** phim bên trái, các nút việc và hai nút quyết định bên phải, mọi layer luôn hiện ở nửa dưới. Vẫn có nút Xem layer để phóng layer ra trọn cửa sổ.
- Áp dụng cho Dựng phim, Chỉnh màu và Xuất file. Các màn khác giống nhau ở cả hai bố cục.
- Bấm thẻ là lưu ngay, đổi được cả khi AI đang chạy, vì chỉ đổi cách hiển thị. Lưu theo máy, dùng cho mọi dự án.
- Cùng nút, cùng tên, cùng phím tắt ở cả hai bố cục.
- Cửa sổ quá thấp cho Bàn dựng: các nút việc thu về chỉ còn hình (rê chuột thấy tên), khu layer cuộn dọc; phim không thấp hơn 160px và không nút nào chồng nhau.

## Chỉ xem layer

- Các layer chiếm trọn cửa sổ, kể cả thanh trên và năm mục. Nút đỏ **Quay lại phim** ở góc trái; phím Esc cũng quay lại. Phim về đúng giây, đúng trạng thái đang chạy hay dừng.
- Mỗi track một hàng, có hình và tên dễ hiểu (Chữ, Hình, Hình chồng, Tiếng thật, Hiệu ứng, Nhạc) kèm mã V2, A3. Không gộp và không bỏ track nào. Nhiều track quá thì cuộn dọc, hàng thấp nhất 28px.
- Track hình có ảnh cảnh. Track tiếng có hình sóng thật, và đường mức nhạc lên xuống theo cột `muc`.
- Phát, tua, phóng to và thu nhỏ theo chiều ngang. Bấm một đoạn thì hiện tên file, độ dài, chỗ bắt đầu.
- Chỉ để xem, không kéo sửa. Muốn sửa thì ghi chú hoặc mở Premiere.
- Hình sóng do FFmpeg đọc một lần rồi lưu trong `Project/Docs/app`. Không đọc được thì hàng đó là thanh trơn. **[đề xuất]**

## Câu hỏi kiểu trò chơi

- Bấm nút đỏ thì mở trọn cửa sổ, **mỗi lần một câu**: tên câu hỏi lớn, vạch tiến độ, tối đa 4 thẻ lớn cộng thẻ **Ý khác**.
- Thẻ có hình lớn, tên và một dòng phụ. Thẻ AI đề xuất có nhãn **Claude chọn**. Thẻ có link thì có nút **Nghe thử** hoặc **Xem thử** riêng.
- Bấm thẻ hoặc phím số là chọn và tự sang câu sau. Có nút quay lại câu trước. Câu cuối xong thì về phim.
- **Để Claude chọn hết:** dùng mọi đề xuất. Câu nào Claude không có đề xuất thì vẫn hiện ra để hỏi.
- Câu không có lựa chọn thì là một ô gõ lớn, có nút **Bỏ qua**.
- Chọn thẻ **chưa gửi gì cho AI**. Chỉ khi bấm Duyệt hoặc gửi yêu cầu sửa thì câu trả lời mới đi. Trước đó mở lại để đổi được.
- Duyệt chỉ mở khi đã xem hết câu hỏi (người dùng đã đồng ý). Trước đây đề xuất được tự chọn sẵn nên có thể duyệt mà chưa đọc câu nào.

**AI phải viết ngắn hơn.** Quy ước cho AI thêm:

| Trường | Giới hạn |
|---|---|
| `hoi` | Tối đa 8 chữ, một câu, một việc |
| `lua_chon` | Tối đa 4 lựa chọn, mỗi cái tối đa 4 chữ |
| `phu` (mới) | Một dòng cho mỗi lựa chọn, tối đa 7 chữ |
| `hinh` (mới) | Mỗi lựa chọn một ảnh trong dự án, hoặc số giây trong bản dựng để lấy hình |
| `link` (mới) | Trang nghe hoặc xem thử của lựa chọn đó |
| `them` (mới) | Phần giải thích dài, chỉ hiện khi bấm `?` |
| `tom_tat` | Tối đa 3 câu ngắn |

Các trường mới không bắt buộc. Câu hỏi cũ hoặc AI viết dài thì vẫn hiện đủ, chữ tự nhỏ lại. Không có hình thì thẻ dùng chữ lớn, không bịa hình. Ảnh sai đường dẫn hoặc nằm ngoài dự án thì bỏ.

## Các màn khác

- **Dự án:** mỗi phim là một tấm bìa lớn lấy hình từ chính phim, có nhãn trạng thái. Phim cần bạn làm gì thì nhãn đỏ và đứng trước.
- **Dự án mới:** vẫn một trang, ô thả source lớn hơn, các lựa chọn thành nút to. **[đề xuất]**
- **Phân loại:** các nhóm (Dùng, Dự phòng, Loại) là nút lớn bên trái kèm số lượng; ảnh cảnh lớn hơn ở giữa; duyệt bên phải. Việc xác nhận đã sao lưu chuyển vào hộp xác nhận ngay trước lúc di chuyển source.
- **Phân tích:** lời Claude chữ lớn ở giữa, ảnh bên dưới, duyệt bên phải.
- **Đang chạy, tạm dừng, lỗi:** một thông báo lớn ở giữa và một nút đỏ. Nhật ký vẫn mở được.
- **Chọn nhạc, nghe 3 phương án:** giữ cách làm của 0.6.0, đổi nút và thẻ cho cùng kiểu.
- **Hỏi, xác nhận, cài đặt:** cùng cỡ nút và khoảng cách mới.

## Không làm trong bản này

- Xuất project sang Premiere, DaVinci, CapCut: việc C, làm ngay sau. Bản này không đặt nút giả.
- Vòng tiến độ, phần trăm, giờ dự kiến, dựng nhanh hơn, trang màu có hình: phần 2.
- Sắp xếp, lọc, tab âm thanh ở Phân loại: phần 3. Kịch bản: phần 4. Tiếng Anh: phần 5.
- Kéo sửa layer trong Mebo. Thêm thư viện ngoài.

## An toàn

- Mọi chữ của AI vẫn được đưa vào như chữ thường, không phải mã. Link chỉ mở khi bấm.
- Di chuyển source vẫn luôn hỏi. Các bước xác nhận hiện có không bị bỏ.
- Dự án của 0.6.0 trở về trước mở được ngay, không phải đổi gì.

## Cách kiểm

- Dự án giả cho mọi màn và trạng thái, ở 2000x1050, 1240x780 và 820x560, phim dọc và ngang, cả hai bố cục: không tràn, không chồng, không lỗi.
- Câu hỏi: có hình, không hình, rất dài, không lựa chọn, không đề xuất, ảnh hỏng, dữ liệu kiểu cũ.
- Layer: plan có 3 và 20 track, thiếu file, có và không có `muc`; vào ra giữ đúng giây.
- Chạy AI thật một lượt để xem câu hỏi có ngắn đúng giới hạn không.
- Xem trong cửa sổ Mebo thật trước khi phát hành.

## Để người làm tự quyết

Cách chia file `ui/`, tên hàm, thời lượng chuyển động, hình vẽ của biểu tượng.
