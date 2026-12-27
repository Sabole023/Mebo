# Số liệu màu và âm thanh theo Mean Tính

> Phần 7/7 của kho tàng editor. **Bắt buộc làm theo**, không phải tài liệu tham khảo. Khi hai chỗ nói khác nhau, xem mục "Khi các nguồn khác nhau" trong SKILL.md. "Mình" là Claude đã xem và ghi lại các video này.

Nguồn: 14 video của kênh Mean Tính, đọc hết lời; 7 video người dùng gửi đã xem lại cả hình để lấy số trên màn hình. Mốc giờ để kiểm lại. "Studio" = không dùng được ở bản Free. Dòng "Suy ra" là đề xuất của mình, không phải lời Mean Tính.
Link: youtu.be/ + mã. PDL=PDLRea610Mg màu cơ bản, HFl=HFll9nod0Og film look, SnA=SnAEWJu7ryQ node, HIP=HIP-X7i9Sic log, Xo8=Xo8sy37eRbQ màu điện thoại, 7g6=7g69GVbqung MV Trốn Tìm, o9B=o9B6fMKnF9g khớp màu, MYZ=MYZl_4XaXBE, SXW=SXWLaypCOQE, lBo=lBo1TORVQoM, yNB=yNB-yuJevqo, BAr=BArjQit8eMI, iBo=iBoFABO_aPE, Rm7=-Rm72yDkD9U.

## 1. Thứ tự chỉnh màu và lý do

Làm xong mỗi bước cho CẢ video rồi mới sang bước sau. Lý do: hết bước 1 là đã có bản dùng được, và không sa vào tỉa một clip cả ngày (PDL 12:40).

| Bước | Node, theo thứ tự | Làm gì | Vì sao đứng ở đây |
|---|---|---|---|
| 0 Gỡ log/HDR | CST | Color Space Transform đúng gamut và gamma của máy, ra Rec.709 | LUT look đặt lên log chưa gỡ thì sai (HIP 4:17). Gỡ tay bằng contrast và saturation làm da lệch về xanh lá (HIP 0:49 đến 1:31) |
| 1 Bình thường hóa | contrast, sat, wb | Contrast theo waveform, rồi Pivot, rồi độ no, rồi cân trắng | Mọi node sau nhận kết quả của node trước, nền sai thì sửa vùng cũng sai (PDL 2:17, 3:51) |
| 2 Sửa vùng | skin, nền, màu gắt | Da, tối nền, một màu quá rực | Chỉ chọn vùng chính xác khi hình đã bình thường (PDL 7:01) |
| 3 Tạo chất | look, glow, grain | Ở cấp Timeline | Đổi ý một lần là đổi cả phim (HFl 1:26 đến 2:14) |

**Số đã thấy trên màn hình** (điểm thử, không phải công thức):
- Contrast 1.0 lên khoảng 1.49 cho cảnh phố bạc màu; đỉnh sáng sát 1023, đáy từ khoảng 128 xuống gần 0 (PDL 4:29 đến 5:00).
- Pivot 0.435 xuống 0.399, vì tăng contrast thường làm hình tối hoặc sáng quá (PDL 5:04). Trong `vedit.py lut` là `--pivot`.
- Saturation 50 lên 75 khi các màu co cụm giữa vectorscope (PDL 6:12). Đó là footage nhạt; clip điện thoại đã no sẵn, đừng chép số này (suy ra).
- Temp +250 (PDL 6:54).

**Clip điện thoại Rec.709 đi ngược chiều:** contrast vốn cao, nên GIẢM contrast, hạ Highlight và White, nhấc Shadow và Black, rồi mới tính màu (Xo8 1:33). iPhone quay HDR phải chuyển về Rec.709 trước, không thì bệt (Xo8 0:07 đến 1:25).

## 2. Da

1. Node riêng. Qualifier chấm vào da, bật Highlight để thấy vùng chọn.
2. Thu Hue, Saturation, Luminance tới khi áo và nền biến mất. Lợn cợn thì vào Matte Finesse: Denoise khoảng 22 và chút Blur (PDL 7:41 đến 8:14).
3. Kéo Offset nhẹ về đỏ. Cảnh mẫu: 25/25/25 thành 28.0/23.8/21.7, da tím tái thành hồng (PDL 8:22 đến 8:32).
4. Kiểm bằng đường skin tone trên vectorscope, không tin mắt: nền xung quanh đánh lừa cảm nhận sáng tối (7g6 2:56).
5. Nét mặt: node Sharpen, hạ Radius, rồi tăng Level để không nổi sạn da; kiểm ở mắt (PDL 11:19).

