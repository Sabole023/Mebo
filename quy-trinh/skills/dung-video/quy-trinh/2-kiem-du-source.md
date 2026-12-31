> **Trước khi làm:** đọc trọn `kho-tang/1-tong-quan.md`, `kho-tang/4-cac-thay-khac.md`, `kho-tang/10-goc-may-theo-y.md`; phim có thể loại Hài thêm `kho-tang/9-hai.md`; phim recap, tổng kết thêm `kho-tang/11-recap.md`. Trước cổng G2: ghi `kho-tang-ap-dung.md` và chạy `kiem_kho_tang.py G2` (cách làm ở SKILL.md).

# Giai đoạn 2: Kiểm tra đủ source (cổng G2)

Đối chiếu từng cảnh trong kịch bản với `inventory.csv` và báo cáo dạng bảng: Cảnh | Cần gì | Clip | Tình trạng (`Đủ`, `Yếu`, `Thiếu`) | Đề xuất. Mỗi địa điểm kiểm đủ nhóm: giới thiệu nơi, toàn, trung, cận, góc lạ, và cú phản ứng. Kiểm cả âm thanh, logo, font, và cảnh phụ để che chỗ cắt.

Cảnh thiếu thì đặt placeholder đúng thời lượng dự kiến rồi làm tiếp, hỏi sau:

```
python Project/Docs/vedit.py card "MISSING SC03\nCô giáo vẫy tay, 3 giây" "Converted/SC03_MISSING.mp4" --fps 30 --size 1920x1080 --sec 3 --font "C:/Windows/Fonts/arial.ttf"
```

**G2:** với mỗi cảnh thiếu, đề xuất một cách: quay lại, dùng clip khác, viết prompt tạo bằng AI (ghi rõ nhân vật, bối cảnh, ánh sáng, cỡ cảnh, chuyển động máy, tỷ lệ, thời lượng), hoặc bỏ cảnh.
