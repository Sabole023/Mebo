# Mebo 0.8.0: Tiến độ và tốc độ

Ngày 27/12/2026. Trạng thái: chờ duyệt.

## Vì sao làm
Hiện nay khi AI chạy, màn hình chỉ có sóng động, một dòng chữ và đồng hồ đếm lên. Người dùng không biết đã xong gì, còn gì, bao lâu nữa. Tab Chỉnh màu không cho thấy màu đã đổi thế nào. Xuất file là lệnh máy chậm nhất.

**Đạt khi:** nhìn một lần là biết đang làm gì, xong bao nhiêu phần trăm, còn khoảng bao lâu; thấy được từng cảnh trước và sau khi chỉnh màu; xuất file nhanh gấp đôi trở lên mà hình không kém thấy được.

## Cách đã cân nhắc

| Cách | Được | Mất |
|---|---|---|
| **A. App tự suy ra từ việc AI đang làm (chọn)** | Không tốn thêm token, chạy với cả Claude và Google, số liệu dựa trên file và lệnh có thật | Bước AI suy nghĩ không có phần trăm thật, chỉ ước lượng |
| B. AI tự báo tiến độ | Mô tả sát việc hơn | Tốn token, hay quên báo, con số do AI đoán |
| C. Chỉ đếm giờ theo lần trước | Làm nhanh nhất | Không biết đang làm gì, sai khi phim khác cỡ |

## 1. Danh sách việc có vòng tròn
- Mỗi giai đoạn có 4 đến 7 việc cố định, tên ngắn. Ba dạng: **đã xong** (vòng đầy, dấu tích), **đang làm** (vòng chạy theo phần trăm), **sắp làm** (vòng rỗng).
- Việc được tích khi có bằng chứng: file kết quả mới hơn lúc bắt đầu lượt, hoặc lệnh đã chạy xong. AI làm khác thứ tự thì vẫn tích đúng việc.
- Việc máy làm (quét, dựng xem thử, xuất) có phần trăm thật: công cụ `vedit.py` ghi số đoạn đã xong ra `Project/Docs/app/may.json`.
- Việc AI làm thì vòng chạy theo thời gian ước lượng, dừng ở 95% cho tới khi có bằng chứng.
- Nhật ký chi tiết vẫn còn, nằm sau nút "Xem nhật ký".

| Giai đoạn | Các việc |
|---|---|
| Phân loại | Quét source, Xem từng clip, Xếp nhóm, Viết bảng |
| Phân tích | Tìm câu chuyện, So cảnh đang có, Ghi cảnh thiếu |
| Dựng phim | Đọc cách dựng, Viết kế hoạch cảnh, Dựng timeline, Làm bản xem thử, Tự kiểm |
| Chỉnh màu | Đo màu từng cảnh, Chọn cảnh mẫu, Chỉnh theo cảnh mẫu, Kiểm da và mối nối |
| Xuất file | Ghép hình, Nén bản cuối, Cân âm lượng, Kiểm bản cuối |

Hai bước nhạc có danh sách riêng: tìm bài và kiểm link; đo nhạc và ghép ba phương án.

## 2. Phần trăm tổng và giờ dự kiến
- **Vòng lớn:** phần trăm của cả dự án, chỉ tính thời gian AI và máy làm. Thời gian chờ người dùng duyệt không tính. Không bao giờ tụt lùi.
- **"Còn khoảng 12 phút":** thời gian tới lần dừng kế tiếp. Dòng nhỏ bên dưới: "Cả phim còn khoảng 35 phút, chưa kể lúc chờ bạn".
- App tự ghi thời gian từng việc trên máy này, theo số clip, độ dài phim, độ phân giải và AI đang dùng. Dưới 3 lần thì hiện khoảng rộng, ví dụ "10 đến 25 phút".
- Quá giờ dự kiến thì ghi "Lâu hơn dự kiến", không để số nhảy lùi hay đứng ở 0.
- Yêu cầu sửa thêm thì cộng thời gian mới và nói rõ là lượt sửa.
- File thời gian nằm riêng trên máy, không đưa lên GitHub.

## 3. Tab Chỉnh màu có hình
- Giữa màn hình là một cảnh lớn, kéo vạch để so **trước và sau**. Phía dưới là dải mọi cảnh, cảnh đã chỉnh có dấu tích.
- Đang chạy thì cảnh nào xong hiện ảnh sau của cảnh đó. Người dùng xem được ngay, không phải chờ cả lượt.
- Bấm một cảnh để ghi chú riêng, ví dụ "da hơi xanh". Ghi chú đi theo đường ghi chú đang có.
- App tự lấy ảnh từ source và file màu, không gọi AI. Chọn 3 lần duyệt thì tab này vẫn xem lại được.
- Có nút **Xem phim** để về bản xem thử.

