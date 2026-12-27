> **Trước khi làm:** đọc trọn `kho-tang/3-dung-va-tieng-mean-tinh.md`, `kho-tang/4-cac-thay-khac.md`. Trước cổng G1: ghi `kho-tang-ap-dung.md` và chạy `kiem_kho_tang.py G1` (cách làm ở SKILL.md).

# Giai đoạn 1: Nhập và phân loại (cổng G1)

```
python Project/Docs/vedit.py scan "<source>" "Project/Docs/scan" --fps 30
```

Source ở nhiều chỗ thì ghi hết trước folder ra: `scan "<source 1>" "<source 2>" "Project/Docs/scan"`. Source chưa đổi thì chạy lại lệnh này không quét lại và giữ nguyên các cột bạn đã điền.

**Xếp source vào dự án:** quét tại chỗ trước như trên, xem ảnh, rồi viết `Project/Docs/bang.csv` gồm `file,loai,the` (`loai`: `A roll`, `B roll`, `C roll`, `SoundMic`; `the`: tên thẻ nhớ, chỉ cần khi trùng tên file). Cho người dùng duyệt bảng này rồi mới chạy:

```
python "${CLAUDE_SKILL_DIR}/scripts/tao_du_an.py" nhap Project/Docs/bang.csv .
```

Lệnh này **di chuyển** file, không chép. Khác ổ đĩa thì nó chép, so checksum, khớp mới xóa file cũ. Trùng tên hoặc thiếu chỗ thì dừng trước khi động vào file nào. Vị trí cũ của từng file nằm trong `Project/Docs/nhat-ky-nhap.csv`; `inventory.csv` tự đổi theo đường dẫn mới. Nếu source chỉ có một bản duy nhất (thẻ nhớ chưa sao lưu) thì nhắc người dùng trước khi chạy.

Kết quả quét là `inventory.csv` và một ảnh 9 khung cho mỗi clip. Ảnh quét cỡ nhỏ để đỡ tốn token. Đọc từng ảnh. **Nghi** mờ, rung, lỗi tay hoặc mặt, có người lạ, giấy tờ, biển số, tiền mặt, hoặc không đọc rõ khung hình thì soi cỡ lớn trước khi kết luận, không đoán:

```
python Project/Docs/vedit.py soi "<clip>" Project/Docs/scan/soi/<tên>.jpg --tu 3 --den 6
```

Rồi điền các cột:

- `tag`: `SC03_CoGiao_Can` (cảnh_chủ thể_cỡ cảnh: Toan, Trung, Can, DacTa, BRoll). `take`: T01, T02...
- `rotate`: 90, 180 hoặc 270 (theo chiều kim đồng hồ) nếu ảnh cho thấy clip nằm ngang mà file không báo.
- `verdict`: `chon`, `du phong`, `loai`. `reason`: `mo`, `rung`, `sai tay/mat`, `thua`, `trung`, `loi file`.

Cột `made` là ngày quay, nhưng có máy ghi giờ địa phương, có máy ghi UTC, nên lệch vài giờ là bình thường. Dùng nó để gom theo ngày hoặc sự kiện, đừng tin thứ tự từng phút.

**Lọc trước, so sau:** lượt đầu chỉ nhặt cú dùng được, giữ cả hai bản na ná. Xem hết rồi mới đặt cạnh nhau và giữ cú nhiều thông tin nhất. Hai clip khác nhau nhưng gần giống nhau là kiểu trùng dễ sót nhất.

Cột `blur` chỉ để so các take cùng cảnh (số lớn hơn là mờ hơn), không dùng làm ngưỡng loại. Rung và lỗi tay/mặt phải nhìn: khi nghi ngờ, trích 8 đến 12 khung liên tiếp quanh chỗ đó. Clip chỉ hỏng một đoạn thì giữ phần tốt và ghi giây.

Cột `flags` cho biết clip nào phải chuyển đổi trước khi lên timeline (làm ở Giai đoạn 3, chỉ với đoạn được chọn):

| Cờ | Vì sao | Cách làm |
|---|---|---|
| `h264-10bit/422`, `hevc-422/444` | Resolve Free trên Windows chỉ đọc H.264 8-bit và các profile H.265 mà Windows hỗ trợ. Dễ gặp cảnh **có tiếng mà không có hình** | `prep` |
| `vfr`, `fps ...` | fps không đều hoặc khác timeline, gây giật và lệch tiếng. Hầu hết clip điện thoại đều dính (29,98 fps) | `prep`; slow motion thì hỏi trước |
| `LOWFPS` | Quay ít frame hơn timeline. Chuyển đổi chỉ lặp frame, không làm mượt hơn | Dùng cho cảnh ngắn, ít chuyển động; báo người dùng trước |
| `HDR:...` | Đưa thẳng vào Rec.709 sẽ bị xám | Bật quản lý màu ở Giai đoạn 5, hỏi người dùng |

HEVC 10-bit 4:2:0 không bị gắn cờ, nhưng cần HEVC Video Extensions của Windows; nếu Resolve hiện "Media Offline" hoặc chỉ có tiếng thì chạy riêng `python Project/Docs/vedit.py convert clip.mov Converted/clip.mov --fps 30 --dnx`.

**G1:** gửi số file, tổng thời lượng, danh sách chọn và loại kèm lý do, các take khó chọn. Nếu người dùng muốn xem trong Resolve, dựng timeline `[SELECTS]`: xếp clip theo khối nội dung, chừa trống giữa các khối, đặt một `card` tên khối (`--alpha`) trên V5 dài bằng cả khối. Trong Resolve, tô mỗi khối một màu clip và giữ màu đó sang bản `[OFFLINE]` để biết mỗi shot đến từ đâu.
