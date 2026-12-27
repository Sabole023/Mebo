# Giai đoạn 4: Bàn giao vào Resolve Free

Từ bản 21.1, script Python đã chuyển sang Studio, và điều khiển Resolve từ bên ngoài cũng cần Studio. Vì vậy không hứa bấm nút trong Resolve thay người dùng. Nhập file timeline thì bản Free vẫn làm được:

1. Tạo **project mới**, đặt Timeline frame rate đúng fps trong brief **trước khi** đưa media vào (sau đó không đổi được).
2. File > Import > Timeline (Ctrl+Shift+I), chọn file `.otio`. Nếu trống hoặc lỗi, thử file `.xml`. Premiere dùng `.xml`. Muốn giữ đủ tiếng stereo, mốc âm lượng, khung hình và fps thì chạy `build` với `--cho davinci` rồi mở file `.fcpxml`, tích **Use color information** để có luôn màu từng cảnh (đã đo trên Resolve 21 Free ngày 27/12/2026: lệch tối đa 4/255 sau khi gõ số Saturation).
3. Clip đỏ: chọn clip, chuột phải, Relink Selected Clips, chỉ tới folder source.
4. So tổng thời lượng và vài điểm cắt với preview.

**Dựng ở máy khác** (ví dụ trên cloud): thêm `--root "F:/TenDuAn"` vào `build`, là folder dự án trên máy người dùng. Mọi file phải nằm trong folder dự án. Gửi cả `Converted`, `Sound`, `Graphics` và timeline, giữ nguyên cấu trúc để giải nén đúng vào folder đó. Gói lớn thì chia zip dưới 450 MB.

**Không đi theo timeline** (đã ghi sẵn từng clip trong file `.bang.csv` cạnh timeline): LUT và màu, mức âm lượng, fade âm thanh, phụ đề. Luôn gửi kèm file đó và `.srt` nếu có. Title đi kèm là clip nền trong suốt; muốn sửa chữ thì thay bằng Text+ và gửi kèm nội dung, font, cỡ chữ.

**Đã thử 27/12/2026** với clip giả 12 giây: `.otio` vào Resolve 21.2.2 Free và `.xml` vào Premiere 2027 đều đủ clip, đúng vị trí, không mất file. Chưa thử với source thật, dissolve hay nhiều track hình, nên lần đầu bàn giao vẫn phải nhờ người dùng mở kiểm tra. Nếu không mở được, dự phòng là `preview --size <khung đầy đủ> --crf 16` làm bản dựng phẳng.

**Màu khi so hai phần mềm:** clip không gắn nhãn màu cho kết quả lệch nhẹ (Resolve ghi nhãn Rec.709, bản Premiere trong lần thử không ghi nhãn). Kiểm tra nhãn màu của source trước khi so màu.

Nếu người dùng báo timeline sai, xin ảnh chụp màn hình và số phiên bản Resolve trước khi đoán.
