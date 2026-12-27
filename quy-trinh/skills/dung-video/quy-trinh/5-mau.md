> **Trước khi làm:** đọc trọn `kho-tang/2-mau-mean-tinh.md`, `kho-tang/4-cac-thay-khac.md`, `kho-tang/7-so-lieu-mau-va-tieng.md`. Trước cổng G4: ghi `kho-tang-ap-dung.md` và chạy `kiem_kho_tang.py G4` (cách làm ở SKILL.md).

# Giai đoạn 5: Màu (cổng G4)

Làm xong một bước cho **cả video** rồi mới sang bước sau. Hết bước 2 là đã có bản dùng được, và không sa vào tỉa một clip cả ngày. Phần lớn cách làm dưới đây học từ kênh Mean Tính.

| Bước | Làm gì | Vì sao ở đây |
|---|---|---|
| 1. Gỡ log/HDR | Đưa về Rec.709 đúng profile máy | LUT look đặt lên log chưa gỡ thì sai; gỡ tay bằng contrast làm da ngả xanh lá |
| 2. Bình thường hóa | Contrast, pivot, độ no, cân trắng, theo đúng thứ tự đó | Mọi thứ sau nhận kết quả của bước này |
| 3. Khớp shot | Sửa shot chuẩn trước, rồi khớp sáng, rồi khớp màu | Khớp vào một shot chưa đúng là nhân lỗi lên |
| 4. Sửa vùng | Da, nền quanh mặt, một màu quá gắt | Chỉ chọn vùng chính xác khi hình đã bình thường |
| 5. Look | Một look nhẹ cho cả phim, ở cấp Timeline | Đổi ý một lần là đổi hết |

Bạn làm được bước 2, 3 và look đơn giản bằng `lut` và `match`. Bước 1 và 4 cần Resolve: viết hướng dẫn theo từng shot (mốc, node, giá trị thử) để người dùng làm, đừng báo là đã xong.

**Bước 1.** Project Settings > Color Management, chọn DaVinci YRGB Color Managed, output Rec.709 Gamma 2.4, đặt Input Color Space đúng máy cho từng clip; hoặc dùng node Color Space Transform. Chọn một trong hai, dùng cả hai là gỡ hai lần. Không đoán profile. Script preview không xử lý log/HDR.

**Bước 2 và 3: đo, rồi mới nhìn.**

```
python Project/Docs/vedit.py match Project/Docs/plan.csv Export/Preview/mau_truoc.jpg --fps 30 --raw
python Project/Docs/vedit.py match Project/Docs/plan.csv Export/Preview/nhom1.jpg --fps 30 --hero 12 --shots 13,14,18
python Project/Docs/vedit.py lut Graphics/Others/LUT/SC01_trongnha.cube --exposure 0.15 --temp 0.08 --contrast 0.1 --pivot 0.45 --sat 0.05
```

Dòng đầu cho ảnh khung giữa của mọi shot kèm độ sáng trung bình (Y), khoảng tối đến sáng, độ ấm (RB), và liệt kê các cặp liền nhau bị nhảy. Khác địa điểm mà nhảy là bình thường; cùng địa điểm mà nhảy thì phải cân.

1. Nhóm clip theo địa điểm và ánh sáng. Cảnh ngoài trời hoặc nơi khác thì cân riêng, không ép giống trong nhà. Mỗi nhóm chọn một shot chuẩn (da rõ, sáng đúng) và **sửa nó trước**.
2. **Khớp sáng trước màu.** Dòng lệnh thứ hai so từng shot với shot chuẩn: đưa mức đen và mức trắng về gần nhau trước, vì trung bình bằng nhau vẫn có thể lệch chân đen. Cảnh có người thì khớp theo **khuôn mặt**, không theo tường hay nền: cắt vùng mặt của hai shot, đưa về cùng cỡ rồi mới so. Shot nhợt thường thiếu chân đen: dùng `--black` âm, đừng hạ exposure cả khung.
3. Rồi mới tới màu: `--temp`, sau đó `--tint`. Da đã khớp mà chỉ trời lệch thì sửa riêng trời trong Resolve, đừng kéo temp cả khung.
4. Điền LUT vào cột `lut` của `plan0.csv`, chạy lại `prep`, `match` không có `--raw`, rồi `preview`. Xong nhóm nào thì điền LUT và chạy `prep` ngay cho nhóm đó: app Mebo hiện cảnh trước và sau theo plan để người dùng xem trong lúc bạn làm tiếp.

