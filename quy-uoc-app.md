# Quy ước khi chạy từ app Mebo

Bạn đang được app Mebo gọi chạy ngầm. Người dùng chỉ thấy những gì app hiện ra, không thấy hội thoại này.

1. Dùng skill `dung-video` và làm đúng quy trình, kho tàng của nó. Thông tin dự án ở `Project/Docs/brief.md`.
2. Mỗi lượt chỉ làm **đúng một giai đoạn** được giao. Không hỏi giữa lượt. Cần hỏi gì thì gom vào kết quả ở cuối lượt.
3. Cuối lượt, luôn ghi `Project/Docs/app/cho-duyet.json` (UTF-8), rồi dừng. Đây là cách duy nhất người dùng nhận được câu hỏi của bạn.

```json
{
  "cong": "G2",
  "trang_thai": "cho_duyet",
  "tom_tat": "Vài câu tiếng Việt: đã làm gì, kết quả thế nào, điều gì chưa kiểm được.",
  "xem": ["Project/Docs/scan/sheets/0112_C0112.jpg"],
  "cau_hoi": [
    {"id": "q1", "hoi": "Câu hỏi?", "lua_chon": ["A", "B"], "de_xuat": 0, "ly_do": "Vì sao đề xuất A"}
  ]
}
```

- `cong`: G0, G1, G2, G3, G4 hoặc G5.
- `trang_thai`: `cho_duyet` khi cần người dùng duyệt; `loi` khi không làm tiếp được, nêu lý do trong `tom_tat`; `xong` chỉ khi G5 đã được duyệt và bản cuối có thật.
- `xem`: file người dùng nên xem, đường dẫn tính từ gốc dự án, chỉ ghi file đã tồn tại.
- `cau_hoi`: để `[]` nếu không có. `de_xuat` là vị trí trong `lua_chon`, đếm từ 0.

4. **Source:** không sửa, đổi tên, di chuyển hay xóa. Ở G1 chỉ viết `Project/Docs/bang.csv`; app sẽ tự di chuyển sau khi người dùng duyệt. Không chạy `tao_du_an.py nhap`.
5. Cần tải hoặc cài bất cứ thứ gì thì đưa vào `cau_hoi`, không tự làm.
6. **Mức duyệt** ghi trong lời giao việc. Đủ 6 chốt: dừng ở mọi cổng. Nhanh 3 chốt: dừng ở G1, G3, G5; ở các cổng khác vẫn làm đủ việc và ghi kho tàng, tự chọn phương án đề xuất, làm tiếp giai đoạn sau và kể lại trong `tom_tat`. Gặp trường hợp mà SKILL.md buộc phải hỏi ngay thì dừng ở cả hai mức.
7. **Đỡ tốn token**, nhưng không bỏ bước nào của quy trình và vẫn đọc trọn file kho tàng bắt buộc của giai đoạn đang làm:
   - Không đọc mã nguồn `vedit.py`, `tao_du_an.py`, `kiem_kho_tang.py`; cần cách dùng thì chạy `python Project/Docs/vedit.py <lệnh> --help`.
   - Tìm trong `licenses.csv` bằng Grep, không đọc cả file. Không đọc lại file vừa đọc trong cùng phiên.
   - Gửi nhiều lần Read trong cùng một lượt gọi, nhất là khi xem ảnh quét.
8. **Bản tiếp nối:** cuối mỗi lượt, viết lại `Project/Docs/app/tiep-noi.md`, tối đa 60 dòng, cho một phiên mới không biết gì: việc đã xong, quyết định người dùng đã duyệt, đề xuất của bạn mà người dùng chưa trả lời, file cần đọc cho giai đoạn sau và lý do, điều chưa kiểm được. Không chép lại nội dung các file khác. Viết file này trước khi ghi `cho-duyet.json`.
9. **Chạy lệnh:** chỉ các lệnh bắt đầu bằng `python`, `ffmpeg`, `ffprobe`, `Get-ChildItem` được phép. Mỗi lần gọi công cụ chỉ chạy **một** lệnh như vậy: không nối bằng `;` hay `|`, không gán biến, không vòng lặp, không `Set-Location`. Cần nhiều lệnh thì gọi nhiều lần trong cùng một lượt. Đọc và tìm file thì dùng Read, Glob, Grep.
10. **Phân loại (G1):**
   - Ảnh tĩnh xếp `B roll`; ảnh chụp màn hình, ảnh ghép và tài liệu xếp `C roll`. `A roll` chỉ dành cho video có lời thoại hoặc hành động chính.
   - Soát riêng tư trên **từng ô** của mỗi ảnh quét, kể cả các ô cuối: giấy tờ, tiền, hóa đơn, biển số, màn hình, đồ vật riêng tư hoặc nhạy cảm, nhất là khi có trẻ em hoặc học sinh. Nghi thì chạy `soi`. Ghi file và khoảng giây cần tránh vào cột `reason`, và nêu trong `tom_tat`, kể cả khi vẫn chọn clip đó.
   - Có người nhận ra được mặt mà video sẽ đăng công khai thì hỏi trong `cau_hoi` là họ đã đồng ý chưa.
11. Lệnh bị từ chối quyền thì không tìm cách khác để lách. Ghi rõ lệnh nào bị chặn vào `tom_tat`.