**Look làm hỏng da: chọn sơ đồ node đúng.**
- Nối tiếp (Alt+S): dùng mặc định. Mean Tính tự đính chính là cảnh mẫu không cần song song (PDL 9:44).
- Nếu node trước đã phủ tông lạnh, node sau không còn chọn trúng da (SnA 0:23 đến 1:26). Lúc đó tách nhánh từ node TRƯỚC look (Alt+P), rồi chuột phải > Morph into Layer Mixer Node, qualifier da ở nhánh DƯỚI. Nhánh dưới đè nhánh trên, ngược với Premiere (SnA 4:20 đến 6:54). Parallel chỉ trộn hai nhánh; Layer Mixer giữ da gần nguyên trạng.
- Ông làm phần này trên bản Free, từ 18.6, có cả bút vẽ chọn vùng (SnA 7:03).

**Tối nền để mặt nổi:** node nối tiếp, Power Window tròn quanh mặt, Invert, kéo giữa curve xuống, nới vòng ngoài cho mềm. Máy hoặc người di chuyển thì Track đủ pan, tilt, zoom, rotate, 3D (PDL 10:07 đến 11:10).

**Màu quá gắt:** Hue vs Sat, chấm màu, Shift+click thêm điểm neo hai bên, kéo xuống ít (PDL 8:54). Cây xanh gắt: Hue vs Hue đẩy về vàng và giảm no (7g6 6:30, Xo8 2:16). Ba vùng dễ lộ giả nhất khi phủ look: da, trời, cây (HFl 4:46).

## 3. Khớp shot

Theo o9B:

1. Chọn hero shot, **sửa hero cho chuẩn trước**, rồi mới khớp các shot khác vào nó (1:00, 3:05).
2. **Khớp sáng trước màu.** Tạm đưa saturation của cả hai về 0, so waveform: chân đen ngang nhau, đỉnh trắng ngang nhau (3:17 đến 3:38).
3. Shot nhợt thường thiếu chân đen: hạ Black hoặc chân curve, đừng hạ Exposure cả khung (1:17). Chạm đáy là mất chi tiết, khi đó dùng Shadow (1:52).
4. Trả màu lại. Nhìn vùng giữa của ba kênh: xanh dương trội là ám xanh, xanh dương lún là ám vàng. Sửa bằng Temp, rồi Tint (3:46 đến 4:10).
5. Chủ thể khớp mà trời lệch: neo giữa curve từng kênh, chỉ kéo nửa sáng (4:18 đến 5:08). Trời quá xanh: giảm no riêng màu xanh, đừng kéo Temp cả khung (2:32).

Vì vậy `vedit.py match --hero` so cả mức đen và mức trắng: Y trung bình bằng nhau vẫn có thể lệch chân đen.

**Sao màu từ một video mẫu (7g6):** khớp waveform trước, rồi từng màu một: trời, cây, đỏ. Mẫu MV Trốn Tìm: đỉnh sáng khoảng 85 IRE, bóng nâng nhẹ khoảng 5, trời ngả cyan và ít no, cây ngả vàng (4:23 đến 7:52).

## 4. LUT look

- LUT phim như Kodak 2383 dễ bóp chết vùng tối. Kiểm: phóng to vùng tối, tắt mở LUT (Xo8 2:41).
- **Đừng chỉ giảm độ mạnh**: xuống khoảng 33% thì hết chi tiết hỏng nhưng cũng hết chất (Xo8 5:14). Sửa Ở TRƯỚC LUT: giảm contrast, Black +5, Shadow +10, hạ Highlight, White -5 (thang Lumetri; Xo8 5:21 đến 5:43, HIP 4:39).
- Sau LUT mới chỉnh sáng tổng, chân curve vừa chạm đáy, và đổi màu cây (Xo8 5:52 đến 6:44).
- Kiểm bóng "dơ": đưa dải xám qua look, xem waveform; ba kênh tách nhau ở đầu tối là bóng bị ám (HFl 7:04 đến 7:36).
- Chuyển node từ Clip sang Timeline thì reset ở Clip, không là áp hai lần (HFl 2:02).
- Trong HFl ông dùng Studio 21. Grain, halation: **Studio**. Glow và Light Rays: ông nói Free có, trong video dùng 18.6 (PDL 12:17), chưa kiểm ở bản 21.
- Plugin ông giới thiệu tên đúng là **RapidGrade**, trả phí. Không cần.

