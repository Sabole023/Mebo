# 3c. Đồ họa (motion graphic)

Đọc khi phim cần tiêu đề đồ họa, số liệu, bảng tên, ảnh có khung, danh sách, trích dẫn. Mỗi cái là một dòng trong `plan.csv`, app tự vẽ, người dùng thấy và sửa được từng ô. Không tự vẽ bằng công cụ khác khi bảng đã có mẫu hợp.

## Chọn trước khi đặt

1. Chọn **một** bộ phong cách cho cả phim theo cảm xúc và người xem, ghi lý do một câu vào dàn ý. Chỉ thêm bộ thứ hai khi phim có hai không khí tách bạch.
2. Mở đúng một file của bộ đó trong `do-hoa/` để biết mười loại riêng. Không cần đọc bộ khác.

| Bộ | Mã | Hợp với | Chuyển cảnh đi cùng |
|---|---|---|---|
| Tối giản | `toi_gian` | Doanh nghiệp, hướng dẫn, số liệu, phỏng vấn, công nghệ. Chữ trơn, một màu nhấn, không nảy. | `mo`, `zoom_vao_muot`, `day_trai`; phần lớn cắt thẳng |
| Điện ảnh | `dien_anh` | Phim kể chuyện, tài liệu, kỷ niệm lắng, mở đầu lớn. Chữ có chân, hiện chậm, nhiều khoảng trống. | `toi`, `mo_sang`, `lot_sang`, `zoom_ra_muot` |
| Trẻ trung | `tre_trung` | Vlog vui, gen Z, TikTok, recap nhóm bạn. Chữ to có viền, nảy một nhịp. | `zoom_nay`, `zoom_giat`, `lan_khung`, `chop_hai` |
| Hoài cổ | `hoai_co` | Kỷ niệm, album, chuyến đi, nhìn lại một năm. Giấy, băng dính, chữ tay, chuyển động từng nấc. | `xe_giay`, `may_chieu`, `chay_cuon`, `polaroid_bay` |

## Khi nào đặt

- Mỗi cái phải làm một việc: nói ai, ở đâu, bao nhiêu, chương nào, hoặc tung một câu đùa. Hình đã nói rồi thì thôi.
- Phim kể chuyện khoảng 2 tới 4 cái mỗi phút, phim vui tới 6. Mỗi lúc một cái. Không đặt lên cảnh xúc động đang giữ mặt người, kể cả thẻ tên: giới thiệu tên người đó ở một cảnh vui trước.
- Hiện đủ để đọc hai lần, ít nhất 1,5 giây. Clip kéo dài thì phần đứng yên dài ra, lúc vào và lúc ra giữ nguyên.
- Tên, con số, ngày tháng, câu nói chỉ lấy từ kịch bản, tên file, brief hoặc câu trả lời của người dùng. Thiếu thì hỏi, không đoán.
- `giay_khen`, `nang_luong`, `binh_chon`, `nhan_dan` chỉ dùng khi thể loại có **Hài**. Phim Hài có đoạn trao giải thì dùng `giay_khen`, chừa đủ 4 giây. `chat` dùng được mọi phim nếu kịch bản có tin nhắn.
- Không để đồ họa đè phụ đề. Loại nằm thấp (`ten`, `tien_do`, `theo_doi`, `binh_luan`) đang hiện thì dời lên bằng `hinh` `y:-0.12`.

## Cách viết

```
track,file,in,out,start,fade,note,fx,chuyen,chu,kieu,hinh
V3,,0,3,4.2,,Tên Lan,,,Lan|Trưởng nhóm ăn vặt,dh:tre_trung/ten,
V3,,0,4,12,,Giới thiệu Nam,,,Hoàng Nam|người luôn đến trễ,dh:dien_anh/nhan_vat anh:../../Video%20raw/A%20roll/A2.mp4#3.4,
```

- `kieu`: `dh:bộ/loại`, rồi thêm khi cần: `nhan:ff8a00` đổi màu nhấn, cả phim dùng một màu; `tam` nền sau (`khong`, `nhe` tối nhẹ, `dac` kín), bỏ trống là theo mẫu; riêng `tieu_de`, `chuong`, `so_dem`, `chu_lon` của Điện ảnh tự có nền tối nhẹ; `td` nhanh chậm lúc hiện, 0.5 tới 2; `anh` danh sách ảnh, cách nhau bằng dấu phẩy.
- `chu`: các ô theo đúng thứ tự trong bảng, cách nhau bằng `|`. Ô nhiều dòng dùng `\n`. `*từ*` tô màu nhấn. Ô để trống thì không hiện.
- `anh`: file ảnh, hoặc `video#giây` để lấy một khung hình. Đường dẫn tính từ `Project/Docs`, dấu cách viết `%20`, dấu phẩy viết `%2C`. Khung lấy từ video log thì điền `lut` của clip đó vào cột `lut` của dòng này.
- `hinh` dời và phóng cả khối: `x:0.2 y:-0.1 co:0.8`. Khung dọc và vuông app tự xếp lại, không cần viết khác.
- Tiếng đi kèm đặt dòng riêng, tối đa một tiếng ngắn cho một cái, không phải cái nào cũng cần.

## 12 loại có ở cả bốn bộ

- `tieu_de` Tiêu đề mở phim (4 giây). Ô: Tiêu đề | Dòng phụ. Ví dụ: `Chuyến đi 2026|Một năm nhìn lại`
- `chuong` Thẻ chương (3 giây). Ô: Dòng nhỏ | Tên chương. Ví dụ: `Chương 1|Những ngày mưa`
- `ten` Bảng tên người (4 giây). Ô: Tên | Vai trò. Ví dụ: `Minh Anh|Người giữ máy ảnh`
- `noi` Địa điểm và ngày (4 giây). Ô: Địa điểm | Ngày. Ví dụ: `Đà Lạt|12 tháng 3, 2026`
- `so_dem` Số đếm chạy (4 giây). Ô: Số | Nói về gì. Ví dụ: `128|ngày làm việc cùng nhau`
- `danh_sach` Danh sách ý (nền tối nhẹ, 6 giây). Ô: Tiêu đề | Các ý, mỗi dòng một ý. Ví dụ: `Ba điều nhớ nhất|Cơn mưa ở đèo\nBữa cơm mười người\nChuyến xe muộn`
- `trich_dan` Trích dẫn (nền tối nhẹ, 5 giây). Ô: Câu nói | Ai nói. Ví dụ: `Đi cùng nhau thì đường nào cũng gần|Minh Anh`
- `khung_anh` Khung ảnh (nền tối nhẹ, 1 ảnh, 4 giây). Ô: Chú thích. Ví dụ: `Bữa cơm đầu tiên`
- `ghi_chu` Mũi tên, khoanh, gạch chân (3 giây). Ô: Ghi chú | Kiểu. Ví dụ: `nhìn chỗ này|mũi tên`
- `tien_do` Thanh tiến độ (4 giây). Ô: Nói về gì | Đã được. Ví dụ: `Đường lên đỉnh|72%`
- `chu_lon` Một hai từ thật lớn (2,5 giây). Ô: Chữ lớn | Dòng nhỏ. Ví dụ: `MƯA|lần thứ bảy trong tuần`
- `cuoi_phim` Danh sách cuối phim (nền kín, 7 giây). Ô: Tiêu đề | Mỗi dòng: vai trò: tên. Ví dụ: `Cảm ơn cả nhà|Quay phim: Minh Anh\nKịch bản: Hoàng Nam\nHậu cần: Thu Hà\nNấu ăn: Chú Tư`
