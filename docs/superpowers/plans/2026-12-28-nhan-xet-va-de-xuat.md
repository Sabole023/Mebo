# AI nhận xét kịch bản và đề xuất phần chuẩn bị

**Người dùng muốn:** ở bước AI đọc nhanh, AI xem kịch bản thế nào trước, rồi có nút để nó đề xuất các phần chuẩn bị ở bảng bên phải.

**Cách làm:** vẫn một lần gọi AI. Câu trả lời có thêm `nhan_xet` và `chuan_bi`. Cách khác là gọi AI lần hai khi bấm nút: tốn thêm hạn mức và phải chờ, nên không chọn.

1. `kichban._loi_nhan(..., da_chon="")`: xin `nhan_xet` {tom, tot (tối đa 2), can_sua (tối đa 3)} khi có kịch bản; `chuan_bi` {ty_le, may_quay, phu_de, khoang_lang, nhac}, mỗi mục {chon, ly_do}. Kèm điều người dùng đã tự chọn.
2. `kichban.kiem`: chỉ giữ giá trị trong `DE_XUAT`; không có kịch bản thì bỏ `phu_de: kich_ban`. Thiếu hai phần này vẫn dùng được kết quả.
   - AI không đoán hãng máy quay từ ảnh nhỏ: chỉ "thuong" hoặc "khong_ro".
   - AI không chọn hộ: source, phần mềm, số lần duyệt, cá nhân hay kiếm tiền.
3. `ui/logic.js deXuat(kq, font, b)`: các dòng của hộp đề xuất; mục người dùng đã chọn khác thì không tích sẵn.
4. `ui/kichban.js`: khung nhận xét trên danh sách cảnh; nút "AI đề xuất phần chuẩn bị" ở bảng phải, chỉ khi kết quả còn đúng với kịch bản và source.

**Dễ sai:** kết quả cũ không có hai phần mới; font chỉ cho cá nhân khi phim kiếm tiền; đề xuất cần công cụ chưa tải; kịch bản vừa sửa.
