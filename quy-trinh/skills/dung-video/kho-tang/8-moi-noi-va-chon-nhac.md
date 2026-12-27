# Mối nối, đoạn nhạc và câu mở đầu

> Phần 8/8 của kho tàng editor. **Bắt buộc làm theo**, không phải tài liệu tham khảo. Khi hai chỗ nói khác nhau, xem mục "Khi các nguồn khác nhau" trong SKILL.md.

**Mức chứng cứ:** cả file này là **[đọc]**: viết lại từ tài liệu của hai skill mã nguồn mở, chưa đo từ video thật và chưa thử trên dự án của người dùng. Nguồn: **[FTE]** family-travel-editor (phim gia đình, du lịch), **[VVE]** viral-video-edit-skills (video ngắn cắt theo nhạc); link ở `nguon-da-xem.md`. Chỗ nào ghi **[suy ra]** là mình đề xuất. File 1 đến 7 có số đo từ video thật; trái nhau thì theo file đó.

## 1. Mỗi mối nối có một nhiệm vụ

Trước khi chọn kiểu chuyển, ghi mối nối này làm gì. Không trả lời được thì cắt thẳng. [FTE]

| Mối nối để | Dùng | Phải kiểm |
|---|---|---|
| Tiếp một động tác, dẫn mắt | Cắt giữa động tác | Động tác còn trọn, mắt không phải đi tìm |
| Đi giữa hai góc cùng nơi | Trượt hoặc đẩy ngắn | Hai shot cùng hướng chuyển động |
| Đi sau một vật che ống kính | Cắt lúc bị che | Vật che có thật trong footage |
| Bắc sang nơi khác, câu khác | Tiếng vào trước hoặc ra sau hình | Câu nói còn trọn |
| Báo thời gian trôi, sang chương | Dissolve hoặc tối dần | Đúng là có quãng nghỉ, không phải che chỗ thiếu cảnh |

- **Xem hướng chính của máy, bỏ qua rung nhẹ.** Đi tới mà hơi lắc ngang thì vẫn là đi tới. Xe chạy ngang không có nghĩa là máy lia ngang. [FTE]
- **Hướng của hiệu ứng phải kiểm riêng.** Hai shot cùng hướng mà hiệu ứng trượt ngược vẫn sai. Lấy hai vật đứng yên trong khung (cột, mép cửa), xem chúng chạy hướng nào trước, trong và sau hiệu ứng. Đổi chiều phải, trái, phải thì bỏ hiệu ứng. [FTE]
- **So với cắt thẳng.** Dựng thử cả hai, cùng hình cùng tiếng. Hiệu ứng không hơn thì giữ cắt thẳng. [FTE]

## 2. Bỏ đoạn máy đang tìm khung

Mỗi clip quay tay thường có các pha: bắt đầu, chuyển động có ý, chậm lại, dừng, chỉnh khung, rồi lại lia. Chỉ lấy **một cử chỉ trọn vẹn**. [FTE]

1. Cắt đuôi khi máy bắt đầu tìm khung: zoom vào rồi lùi ra, lia rồi giật lại. Người đã nói xong thì vẫn giữ đủ lâu để xem hết hình.
2. Giữ lại cú lia có chủ ý, như đi theo người. Mục tiêu không phải là máy đứng yên.
3. Đừng làm chậm hay đứng hình để giấu đoạn tìm khung. Chọn đoạn khác hoặc clip khác.
4. Người dùng chê "máy lắc, tìm khung" ở một shot thì soát lại **mọi shot** của cảnh đó.

Bạn chỉ xem ảnh tĩnh: dùng `vedit.py soi` ở một giây cuối mỗi đoạn lấy, thấy khung nhảy thì đánh dấu và nhờ người dùng xem chuyển động. [suy ra]

## 3. Một cảnh không dùng hai lần do nhầm

