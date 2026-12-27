# Phần 1: khung nhìn và lưu dự án (0.5.0)

**Mục đích:** người dựng nghe và xem đúng bản cần duyệt, không còn khoảng trống thừa, và lưu hoặc nhân dự án mà không mất liên kết.

**Quyết định**
- Mỗi mục có bản mặc định riêng: Xuất file lấy `Export/Final`, các mục khác lấy `Export/Preview`. Có file mới hơn thì tự chuyển.
- Điều khiển nằm trong khung video và tự ẩn. Khung ôm sát tỉ lệ video; dư từ 240 px thì hiện danh sách cảnh và ghi chú theo thời gian.
- **Lưu** tạo mốc trong `Project/Docs/app/moc`: file chữ, timeline và LUT, không có video, không có bảng token. Quay lại thì tự lưu mốc hiện tại trước và không xóa file nào. Không quay lại qua một lần di chuyển source.
- **Lưu vào** và **Lưu bản copy** cùng một cách chép: folder tạm, SHA-256 từng file, sửa đường dẫn trong file chữ, rồi mới đặt tên thật. Bản mới lấy số thứ tự tiếp theo và phiên AI mới.
- Dự án ở ngoài folder gốc được nhớ trong `caidat.json`, không lên GitHub.
- `vedit.py`: mọi mảnh ghép mang cùng nhãn màu bt709. Clip không ghi nhãn được coi là bt709.

**Cách khác đã xét**
- Dùng trình điều khiển có sẵn của trình duyệt: ít mã hơn, nhưng không có chỗ cho ghi chú và khác nhau theo bản WebView2.
- Mốc chép cả video: an toàn hơn, nhưng mỗi lần lưu tốn nhiều GB.

**Giới hạn:** file `.prproj` và `.drp` không phải file chữ nên không sửa đường dẫn được; mở ở nơi mới thì Premiere hoặc DaVinci có thể hỏi lại chỗ của file.
