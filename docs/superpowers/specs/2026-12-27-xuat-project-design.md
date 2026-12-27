# Xuất project sang Premiere, DaVinci, CapCut

## Mục đích
Người dùng muốn tự làm tiếp trong phần mềm dựng. Bấm một nút, nhận một folder gọn, mở ra có đủ layer hình và tiếng, nghe gần như bản xem thử.

**Không làm:** project CapCut sửa được từng đoạn; nhập ngược project đã sửa về Mebo; chép hiệu ứng riêng của từng phần mềm.

**Coi là hỏng nếu:** thiếu file mà không báo, âm lượng sai mà không báo, hoặc đụng vào source gốc.

## Các cách đã cân nhắc
1. **Timeline thật (người dùng chọn):** Premiere và DaVinci nhận từng đoạn cắt; CapCut nhận layer xuất sẵn.
2. Layer xuất sẵn cho cả ba: giống bản xem thử nhất, nhưng khó sửa điểm cắt.
3. Tự ghi project CapCut: định dạng không chính thức, dễ hỏng khi CapCut cập nhật.

## Người dùng thấy gì
Nút **Xuất project** nằm cạnh nút Các layer, có từ khi có bản dựng đầu tiên. Bấm vào mở một bảng:

```
Xuất project · Edit_002_C

[ Premiere ]   [ DaVinci ]   [ CapCut ]

38 file · 6,2 GB · ổ F còn 410 GB
Lưu vào  F:\...\Export\Project      [Đổi]

                              [ Xuất ]
```

- Xuất đúng bản đang xem, không phải bản mới nhất.
- Khi chạy có phần trăm và nút Hủy. Xong thì có nút **Mở folder**.
- AI đang chạy thì nút khóa, vì kế hoạch dựng có thể đang đổi.
- Không gọi AI, nên không tốn token.

## Folder nhận được
```
TenPhim_Edit_002_C_Premiere/
├─ Mở file này.xml
├─ 01 Hình/          file gốc hoặc file đã chuyển đổi mà bản dựng dùng
├─ 02 Chữ/           chữ nền trong suốt
├─ 03 Tiếng thật/    chỉ khi tiếng là file riêng
├─ 04 Nhạc/
├─ 05 Hiệu ứng/
├─ 06 Màu/           LUT và bảng ghi LUT nào cho đoạn nào
└─ Xem thử.mp4       để so
```

- Folder không có file thì không tạo. Xuất lần nữa thì thêm số ở cuối, không ghi đè.
- Mỗi file chỉ chép một lần. Hai file khác nhau trùng tên thì thêm số.
- Chép nguyên file, không cắt ngắn, để còn kéo dài được đầu cuối mỗi đoạn.
- Phân loại theo track: hình là 01; chữ (ghi chú bắt đầu bằng `CHU` hoặc tên `T01_`) là 02; A1 là 03; A2 là 04; A3 trở lên là 05. File dùng ở nhiều track thì nằm ở folder đầu tiên.

## Premiere và DaVinci
- Dùng một file XML, giữ track, điểm cắt, chuyển mờ, ghi chú. Đường dẫn trỏ vào folder mới.
- **Âm lượng** được ghi vào từng đoạn tiếng: mức chung, các mốc lên xuống, và phần tiếng vào ra nhẹ.
- **Màu không ép vào hình.** Timeline mở ra vì vậy khác màu bản xem thử cho tới khi gắn LUT. Bảng xuất nói rõ điều này khi bản dựng có LUT.
- Dời folder đi nơi khác thì phần mềm sẽ hỏi lại file; tên file không trùng nhau nên chỉ cần trỏ lại vào folder.

**Điều chưa chắc:** hai phần mềm có đọc đúng các mốc âm lượng không. Đây là việc làm đầu tiên, bằng một timeline nhỏ có tiếng chuẩn, đo sai số. Phần mềm nào lệch quá 1 dB, hoặc đoạn nào cần tăng quá mức định dạng cho phép, thì đoạn đó dùng file tiếng đã chỉnh sẵn âm lượng; file gốc vẫn nằm cùng folder.

## CapCut
Không có XML. Thêm folder `00 Kéo vào CapCut/`:

```
V1 Hình.mp4            có màu và chuyển mờ
V2 Chữ.mov             nền trong suốt
A1 Tiếng thật.wav
A2 Nhạc.wav
A3 Hiệu ứng.wav
```

Mọi file bắt đầu ở giây 0 và dài bằng phim, nên đặt cả vào đầu timeline là khớp. Âm lượng đã nằm trong file. Các folder 01 đến 05 vẫn có để thay cảnh.

**Chưa chắc:** CapCut đọc được chữ nền trong suốt dạng `.mov`. Cần CapCut cài trên máy để thử; chưa thử được thì ghi rõ là chưa thử.

## An toàn
- Source gốc chỉ được đọc.
- Trước khi chép: kiểm đủ file và đủ chỗ trống. Thiếu file thì liệt kê tên và dừng.
- Chép vào folder tạm, so khớp từng file, xong hết mới đặt tên thật. Hủy hoặc lỗi thì chỉ xóa folder tạm do chính lần xuất đó tạo.
- Bản không rõ kế hoạch dựng thì không xuất, và nói lý do. Không đoán.

## Kiểm tra
- Tự động: đủ file, trùng tên, thiếu file, hết chỗ, hủy giữa chừng, tên có dấu, nhiều phiên bản, source không đổi; mỗi mốc âm lượng trong XML đúng bảng dựng.
- Tiếng: các file CapCut cộng lại phải khớp bản xem thử trong 1 dB, trước bước chặn đỉnh.
- Thật: mở bằng Premiere và DaVinci trên máy người dùng, chỉ dùng phim giả, xin phép trước khi điều khiển màn hình.
- Giao diện: ba cỡ cửa sổ, cả Rạp phim và Bàn dựng.

## Phần để người viết mã quyết
- Mã nằm ở `mebo/xuat.py`; dùng lại phần chép và so khớp của `mebo/luu.py`, phần đọc kế hoạch và dựng timeline của `vedit.py`, và `canh.plan_cua` để tìm đúng bản.
- Không thêm thư viện mới.

Xong phần này và người dùng đồng ý thì mới phát hành 0.7.0.

## Đo thật ngày 27/12/2026
- Premiere 2027 đọc XML: đủ track stereo, chuyển mờ, chữ, mốc âm lượng, khung dọc. Tiếng lệch nhiều nhất 0,4 dB.
- DaVinci 21 đọc XML thì mọi track tiếng thành mono, đọc OTIO thì mất khung hình và fps. Bản DaVinci dùng file FCPXML, giữ được cả ba.
- DaVinci tự xếp file mono sang track mono, nên track có lẫn mono và stereo sẽ bị tách; vị trí và âm lượng vẫn đúng. Ghi chú trên clip không hiện trong DaVinci.
