# Mean Tính: chỉnh màu từng bước

> Phần 2/8 của kho tàng editor. **Bắt buộc làm theo**, không phải tài liệu tham khảo. Khi hai chỗ nói khác nhau, xem mục "Khi các nguồn khác nhau" trong SKILL.md. "Mình" là Claude đã xem và ghi lại các video này.

Tám bài màu của Mean Tính, viết lại thành quy trình làm theo được. Các con số được đọc trên màn hình trong video, chỉ đúng với cảnh của anh ấy: dùng làm điểm bắt đầu rồi nhìn scope mà chỉnh.

## 1. Quy trình màu cơ bản trong Resolve

Nguồn: [Chỉnh màu cơ bản](https://youtu.be/PDLRea610Mg), quay bằng Resolve 18.6. Đây là bài nên học đầu tiên.

**Ý chính:** làm xong một bước cho cả video rồi mới sang bước sau. Dừng ở bước 1 là video đã dùng được. Lỗi anh ấy cảnh báo ở [12:40](https://youtu.be/PDLRea610Mg?t=760) là ngồi tỉa một clip cả ngày trong khi các clip khác chưa đụng tới.

### Chuẩn bị

1. Vào trang Color, đóng Gallery và timeline thu nhỏ, chỉ giữ Clips và Nodes cho rộng chỗ.
2. Nhớ rằng trang Color hiện clip nằm trên cùng tại vị trí đầu phát ([0:56](https://youtu.be/PDLRea610Mg?t=56)). Chỉnh mà không thấy đổi thường là do đang chọn nhầm lớp.
3. Bật loop để hình chạy lặp khi chỉnh, vì ảnh đứng yên dễ đánh lừa mắt.
4. Hiểu node: tín hiệu đi từ trái sang phải, node sau nhận kết quả của node trước ([2:17](https://youtu.be/PDLRea610Mg?t=137)). Vì vậy thứ tự node làm đổi kết quả.

### Bước 1. Đưa hình về bình thường

Xem từ [3:51](https://youtu.be/PDLRea610Mg?t=231). Mỗi việc một node và đặt tên node, để sau này biết phải sửa ở đâu.

1. **Node tương phản.** Mở waveform. Tăng Contrast đến khi điểm sáng nhất gần 1023 và điểm tối nhất gần 0, không để dính bẹp vào hai mép. Trong ví dụ, Contrast khoảng 1,49.
2. **Pivot.** Tăng tương phản xong hình hay bị tối hoặc sáng đi. Đừng giảm lại tương phản, hãy kéo Pivot để dời điểm giữa. Ví dụ đi từ 0,435 xuống 0,399.
3. **Node độ no màu.** Bấm Alt+S tạo node mới, mở vectorscope. Đốm màu co cụm ở tâm nghĩa là màu nhạt. Ví dụ tăng Saturation từ 50 lên 75.
4. **Node cân trắng.** Chỉnh Temp cho vật trắng ra trắng. Ví dụ tăng khoảng 250.
5. Bấm Ctrl+D để tắt mở từng node, Shift+D để tắt mở toàn bộ. Nếu bật lên mà không thấy đẹp hơn thì bỏ node đó.

### Bước 2. Sửa từng vùng

Xem từ [7:01](https://youtu.be/PDLRea610Mg?t=421).

**Da người**

1. Tạo node mới, dùng Qualifier bấm vào da, bật highlight để xem vùng đang chọn.
2. Thu hẹp Hue, Sat, Lum cho đến khi chỉ còn da. Ví dụ ở 8:26: Hue tâm 14,8 rộng 47,6; Sat 0 đến 3,8; Lum 54 đến 67,9.
3. Trong Matte Finesse, tăng Denoise (ví dụ 21,9) và thêm chút Blur để mép không lỗ chỗ.
4. Kéo Offset về hướng da khỏe. Da tím tái trong ví dụ đi từ 25/25/25 sang 28,0/23,84/21,65, tức thêm đỏ và bớt xanh dương.

**Một màu quá gắt** ([8:54](https://youtu.be/PDLRea610Mg?t=534))

1. Nhìn vectorscope xem màu nào vọt ra xa. Cảnh hoàng hôn của anh ấy là màu vàng.
2. Mở curve Hue vs Sat, dùng eyedropper bấm vào màu đó.
3. Nới vùng ra, Shift+click hai bên để đặt điểm neo, rồi kéo xuống một chút. Điểm neo giữ cho màu bên cạnh không bị kéo theo.

**Làm nổi khuôn mặt**

1. Tạo node nối tiếp. Vẽ Power Window tròn quanh mặt, bấm Invert để chọn phần nền.
2. Kéo giữa đường cong Custom xuống cho nền tối đi.
3. Kéo vòng ngoài rộng ra để mép mềm ([10:28](https://youtu.be/PDLRea610Mg?t=628)). Thấy rõ viền là hỏng.
4. Mở tab Tracker và track. Giữ 3D khi máy tiến hoặc lùi làm mặt đổi cỡ.

**Làm nét** ([11:19](https://youtu.be/PDLRea610Mg?t=679)): node riêng, hạ Radius xuống dưới 0,5, nâng Level. Soi ở mắt và ở da, da nổi sạn là quá tay.

### Bước 3. Tạo chất

Xem từ [11:50](https://youtu.be/PDLRea610Mg?t=710). Glow: Shine Threshold 0,75, Spread khoảng 0,33, lọc màu vàng để giống nắng. Light Rays: đặt nguồn sáng đúng hướng nắng trong cảnh. Anh ấy nói các công cụ này có trong bản Free, mình chưa kiểm lại trên bản 21.

> Mean Tính tự đính chính: phần tối nền trong video dùng node song song là chưa hợp, cứ dùng node nối tiếp.

## 2. Look phim: chỉnh một lần, ăn cả dự án

Nguồn: [Film look trong Resolve](https://youtu.be/HFll9nod0Og), dùng bản Studio 21. Phần RapidGrade là quảng cáo plugin trả phí.

**Vấn đề:** chép look vào từng clip thì khi đổi ý phải chép lại hết ([1:26](https://youtu.be/HFll9nod0Og?t=86)).

1. Nếu quay log, thêm Color Space Transform và chọn đúng Input Color Space, Input Gamma của máy, đầu ra Rec.709 ([0:26](https://youtu.be/HFll9nod0Og?t=26)).
2. Thêm node LUT tạo look. Cài LUT: Project Settings, Color Management, Open LUT Folder, dán file, Update Lists.
3. Ở đầu khung node, đổi từ Clip sang **Timeline** rồi đặt hai node trên ở đó ([1:49](https://youtu.be/HFll9nod0Og?t=109)).
4. Quay lại clip gốc và **xóa hai node cũ**. Quên bước này là look bị áp hai lần.
5. Ở cấp Clip chỉ sửa lỗi riêng: hoàng hôn vàng quá thì kéo Temp về xanh, đồng cỏ nhạt thì kéo phần dưới của curve xuống.
6. Nếu muốn chất phim, thêm ở cấp Timeline theo thứ tự: CST, look, grain, halation, glow. Cỡ phim càng nhỏ hạt càng to: 35 mm vừa, 16 mm rất thô.

**Kiểm ba chỗ lộ giả** ([4:46](https://youtu.be/HFll9nod0Og?t=286)): look nào cũng nhuộm cả khung, nên da, trời và cây dễ sai nhất.

- Da: xem vectorscope, xoay hue về đường skin tone.
- Cây: đổi hue riêng cho tự nhiên.
- Trời: chỉnh sáng tối riêng.

**Tìm bóng bị ám màu** ([7:04](https://youtu.be/HFll9nod0Og?t=424)): đặt một dải xám từ đen tới trắng dưới look rồi xem waveform ba kênh. Ba kênh tách nhau ở đáy nghĩa là vùng tối bị ám.

Bản Free không có halation và film grain của Studio. Bước 1 đến 5 vẫn dùng được.

## 3. Giữ da thật khi phủ tông lạnh

Nguồn: [Node nối tiếp, song song, Layer Mixer](https://youtu.be/SnAEWJu7ryQ).

**Vấn đề:** node 2 phủ tông lạnh, node 3 nối tiếp chọn da thì không trúng, vì lúc đó da đã ngả lạnh ([0:23](https://youtu.be/SnAEWJu7ryQ?t=23)).

1. Node 1: đưa hình về bình thường.
2. Node 2: phủ tông lạnh.
3. Chọn node 2, bấm Alt+P tạo nhánh song song. Nhánh này lấy tín hiệu từ node 1, nơi da còn nguyên màu.
4. Ở nhánh mới dùng Qualifier chọn da và làm mềm mép.
5. Bấm phải vào Parallel Mixer, chọn Morph into Layer Mixer ([4:20](https://youtu.be/SnAEWJu7ryQ?t=260)).
6. Đặt nhánh da ở **dưới**. Trong Layer Mixer nhánh dưới đè lên nhánh trên, ngược với thứ tự lớp trong Premiere.

**Khác nhau ở đâu:** Parallel trộn hai nhánh nên da vẫn lẫn chút lạnh. Layer Mixer thay hẳn, da giữ nguyên. Theo anh ấy, từ bản Free 18.6 có thêm bút vẽ để chọn vùng, dễ hơn chỉnh HSL ([7:03](https://youtu.be/SnAEWJu7ryQ?t=423)).

## 4. Footage log: gỡ đúng trước khi làm đẹp

Nguồn: [Cách xử lý màu log](https://youtu.be/HIP-X7i9Sic).

**Vì sao không gỡ tay:** tăng contrast và saturation trông có vẻ đúng, nhưng da ngả xanh lá và lệch đường skin tone ([0:49](https://youtu.be/HIP-X7i9Sic?t=49)).

1. Dùng LUT chuyển đổi của chính hãng máy, đúng dòng máy, đúng gamut và gamma.
2. Coi kết quả đó đúng khoảng 80%. Nếu quay dư sáng, thử bản LUT trừ 1 stop.
3. Sau đó mới chỉnh phơi sáng và tương phản.
4. Nếu LUT look làm bẹp bóng, giảm contrast và nâng shadow ở lớp **trước** LUT ([4:39](https://youtu.be/HIP-X7i9Sic?t=279)).
5. Với cả dự án: một lớp gỡ log, một lớp look. Chọn một clip đo sáng chuẩn làm mốc, kéo các clip khác về nó ([6:38](https://youtu.be/HIP-X7i9Sic?t=398)).

**Lỗi hay gặp:** phủ LUT look thẳng lên log chưa gỡ.

## 5. Màu cho video điện thoại

Nguồn: [Chỉnh màu video iPhone](https://youtu.be/Xo8sy37eRbQ), làm trong Premiere.

1. Kiểm xem clip có phải HDR không. HDR thả vào timeline Rec.709 sẽ bệt hoặc cháy.
2. Nếu là HDR, trong Lumetri chọn Input tone mapping là Hue Preservation, hạ Exposure nếu cháy ([1:03](https://youtu.be/Xo8sy37eRbQ?t=63)).
3. **Giảm** tương phản. Điện thoại đã tự làm gắt sẵn, ngược với log.
4. Hạ highlight và white, nhấc shadow và black, rồi chỉnh temp.
5. Vùng sáng ngả vàng nhẹ, vùng tối ngả xanh nhẹ. Cây vàng úa thì dùng Hue vs Hue, chặn hai điểm neo hai bên.

### LUT làm mất chi tiết tối thì sửa thế nào

Zoom vào vùng tối rồi tắt mở LUT để thấy phần bị mất ([2:41](https://youtu.be/Xo8sy37eRbQ?t=161)). Giảm cường độ LUT còn 50% chỉ là chữa tạm, vì mất luôn chất của LUT. Cách của anh ấy là ba lớp ([4:35](https://youtu.be/Xo8sy37eRbQ?t=275)):

| Lớp | Làm gì | Số ví dụ |
| --- | --- | --- |
| Trước LUT | Chừa chỗ cho LUT | Giảm contrast, Black +5, Shadow +10, White -5 |
| LUT | Giữ nguyên cường độ |  |
| Sau LUT | Chỉnh lại sáng tối và màu | Hạ curve, chân sóng vừa chạm 0 |

Trong Lumetri, Basic Correction chạy trước LUT, còn Curves và Wheels chạy sau ([6:51](https://youtu.be/Xo8sy37eRbQ?t=411)). Trong Resolve, làm y hệt bằng ba node nối tiếp.

## 6. Khớp màu nhiều máy trong một cảnh

Nguồn: [Khớp màu 3 máy](https://youtu.be/o9B6fMKnF9g), làm trong CapCut, dùng được ở mọi phần mềm có scope.

1. Chọn cú đẹp và chuẩn nhất làm mốc, **sửa nó trước** ([1:00](https://youtu.be/o9B6fMKnF9g?t=60)).
2. Tạm đưa saturation về 0 ở cả hai cú. Không còn màu, mắt so sáng tối chính xác hơn ([3:17](https://youtu.be/o9B6fMKnF9g?t=197)).
3. Khớp chân đen, rồi khớp đỉnh trắng trên waveform.
4. Hình nhợt là thiếu chân đen: kéo Black hoặc chân curve, đừng kéo Exposure. Chân sóng đã chạm đáy thì dùng Shadow.
5. Trả màu lại, nhìn vùng giữa của parade. Kênh xanh dương nằm cao là ám xanh, nằm thấp là ám vàng. Chỉnh temp rồi tint.
6. Nếu đất đã khớp mà trời còn ám đỏ: curve kênh đỏ, neo điểm giữa, chỉ kéo nửa sáng xuống ([4:10](https://youtu.be/o9B6fMKnF9g?t=250)).

**Đừng** kéo temp cả khung chỉ vì trời trưa trắng. Giảm sat riêng màu xanh.

## 7. Học màu từ một MV có sẵn

Nguồn: [Phân tích màu MV Trốn Tìm](https://youtu.be/7g69GVbqung), làm trong Premiere. Phụ đề tự động của video này lỗi nhiều, vài chi tiết mình suy ra từ ngữ cảnh.

**Vì sao phải dùng scope:** nền quanh màn hình đánh lừa mắt về độ sáng ([2:56](https://youtu.be/7g69GVbqung?t=176)).

1. Đặt khung hình mẫu cạnh cú của mình.
2. Khớp sáng tối trước. MV mẫu có vùng sáng không quá khoảng 85 IRE và bóng nằm khoảng 5 IRE, tức không có trắng gắt lẫn đen đặc.
3. Tách riêng từng màu trong mẫu, xem nó nằm ở đâu trên vectorscope.
4. Dùng Hue vs Hue và Hue vs Sat đưa màu tương ứng của mình về đó.
5. Trong MV này: trời ít no và ngả cyan, cây ngả vàng và giảm sat, còn váy đỏ được giữ nổi ([6:30](https://youtu.be/7g69GVbqung?t=390)).

**Bài học lớn hơn:** muốn một màu nổi thì hạ các màu còn lại, không phải tăng màu đó.

## 8. Giữ mắt người xem ở chủ thể mà không cần LUT

Nguồn: [3 thứ làm video hay hơn](https://youtu.be/goc3OUx5mcw), từ 0:24 đến 2:24.

1. Làm tối nhẹ quanh chủ thể bằng mask đảo ngược, mép thật mềm.
2. Hoặc vẽ Window tròn, kéo dẹt và nghiêng cho giống vệt nắng, kéo curve xuống, bấm Invert, rồi track.
3. Bỏ 3D khi track nếu máy không xoay.

## Thứ tự nên làm với một video điện thoại bằng Resolve Free

Phần này là mình ghép từ các bài trên.

1. Đổi HDR sang Rec.709 cho cả video.
2. Chọn một clip mốc, làm bước 1 cho nó, rồi khớp các clip khác theo mục 6.
3. Đặt look chung ở cấp Timeline.
4. Kiểm da, trời, cây ở từng cảnh.
5. Chỉ dùng Power Window cho những cú quan trọng.
6. Xem lại một lượt từ đầu đến cuối trước khi thêm glow.