## 4. Đưa màu vào DaVinci
Đã hứa DaVinci là nơi làm màu chính, màu của Mebo là điểm bắt đầu.
- Bản xuất project cho DaVinci sẽ kèm màu từng cảnh ở dạng DaVinci nạp cả loạt được (CDL), để chỉnh tiếp trên từng cảnh.
- **Chưa kiểm chứng** DaVinci Free nạp được. Việc đầu tiên khi làm là thử trên project giả. Không được thì giữ như bản 0.7.0 (file LUT kèm bảng) và báo rõ, không làm cách khác khi chưa hỏi.
- CDL không chứa được mọi loại LUT. Cảnh nào lệch quá mức cho phép thì ghi trong bảng để áp LUT tay.

## 5. Tốc độ

Đo trên phim giả 60 giây, 20 cảnh, source 4K, ra 1080p, máy i5-14600K và RTX 3060:

| Phần | Nay | Cách mới | Đo được |
|---|---|---|---|
| Cắt và lên màu từng đoạn | 51 giây | Thu nhỏ trước khi lên màu, card đọc video | 20 giây |
| Nén bản cuối | 22 giây | Card NVIDIA nén | 9 đến 12 giây |
| Điểm chất lượng hình (VMAF) | 88,2 | Card NVIDIA nén | 87,6 |

- **Xuất trọn: 70 giây xuống ước khoảng 35 giây.** Đây là cộng từ các phần đo riêng, chưa đo cả chuỗi.
- **Dùng lại đoạn cũ:** đoạn nào không đổi thì không làm lại. Khóa nhận ra đoạn gồm file, giờ sửa file, điểm vào ra, màu, cỡ và fps. Sửa 1 trong 20 cảnh thì bỏ được gần hết 51 giây đầu. Kho đoạn cũ nằm trong dự án, tối đa 10 GB, tự xóa cái cũ nhất và xóa hết khi chốt phim.
- **Bản xem thử** dùng chung các cách trên.
- **Gộp lệnh:** một lệnh `vedit.py xong` dựng timeline, làm bản xem thử, kiểm lỗi và ra bảng màu, chạy song song phần nào không chờ nhau. AI bớt nhiều lượt gọi.
- **Máy quét trước:** app chạy quét source ngay khi tạo dự án, AI vào là có sẵn ảnh và bảng.
- **Phần AI suy nghĩ** không nhanh hơn nhiều. Ở lượt phân tích và dựng đã đo, phần này khoảng 17 trong 27 phút. Không cắt bước xem hình hay đọc kho tàng để lấy tốc độ.

**An toàn chất lượng**
- Không có card NVIDIA, card bận hoặc lỗi thì tự quay về cách cũ.
- Cài đặt có mục **Bản cuối**: "Nhanh" (mặc định, dùng card) hoặc "Kỹ nhất" (CPU như hiện nay). Bản xem thử luôn dùng cách nhanh.
- Mặc định "Nhanh" chỉ giữ khi điểm hình thấp hơn cách cũ không quá 1 điểm trên các cảnh thử tối, nhiều hạt và chuyển động nhanh.

## Không làm trong phần này
- Xem trực tiếp AI thao tác trong DaVinci: bản Free không cho app khác điều khiển.
- Chạy nhiều dự án cùng lúc, tự tắt máy, báo về điện thoại.
- Sắp xếp và tab âm thanh ở Phân loại (phần 3), chat và phụ đề (phần 4), tiếng Anh (phần 5).

## Thứ tự làm
1. Thử nạp màu vào DaVinci bằng project giả.
2. Tăng tốc `vedit.py`, so hình và tiếng với cách cũ.
3. Ghi thời gian, danh sách việc, phần trăm và giờ dự kiến.
4. Tab màu có hình.
5. Chạy thử trọn trên phim giả, soát một lần, rồi mới phát hành 0.8.0.

## Kiểm
- Khung hình đầu, giữa, cuối mỗi cảnh khớp cách cũ; số khung bằng nhau; tiếng lệch dưới 0,1 dB.
- Đổi một cảnh thì chỉ đoạn đó và mối nối liền kề được làm lại; đổi file nguồn hay LUT thì đoạn cũ không bị dùng nhầm.
- Rút card (giả lập không có NVENC) vẫn xuất được.
- Phần trăm không giảm trong cả lượt chạy; tắt app giữa chừng rồi mở lại vẫn đúng việc đã xong.
- Giờ dự kiến: sau 3 lần chạy phim giả, sai số trung bình dưới 30%. Không đạt thì tiếp tục hiện khoảng rộng.
- Màn chạy và tab màu ở ba cỡ cửa sổ, cả hai bố cục, dùng được bằng bàn phím.
