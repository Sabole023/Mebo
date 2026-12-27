# Nhạc và nhịp cảm xúc (dự kiến 0.6.0)

Trạng thái: đã duyệt ngày 27/12/2026. Mục ghi **[đề xuất]** là lựa chọn của người thiết kế, chưa được người dùng quyết riêng.

## 1. Mục đích

Nhạc phải dẫn cảm xúc: từ thấp đi lên, tới đỉnh, rồi xuống êm, không đứt mạch. Hiện nay hình dựng xong mới ghép nhạc, quy trình chỉ tìm 3 đến 5 bài, nhạc bị cắt thành nhiều đoạn ngắn và kéo về gần cùng một độ to. Trên một bản dựng 3 phút đã đo: 5 bài thành 7 đoạn, có đoạn 4 đến 5 giây, nhạc tắt khoảng 7 giây ngay sau đỉnh.

**Xong khi:** người dùng nghe bản dựng và thấy nhạc đi cùng câu chuyện. Số đo ở mục 6 chỉ chặn lỗi rõ ràng, không thay được tai người.

## 2. Phạm vi

**Làm:** chốt nhạc trước khi dựng tinh; gợi ý ít nhất 20 bài; người dùng đưa file; 3 phương án nghe trên bản dựng thô; cắt hình theo bài đã chọn; kiểm nhạc tự động; bản xuất không nhạc; làm lại nhạc cho dự án đã dựng.

**Không làm ở phần này:** đổi giao diện toàn app và hộp câu hỏi, chế độ chỉ xem layer, xuất project sang Premiere, DaVinci, CapCut. Đó là hai phần kế tiếp.

**Không bao giờ:**
- Mebo tải nhạc bản quyền, hoặc chỉ cách lấy nhạc từ YouTube, Spotify hay gỡ khóa file.
- Đưa file nhạc của người dùng lên GitHub hoặc gửi đi nơi khác. AI chỉ nhận số đo và tên bài.
- Nói là đã nghe nhạc, hoặc khẳng định bài hợp cảm xúc khi mới có số đo.

## 3. Các cách đã xét

| Cách | Được | Mất |
|---|---|---|
| **Một bài chủ đạo, chỉ đổi khi sang chương** (người dùng chọn) | Liền mạch, vẫn đổi được không khí | Cần bài có đoạn lên và đoạn kết thật |
| Một bài cả phim | Không có mối nối | Các chương giống màu, phim dài dễ chán |
| Mỗi cảnh một bài | Từng cảnh rất hợp | Nhiều mối nối, dễ đứt cảm xúc |

Người dùng cũng đã quyết: tự nghe rồi chọn 1 trong 3 phương án; dự án cá nhân được chọn nhạc bản quyền, không bắt buộc có giấy phép rõ ràng.

## 4. Người dùng thấy gì

Trong mục **Dựng phim** có hai lần dừng để chốt nhạc. Cả hai luôn dừng, kể cả ở mức duyệt nhanh 3 chốt.

**Lần dừng 1: Chọn nhạc**

```
Chọn nhạc                                  đường cảm xúc của phim
[ thả file nhạc vào đây, hoặc chọn file ]     ╭─╮
                                          ───╯  ╰──
Hoài niệm    ▸ Tên bài, ca sĩ    "Hợp đoạn gặp lại"    Nghe ↗
             ▸ Tên bài, ca sĩ    "Dâng ở phút 2"       Nghe ↗
Vui, ấm      ▸ ...
                                          [ Dùng 4 bài này ]
```

- Ít nhất 20 bài, xếp theo cảm giác. Mỗi bài một dòng: tên, người trình bày, hợp đoạn nào, link nghe chính thức mở bằng trình duyệt.
- Người dùng thả file của mình vào; nên có 3 đến 5 bài, tối thiểu 1. Mebo **chép** vào `Sound/Music`, file gốc giữ nguyên.
- Nhận mp3, wav, m4a, aac, flac, ogg. File bị khóa hoặc hỏng thì báo tên file và lý do, các file khác vẫn dùng được.
- Nút **Gợi ý bài khác** kèm ô nói muốn cảm giác gì.
- Nút phụ **Phim này không dùng nhạc** cho phim chỉ cần tiếng thật **[đề xuất]**.
- Đã có nhạc trong `Sound/Music` hoặc khai trong brief thì bỏ qua lần dừng này.

**Lần dừng 2: Nghe 3 phương án**

- Ba thẻ lớn, mỗi thẻ có tên cảm giác hai đến bốn chữ, tên bài, và đường nhạc vẽ chồng lên đường cảm xúc.
- Bấm thẻ khác thì video chạy tiếp ở đúng giây đang xem, để so trực tiếp.
- Nút **Chọn bản này**, và **Chưa bản nào hợp** kèm ô nói chưa hợp ở đâu. Chưa hợp thì quay lại lần dừng 1, giữ các file đã có.
- Chỉ có 1 hoặc 2 bài thì ba phương án là ba cách đặt đoạn của các bài đó, và thẻ nói rõ như vậy.

**Làm lại nhạc [đề xuất]:** dự án đã có bản dựng thì mục Dựng phim có nút này. Nó bắt đầu lại từ lần dừng 1, xuất phiên bản mới và không ghi đè bản cũ. Trước đó Mebo tự lưu một mốc, rồi thay công cụ dựng cũ trong dự án bằng bản mới.

## 5. Mebo làm gì