- **Dò trong `plan.csv`:** cùng file mà khoảng thời gian chồng nhau là lặp. Phóng to hay lật ngang không làm nó thành cảnh mới. [FTE]
- **Lặp có chủ ý thì giữ**, và ghi rõ: gieo rồi gặt, khung mở và khung kết giống nhau, đoạn dồn bằng hình đã gặp.
- Thay một trong hai chỗ thì đừng làm mất câu nói hay phách nhạc đang bám vào chỗ đó. [FTE]
- Cùng nơi nhưng shot sau cho thêm thông tin (gần hơn, có người mới, trời đổi) thì không tính là lặp. [FTE]

## 4. Nối tiếng: năm trường hợp

Hình cắt không có nghĩa là tiếng phải cắt. Xếp từng chỗ nối vào một loại rồi mới xử lý: [FTE]

| Chỗ nối | Làm |
|---|---|
| Đang nói liền, cùng một nền | Để nền chạy suốt qua chỗ cắt, không fade từng shot |
| Hai lần thu ở cùng một nơi | Chồng tiếng nền thật của hai bên. Fade vài mili giây chỉ hết tiếng "bụp", không hết đổi nền |
| Sang nơi khác, giờ khác | Cho nền cũ ra, nền mới vào có chủ ý; qua im lặng được nếu là chỗ sang chương |
| Nhạc vào hoặc ra | Giữ phách vào và đoạn kết thật. Đừng để nhạc dâng lên đúng lúc có người bắt đầu nói |
| Khoảng lặng cố ý | Giữ nguyên, đừng lấp |

- **Nhạc dưới lời nói đứng yên một mức** cho hết cả đoạn nói, không nhô lên ở mỗi chỗ ngắt câu. Khác với cách tắt hẳn nhạc cho **một** câu quan trọng ở file 3. [FTE]
- **Nhạc bỗng mất dưới lời nói:** hai lần hạ nhạc gần nhau đang cộng dồn, hoặc chính bài nhạc có khúc giữa rất nhỏ. Kiểm cả hai trước khi tăng âm lượng. [FTE]
- **Tiếng động khớp hình:** canh lúc tiếng **bắt đầu bật** vào khung hình chạm. Đầu file và đỉnh sóng thường không phải là lúc đó. Giữ đuôi ngân dù hình đã cắt đi. [FTE]
- Độ to trung bình đạt chuẩn không chứng minh chỗ nối nghe êm. Ghi mốc giây các chỗ nối khó để người dùng nghe. [FTE]

## 5. Chọn đoạn nhạc cho video ngắn

Video 15 đến 30 giây sống nhờ chọn đúng đoạn của bài. Đưa người dùng 2 hoặc 3 đoạn, kèm mốc giây và lý do. Ưu tiên theo thứ tự: [VVE]

1. **Đủ lực:** đoạn dày tiếng, không phải khúc dạo.
2. **Có chỗ lặp lại của bài:** thường là điệp khúc, người nghe dễ nhận ra.
3. **Có cú dâng rồi bung** nằm trong đoạn, để cảnh mạnh nhất rơi vào đó.
4. **Câu hát rõ nghĩa** vào trong khoảng 3 giây đầu.
5. **Cuối đoạn nối êm về đầu đoạn**, khi video cần xem lặp.

Bắt đầu ở phách 1 của ô nhịp, đừng bắt đầu giữa câu. Bạn không nghe được nhạc: `nhac.py do` chỉ đo số, người dùng nghe rồi chốt. Dự án có thu tiền thì nhạc phải rõ bản quyền.

## 6. Độ dài shot theo sức nhạc

Điểm thử cho đoạn cắt theo nhạc, tính bằng phách. Bậc 1 và bậc 5 là của **[VVE]**; ba bậc giữa là chia đều **[suy ra]**.

| Sức nhạc | Mỗi shot | Dùng hình |
|---|---|---|
| 1. Rất nhẹ | 4 đến 8 phách | Cảnh rộng, không khí, giữ lâu |
| 2. Nhẹ | 3 đến 4 phách | Chân dung, chi tiết |
| 3. Vừa | 2 phách | Việc đang làm |
| 4. Mạnh | 1 đến 2 phách | Động tác rõ, đổi nơi |
| 5. Đỉnh | nửa đến 1 phách | Hình mạnh nhất, đã gặp trước đó |

