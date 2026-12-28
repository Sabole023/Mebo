# Mở nhiều file kịch bản

**Mục đích:** dùng luôn tài liệu đã soạn (của mình hoặc của khách), khỏi chép dán. Một phim có thể có nhiều file, ví dụ lời thoại ở Word và danh sách cảnh ở Excel.

**Không làm:** đọc chữ từ PDF scan hoặc ảnh; mở file đời cũ .doc, .xls; lấy hình trong tài liệu; đọc file có mật khẩu.

## Đã cân nhắc

Nhiều file (**người dùng chọn**): chọn một lần, nối theo thứ tự, ghi tên từng file. Một file: gọn hơn nhưng phải tự gộp trước.

Cách đọc PDF:
- **A. Kèm thư viện pypdf trong app** (đề xuất): 0,4 MB, giấy phép BSD, đọc ngay trên máy, bản cũ tự cập nhật được.
- B. Khai báo thành thư viện phải cài: ai cũng phải tải bộ cài mới và cài đè.
- C. Gửi PDF cho AI đọc: tốn hạn mức, file rời máy trước khi người dùng xem lại chữ.

## Sẽ làm

1. **Nút "Chọn file"** nằm trên đầu khung viết, luôn thấy. Thả file vào tab cũng được. File kịch bản không còn bị nhầm là source.
2. **Dạng file:** Word (.docx), PDF, Excel (.xlsx, .xlsm), CSV, PowerPoint (.pptx), TXT, MD. File .doc, .xls: báo cách lưu lại thành .docx, .xlsx.
3. **Hộp xếp file** hiện khi chọn từ hai file, hoặc khi khung đã có chữ: danh sách file xếp sẵn theo tên, có nút lên, xuống, bỏ. Khung đã có chữ thì chọn "Nối vào sau" hoặc "Thay hết". Một file và khung trống thì mở thẳng.
4. **Chữ ghép lại:** mỗi file bắt đầu bằng một dòng `=== Tên file ===`; chỉ một file thì không có dòng này. AI đọc nhanh được dặn: đây là tên file, không phải cảnh; các file bổ sung cho nhau, cùng một cảnh thì gộp.
5. **Excel, CSV:** mỗi hàng một dòng dạng `Cảnh: 1 | Lời thoại: ... | Thời lượng: 5s`, tên cột lấy từ hàng đầu có chữ ở ít nhất hai ô. Bỏ hàng trống và sheet ẩn. Nhiều sheet thì ghi tên sheet. Ngày giờ hiện như ngày giờ, công thức lấy kết quả đã lưu.
6. **PDF:** lấy chữ từng trang. Trang nào không có chữ thì báo "PDF này là ảnh scan, chưa đọc được"; chỉ thiếu vài trang thì vẫn mở và nói trang nào trống.
7. **Một file hỏng không làm hỏng các file khác:** app mở phần đọc được và nêu tên file không đọc được.
8. **Giới hạn:** mỗi file 30 MB, tối đa 20 file, tổng 200.000 chữ như hiện nay. File lạ bị chặn khi giải nén quá lớn hoặc đọc quá lâu.

## Riêng tư

Đọc file ngay trên máy, không sửa file gốc, không chép file vào dự án. Chỉ chữ trong khung được gửi cho AI, sau khi người dùng bấm.

## Phát hành

Đi chung với phần sửa Cài đặt Gemini trong bản 0.11.0. Hỏi lại trước khi phát hành.