## 5. Âm thanh

**Câu quan trọng giữa nhạc** (MYZ, hình 5:25 có đủ 5 lớp):
1. Cắt nhạc đúng nốt cao trào sắp ngưng. Hai keyframe, xuống im trong khoảng 1,8 s; gấp hơn nghe cụt.
2. Reverb đuôi. Số ông dùng ở Premiere: Room 70, Decay 8888 ms, Wet 70, Dry 80, High cut 510 Hz, Low cut 389 Hz; ông dặn tùy bài (3:21 đến 3:48).
3. Lời vào khi nhạc vừa xuống. Nhạc quay lại NGAY khi dứt câu, bằng một cú hit khác của bài.
4. Bản sao của đuôi vang, đảo ngược, đỉnh trùng cú hit: thành riser cùng tông (3:57 đến 4:54). Còn mỏng thì thêm bass drop (5:01).
Cách "hạ 7 dB, trở lại trong 1,5 giây" ở Giai đoạn 3 vẫn đúng cho đoạn giữ mặt; cách trên dành cho một câu then chốt.

**Kết nhạc** (SXW): mượn nốt cuối của bài đặt vào phách 1, crossfade lệch sang phải (1:10 đến 2:42). Bài không có kết đẹp: cắt ở nốt, clip phải hạ nhanh, Reverb Time tối đa, crossfade rất ngắn che chỗ cắt (3:18 đến 4:45). Show Music Beats để thấy phách.

**Nối hai bài** (lBo): crossfade trơn nghe yếu. Ring-out bài cũ, riser vào bài mới. SFX có cao độ phải cùng tông với nhạc; chỉnh -1 là nửa cung, nên son về fa là -2 (4:03 đến 5:18).

**Mức và lớp:**
- Thoại đỉnh khoảng -5 dB, nhạc -15 là vừa, -10 là lớn (yNB 3:54 đến 5:08). Đây là số trên đồng hồ đỉnh của ông, khác `gain` dB trung bình trong skill, đừng trộn hai thang.
- Chồng lớp thì hạ mỗi lớp khoảng 4 dB, không để chạm 0 (SXW 5:56, iBo 1:14).
- Hiệu ứng thoại đặt ở TRACK, không từng clip, để clip thêm sau cũng ăn (yNB 9:59). Track thoại mono, nhạc stereo; nghe một tai là clip mono (yNB 7:40).
- Cắt thoại: chừa khoảng nghỉ thật trước câu sau, cắt ngay trước chữ (yNB 11:07). Ripple Delete Silence có ở Free, ông dùng -30 dB, làm được khoảng một nửa; cao quá là cắt vào lời. Che chỗ nhảy hình bằng phóng to clip ở giữa (BAr 0:29 đến 1:01).
- Fade đầu nhạc khoảng 10 khung khi bỏ intro (yNB 6:09).
- **Studio:** AI Voice Isolation, AI Music Remixer. AI Music Editor: chưa xác minh.

## 6. Dựng

- **Lọc trước, so sau.** Lượt đầu chỉ nhặt cú dùng được, lấy cả hai bản na ná, không so. Xong mới đặt cạnh nhau và giữ cú nhiều thông tin nhất (Rm7 1:26 đến 2:40).
- Tìm vật trong cú rộng xuất hiện lại ở cú cận; hai người khác nhau cùng một hành động vẫn nối được (Rm7 2:40 đến 3:04). Cắt trước khi cú máy dừng (3:04).
- Kiểm điểm nhìn: đặt dissolve tạm giữa hai cú để thấy hai chủ thể chồng nhau, chỉnh vị trí hoặc cỡ cho gần nhau, rồi XÓA dissolve (iBo 2:46 đến 3:24). Ông có lật ngang hình; đừng lật khi có chữ, logo, đồng phục (suy ra).
- Trùng cú có hai loại: cùng một clip, và khác clip nhưng na ná. Loại hai hay gặp hơn; để cách ra rồi xem lại mới thấy (iBo 4:28 đến 5:00).
- Slow: nguồn 50 fps vào timeline 25 thì 50%, 60 vào 24 thì 40%. Chậm hơn là giật (iBo 5:08 đến 6:40).
- Ảnh tĩnh làm video chùng: đẩy nhẹ suốt cú (iBo 7:20).