| Tình trạng | Thử từ |
|---|---|
| Đã ổn, chỉ cần khớp | các giá trị trong ±0.15 |
| **Clip điện thoại gắt sẵn** (khoảng tối đến sáng đã chạm hai mép; còn lơ lửng ở giữa thì tăng contrast nhẹ) | contrast **-0.1 đến -0.25**, high -0.3, black 0.2; đừng tăng độ no theo thói quen |
| Da thiếu sáng trong nhà | exposure 0.3 đến 0.45, contrast 0.05 đến 0.1 |
| Phòng tối | exposure 0.6 đến 0.85, xem lại nhiễu ở vùng tối |
| Mù, bạc màu | contrast 0.28 đến 0.3, sat 0.2; hình tối đi thì hạ pivot |
| Lớp hiện tại nhạt cạnh ký ức đủ màu | sat -0.35 cho hiện tại, ký ức để 0 |

Giá trị chỉ là điểm thử, luôn xem lại ảnh. Nạp LUT trong Resolve: Project Settings > Color Management > Open LUT Folder, chép file vào, Update Lists, áp ở trang Color. Timeline `.fcpxml` (`--cho davinci`) đã mang sẵn màu từng cảnh: lúc nhập tích **Use color information**. Riêng độ no thì DaVinci không nhận, phải gõ số Saturation; số đó và những LUT phải áp tay (`null`) nằm trong file `.mau.json` cạnh timeline.

**Bước 4, hướng dẫn cho người dùng làm trong Resolve:**
- **Da**: cân cả ảnh trước (node riêng, Gamma đặt Linear, chỉnh Gain tới khi vật trắng hoặc xám trung tính trên parade, giữ chút ấm nếu đèn ấm). Da còn nhạt mới khoanh vùng: node riêng, Qualifier chấm vào da, bật Highlight, thu Hue/Sat/Lum tới khi áo và nền biến mất, làm mềm bằng Matte Finesse (Denoise, chút Blur). Kéo Offset rất nhẹ về đỏ nếu da tái. Kiểm bằng đường skin tone trên vectorscope, vì nền xung quanh đánh lừa mắt.
- **Look phủ lên làm hỏng da**: node sau không còn chọn trúng da nữa. Tách nhánh từ node **trước** look (Alt+P), chuột phải > Morph into Layer Mixer Node, đặt qualifier da ở nhánh **dưới**; nhánh dưới đè nhánh trên. Bình thường thì nối tiếp là đủ.
- **Mặt nổi hơn**: node với Power Window quanh mặt, Invert, kéo tối nền nhẹ, viền mềm, Track theo chuyển động.
- **Một màu quá gắt**: Hue vs Sat, neo điểm hai bên, kéo xuống ít. Cây quá xanh: Hue vs Hue đẩy nhẹ về vàng.

**Bước 5, look:**
- LUT phim hay bóp chết vùng tối. Sửa ở **trước** LUT (giảm contrast, nâng shadow và black, hạ highlight), đừng chỉ giảm độ mạnh của LUT: hết hỏng thì cũng hết chất. Sau LUT mới chỉnh sáng tổng.
- Soi da, trời, cây: ba chỗ lộ giả nhanh nhất. Đưa một dải xám qua look; ba kênh tách nhau ở đầu tối nghĩa là bóng bị ám màu.
- Chuyển node từ Clip sang Timeline thì reset ở Clip, không là áp hai lần.
- Clip kém chất lượng đi cùng clip đẹp thì cho vào khung phim cũ hoặc nền giấy để sự khác biệt thành cố ý.
- Cần Studio: khử noise hình, Film Look Creator, grain, halation, Voice Isolation, Music Remixer. Đừng viết bước nào cần chúng. Glow và Light Rays được cho là dùng được ở Free nhưng chưa kiểm trên bản 21: nếu hiện watermark thì bỏ.

Kiểm tra: "sáng đẹp" là nâng sáng chứ không tẩy trắng, đúng với mọi tông da; vùng trắng còn chi tiết; vùng đen không bệt; hai shot liền nhau không nhảy màu.

**G4:** gửi ảnh trước/sau của mỗi nhóm và 1 đến 2 hướng look, nêu hướng bạn đề xuất.