- **Hai tiếng bật cách nhau dưới 0,13 giây** thì tính là một, giữ tiếng mạnh hơn. Cắt dày hơn nữa mắt không kịp thấy. [VVE]
- **Một phách đứng yên ngay trước hoặc giữa đoạn dồn** làm đoạn dồn thấy dày hơn. [VVE]
- **Ít shot tốt thì cắt thưa.** Cắt dày cần khoảng 60 shot dùng được, thiếu thì hình lặp thấy rõ. [VVE]
- **Không theo:** VVE khuyên cắt ở mọi tiếng bật và mỗi shot một hiệu ứng mạnh. Kho tàng giữ cách của mình: động tác trúng phách, nhịp phải có chỗ thở, chỉ một, hai điều bất ngờ mỗi video.

## 7. Câu mở đầu cho video dọc

Viết 3 câu, chấm từng câu, đạt từ 4 trên 5 mới đưa người dùng chọn: [VVE]

1. **Liếc là hiểu:** đọc một lần khi đang lướt.
2. **Nói được:** người thật sẽ nhắn câu này cho bạn mình.
3. **Trúng người:** một nhóm cụ thể thấy đang nói về họ.
4. **Còn thiếu:** phải xem tiếp mới biết hết.
5. **Có lực kéo:** một con số lạ, một từ căng, hoặc một điều ngược đời.

Chi tiết lạ và cụ thể thắng câu đẹp chung chung: "3 giờ 07 sáng, cả lớp vẫn chưa ngủ" hơn "Thanh xuân là những ngày bên nhau" (ví dụ là của mình, [suy ra]). Con số và mốc giờ trong câu phải **đúng sự thật** của footage.

- **Hai dòng, hai lần hiện:** dòng 1 có ngay khung đầu, dòng 2 hiện trong khoảng 0,8 đến 1,3 giây, trúng một tiếng bật của nhạc. [VVE]
- Không áp dụng cho phim ký ức dài: ở đó tiêu đề đến sau đoạn mở (file 6).

## 8. Nối các cảnh thành một phim

- **Mỗi cảnh ghi ba điều:** người xem đã biết gì, vì sao cảnh này đến tiếp, nó trao gì cho cảnh sau. Thứ tự tên file không phải là thứ tự câu chuyện. [FTE]
- **Không phải chương nào cũng cần kết nhạc, màn đen và mở lại.** Lặp ba lần là phim bị vỡ thành nhiều clip rời. [FTE]
- **Chuyện vui cần đủ ba phần:** gài, bật, phản ứng. Thiếu một thì bỏ cả cụm hoặc tìm lại phần thiếu. [FTE]
- **Không bịa ký ức.** Điều không thấy trong hình thì hỏi người dùng, kèm ảnh cảnh đó: lúc ấy định làm gì, điều gì đổi, kết thúc ra sao. [FTE]
- Người dùng xin "chậm lại" thì cắt đuôi thừa và thêm chỗ thở. Đừng xóa cả đoạn nhạc đang cho cảnh thở. [FTE]

## 9. Soát trước khi gửi duyệt

1. Tắt tiếng: vẫn biết đang ở đâu và nhìn vào đâu?
2. Khung đầu và khung cuối khác nhau ở điều gì?
3. Sau mỗi câu nói quan trọng, có giữ phản ứng của người nghe không?
4. Có shot nào lặp mà không cho thêm thông tin? (mục 3)
5. Ba chỗ nối tiếng khó nhất ở giây nào? Ghi ra để người dùng nghe.
6. Nếu chỉ được sửa một điều thì sửa gì, và mất gì khi sửa?

Câu 1 đến 4 bạn tự trả lời bằng ảnh và `plan.csv`; phần chuyển động và âm thanh phải nói rõ là chưa kiểm được. [FTE], rút gọn từ bảng tám câu.