1. **Vẽ đường cảm xúc** từ kịch bản, không có thì từ dàn ý: từng đoạn có mốc giây, cảm giác, mức 1 đến 5, và một đỉnh chính. Khoảng lặng cố ý phải ghi ở đây kèm lý do.
2. **Gợi ý bài** bằng tìm kiếm web. Mỗi bài phải có link thấy trong kết quả tìm; không có link thì bỏ, không bịa. App kiểm link còn mở được. Chưa có file thì ghi rõ là gợi ý theo thông tin, chưa đo.
3. **Đo file** ngay trên máy: nhịp, phách, độ to theo thời gian, đoạn dâng, đỉnh, đoạn lắng, đoạn kết thật. Đo không chắc thì ghi "không chắc".
4. **Ghép 3 phương án** vào một bản dựng thô nhẹ. Ba bản dùng chung hình, chỉ khác tiếng.
5. **Cắt hình theo bài đã chọn.** Đỉnh của nhạc rơi vào đỉnh câu chuyện. Độ dài shot theo bảng "sức nhạc" ở kho tàng file 8. Động tác trúng phách, không bắt mọi vết cắt trúng phách. Không cắt sang mạch khác khi đang dâng.

**Quy tắc đặt nhạc**
- Số bài tối đa: phim dưới 90 giây 1 bài; tới 2 phút 30 là 2; tới 4 phút là 3; dài hơn thì thêm 1 bài cho mỗi 90 giây **[đề xuất]**.
- Chỉ đổi bài ở chỗ sang chương, không đổi khi đang dâng hoặc trong 8 giây quanh đỉnh **[đề xuất]**. Bài cũ kết hoặc ngân ra, rồi bài mới vào ở phách 1.
- Mỗi bài một mức âm lượng chung. Không kéo từng đoạn về cùng độ to, vì làm mất lên xuống tự nhiên.
- Chỗ xuống dùng đoạn lắng và đoạn kết thật của bài, không vặn nhỏ khi nhạc đang lên.
- Có lời nói thì nhạc nhường và giữ một mức, theo kho tàng. Trong đoạn có lời thoại, tránh đặt nhạc có lời hát.

**Dự án thương mại** chỉ gợi ý nhạc có giấy phép cho phép dùng thương mại, và người dùng xác nhận quyền dùng với file tự đưa vào. Dự án cá nhân không bị chặn vì giấy phép; `licenses.csv` ghi "người dùng cung cấp".

## 6. Kiểm trước khi đưa người dùng xem

Các ngưỡng là **[đề xuất]**, sẽ chỉnh sau khi thử trên dự án thật.

| Kiểm | Không đạt khi |
|---|---|
| Nhạc tắt ngoài ý muốn | Im quá 1 giây mà đường cảm xúc không ghi là khoảng lặng |
| Đoạn quá vụn | Một đoạn nhạc dưới 20 giây, trừ đoạn kết hoặc phim dưới 60 giây |
| Đổi bài sai chỗ | Đổi khi đang dâng, hoặc trong 8 giây quanh đỉnh |
| Nhạc phẳng | Nhạc ở đỉnh không to hơn đoạn mở ít nhất 4 dB, khi đỉnh không phải khoảng lặng |
| Đỉnh lệch | Đỉnh nhạc cách đỉnh câu chuyện quá 2 giây |
| Kết cụt | Nhạc bị cắt giữa câu ở cuối phim |

Không đạt thì AI sửa tối đa 2 lần. Vẫn không đạt thì vẫn đưa xem, và nói thẳng mốc giây còn vướng. Bài vốn đều từ đầu đến cuối thì báo ngay ở lần dừng 2.

## 7. Bản xuất

Mục Xuất file có thêm `..._khong-nhac.mp4` (giữ tiếng thật và hiệu ứng) và `gan-nhac.txt`: tên bài, bắt đầu từ giây nào của bài, vào ở giây nào của video. Cách gắn nhạc trong TikTok chỉ khớp khi phim dùng một đoạn liền của một bài; nhiều đoạn thì file ghi rõ điều này. Người dùng được báo rằng đăng bản có nhạc bản quyền có thể bị tắt tiếng hoặc gỡ.

## 8. Phần kỹ thuật đã định

- Bước nhạc nằm trong G3, có trạng thái riêng (`goi_y`, `nghe`, `da_chon`), không thêm cổng G mới. Dự án cũ không có trạng thái này vẫn mở bình thường.
- Đường cảm xúc, danh sách gợi ý, số đo và phương án là file dữ liệu trong `Project/Docs/nhac/`. App đọc để vẽ, AI đọc để dựng.
- Đo và kiểm nhạc là một công cụ Python mới cạnh `vedit.py`, chỉ dùng numpy và FFmpeg đã có. Không thêm thư viện, nên bản cập nhật tự động vẫn chạy.
- Sửa quy trình và kho tàng ở các chỗ đang ghi "3 đến 5 bài" và chỗ buộc dừng khi nhạc không rõ giấy phép: tách theo cá nhân và thương mại.

**Để người làm tự chọn:** cách tính đoạn dâng, tên file bên trong, cách chuyển tiếng giữa ba phương án, chi tiết hình thẻ.

## 9. Cách kiểm chứng

- Bản nhạc giả do máy tạo, biết trước nhịp, đỉnh và đoạn kết: công cụ đo phải tìm đúng.
- Mỗi dòng ở mục 6 có một bản dựng cố ý sai phải bị bắt, và một bản đúng phải qua.
- File hỏng, file bị khóa, chỉ một bài, bài ngắn hơn phim, phim không có đỉnh rõ.
- Mở dự án cũ; làm lại nhạc mà bản cũ còn nguyên.
- Cuối cùng, người dùng nghe bản làm lại trên một dự án thật.
