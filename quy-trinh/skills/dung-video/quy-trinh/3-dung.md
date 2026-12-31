> **Trước khi làm:** đọc trọn `kho-tang/1-tong-quan.md`, `kho-tang/3-dung-va-tieng-mean-tinh.md`, `kho-tang/4-cac-thay-khac.md`, `kho-tang/5-mau-dung-mv-rice.md`, `kho-tang/6-so-do-nhip-va-the-loai.md`, `kho-tang/8-moi-noi-va-chon-nhac.md`, `kho-tang/10-goc-may-theo-y.md`; phim có thể loại Hài thêm `kho-tang/9-hai.md`; phim recap, tổng kết thêm `kho-tang/11-recap.md`. Trước cổng G3: ghi `kho-tang-ap-dung.md` và chạy `kiem_kho_tang.py G3` (cách làm ở SKILL.md).

# Giai đoạn 3: Dựng (cổng G3)

Một bản dựng sạch lỗi, đúng thứ tự thời gian, shot nào cũng 2 giây và nhạc chạy suốt chỉ ở mức "đạt". Phần này là thứ đưa nó lên cao hơn. Các mốc thời gian dẫn bên dưới đo từ video thật, để bạn hiểu ý hoặc mở cho người dùng xem.

**Thứ tự:** chuyện, đường cảm xúc, chốt nhạc, rồi mới dựng tinh. Hình cắt theo bài đã chốt. Dựng xong mới lắp nhạc thì nhạc bị băm nhỏ cho vừa hình, và cảm xúc rơi ở mỗi chỗ nối.

## Bước 1: Tìm chuyện, trước khi chọn clip

Viết `cau-chuyen.md` trả lời bốn câu, rồi xin duyệt cùng dàn ý:
1. **Ai hoặc vật gì** đi xuyên suốt? (một người, một món đồ, một nơi, một câu nói)
2. **Người xem chờ điều gì** từ 5 giây đầu? Điều đó được trả lời ở đâu?
3. **Cái gì khác đi** giữa đầu và cuối?
4. **Hình nào nặng nhất?** Mọi thứ trước nó phải dọn đường cho nó.

Trả lời bằng danh sách sự kiện ("đi A, rồi B, rồi C") là chưa có chuyện. Với source rời rạc quay bằng điện thoại, các cách sau hiệu quả:

- **Khung lặp:** mở và đóng bằng cùng một nơi hoặc cùng một vật, chỉ một điều thay đổi. MV "Kho Báu" mở với thùng đồ cũ, đóng bằng chính chiếc thùng khép lại (3:48). MV "Bông Hoa Đẹp Nhất": hàng rào có người ở 0:06, không còn ai ở 5:21.
- **Gieo rồi gặt:** loạt hình chớp ở đầu chỉ gồm những hình sẽ quay lại sau. "Kho Báu" bắn 7 hình vật trong 4,3 giây (0:24), rồi từng món xuất hiện lại trong chuyện.
- **Gom theo cử chỉ, không theo ngày:** nối những người khác nhau đang làm cùng một việc (ngước nhìn, cười, vẫy tay, nâng ly, quay lưng bước đi), 3 đến 5 người mỗi cụm. RICE "Real People, Real Stories" dựng cả phim theo cách này.
- **Giấu cảnh rộng để dành:** đến nơi mới thì cho 4 đến 5 đặc tả (biển hiệu, đồ ăn, tay, giày), rồi mới mở khung rộng thấy người và nơi đó.
- **Một động tác, nhiều nơi:** cùng một người hoặc nhóm chạy, nhảy, giơ tay ở mỗi nơi 0,2 đến 0,6 s, rồi giữ một shot dài. Kể được đã đi bao xa. Casey Neistat "Make It Count" 4:02.
- **Một câu hỏi, nhiều người trả lời**, cùng nơi, cùng cỡ cảnh, 3 đến 9 s mỗi người. Hoặc lia từng nhóm nhỏ rồi bung ra khung rộng tất cả.
- **Từ ngày sang đêm:** xếp theo ánh sáng dù clip quay khác ngày, kết ở chạng vạng. Tương tự, gom vài shot liền nhau cùng một màu rồi đổi hẳn.
- **Khung trống sau khi người đi:** giữ thêm 1 đến 2 s căn phòng, cánh cửa. Đừng cắt ngay lúc người vừa khuất.
- **Một điều bất ngờ mỗi video:** đứng hình, màn đen im lặng, hoặc cắt sang thứ tương phản. Một, hai lần là đủ.
- **Giữ lại một điều:** đừng giải thích trong 20 giây đầu. Tiêu đề đến sau đoạn mở, không phải khung đầu tiên (trừ video dọc ngắn, xem Bước 2).

**Cảnh quay nhiều lần:** có `Project/Docs/ban-quay.csv` thì đọc nó trước khi chọn clip. Các dòng cùng `canh` là cùng một cảnh quay lại; `ban` là tên bản (A5, A5.1, A5.2). Mỗi cảnh chọn một bản theo thứ tự: đúng thoại và diễn xuất, nét và vững, nối khớp với cú trước và sau. Bản `khong dung` thì bỏ qua. Chỉ dùng hai bản của một cảnh khi cố ý đổi góc hoặc đổi cỡ cảnh giữa hành động, và không để câu nói hay động tác lặp lại. Ghi bản đã chọn và một câu lý do vào `chon-loc.md`.

**Tiếng thu rời:** có `Project/Docs/tieng-roi.csv` thì dùng tiếng đó thay tiếng máy quay ở mọi đoạn có lời nói. `lech` là giây trong file ghi âm ứng với giây 0 của video, nên đoạn video `in`-`out` tách thành hai dòng: `V1` chỉ có hình, và `A1` là file ở cột `tieng` với `in` + `lech`, `out` + `lech`, `start` bằng đúng lúc hình bắt đầu trên phim. Ví dụ `lech` 12,4 và hình lấy 3 đến 7 thì tiếng lấy 15,4 đến 19,4.

- Chỉ đúng từ giây `dau` đến `cuoi` của video. Ngoài khoảng đó giữ tiếng máy quay (`V1+A1`).
- Không mở cả hai tiếng cùng lúc, sẽ nghe vang. Muốn lấy không khí nơi chốn thì tiếng máy quay để nhỏ hơn 18 dB trở lên ở đoạn không có lời.
- `troi_ms` có số: hai máy chạy lệch nhau chừng đó ở cuối clip. Đoạn lấy ở nửa sau của clip dài thì cộng dần phần lệch này vào `in`.
- Nhiều file cho một video là nhiều mic: lấy mic của người đang nói.

Quay lại `inventory.csv` tìm: cặp hình rìa giống nhau, cử chỉ lặp, cùng nơi khác thời điểm, tiếng cười hoặc câu nói thật nghe rõ. Đây là nguyên liệu quý hơn cảnh đẹp.

## Bước 2: Vẽ nhịp, trước khi viết plan

Chia video thành các đoạn và ghi độ dài shot dự kiến cho từng đoạn. Mẫu dùng được cho video 1 đến 3 phút:

| Đoạn | Phần | Độ dài shot (phim ký ức, kể chuyện) | Việc của nó |
|---|---|---|---|
| Mở | 0 đến 10% | 1 shot giữ 3 đến 6 s, rồi loạt chớp 0,3 đến 0,8 s | Đặt câu hỏi |
| Vào chuyện | 10 đến 45% | 1,5 đến 3 s, dài ngắn xen kẽ | Quen người, quen nơi |
| Dồn | 45 đến 75% | ngắn dần, 0,4 đến 1 s ở cuối đoạn | Tăng năng lượng |
| Đỉnh | ngay sau dồn | 1 đến 3 shot giữ 3 đến 7 s | Hình nặng nhất |
| Kết | 10% cuối | 3 đến 6 s | Trả lời câu hỏi, để lặng |

- **Sức nặng đến từ tương phản, không từ tốc độ.** Ngay sau đoạn dồn phải là một shot dài: "Bông Hoa Đẹp Nhất" cắt 13 lần trong 30 giây rồi giữ 21 giây (5:00).
- **Đoạn dồn dùng hình đã gặp.** Người xem nhận ra mặt quen trong nửa giây; hình mới cần lâu hơn.
- Đoạn buồn cho phần đi xuống dài hơn phần đi lên. Để dành một thủ pháp (slow, im lặng, cú máy đặc biệt) cho đỉnh, đừng dùng trước đó.
- Shot giữ lâu phải có gì đó diễn ra trong khung, tốt nhất là vài điều mới nối nhau. Cắt trước khi máy lia vội hoặc người quay buông tay.
- Đo bằng `python Project/Docs/vedit.py pace Project/Docs/plan.csv --fps 30`. Chạy `pace` trên file video mẫu của người dùng để so (với video, dissolve không được đếm). Báo `XEM LAI nhip deu` nghĩa là chưa có chỗ dồn và chỗ thở; bỏ qua được khi thể loại vốn đều (bảng dưới), nhưng khi đó sự thay đổi phải đến từ giờ trong ngày, cỡ cảnh hoặc độ sáng.

**Chỉnh theo thể loại.** Số đo từ video mẫu, dùng làm điểm xuất phát chứ không phải luật:

| Loại | Độ dài shot | Mở đầu | Chữ | Kết |
|---|---|---|---|---|
| Recap ngắn dọc | đều khoảng 1 s theo phách; ảnh tĩnh 0,4 s | 4 hình đẹp nhất, mỗi hình 0,5 s, rồi tiêu đề | Một tiêu đề to (nơi, năm), sau đó gần như không chữ | Hết hình đẹp thì dừng, 20 đến 30 s |
| Recap dài | quanh 1, 2, 4 đơn vị phách (0,7 / 1,4 / 2,8 s) | Nơi đầu tiên, vào nhanh | Rất ít | Một shot giữ rất dài |
| Vlog hành trình | 0,5 đến 1 s ở đoạn nhanh, giữ 5 đến 10 s ở câu chữ | Nói rõ "luật chơi" hoặc mục tiêu trong 20 s | Câu ngắn in hoa trên cảnh | Về lại nơi mở đầu |
| Vlog yên tĩnh | 1,5 đến 3,6 s, đều có chủ ý | Cảnh ánh sáng đẹp nhất, máy đứng yên | Nhỏ, một ý mỗi shot | Quay lại hình đầu |
| Truyện ngắn 20 đến 30 s | 1 đến 2,5 s, shot cuối 4 đến 6 s | Nhân vật đang làm dở một việc | Một câu mỗi shot | Hai người vào chung khung, hoặc tối dần |
| Hướng dẫn | 2 đến 4 s, bước khó giữ 15 đến 40 s | Đưa kết quả hoặc vấn đề trước | Thẻ mục to 2 s mỗi bước | Tóm lại một câu |
| Phỏng vấn, chân dung | 2 đến 3 s, B-roll 2 đến 4 s; người đang nói có thể giữ 8 đến 20 s nếu có hình chen | Câu nói gây tò mò và cảnh đặc tả | Tiêu đề sau 15 đến 60 s | Credit trên cảnh trống |

**Video dọc ngắn:** khung đầu phải đứng được một mình như ảnh bìa (một chủ thể, sáng rõ, không logo), và chủ đề phải thấy được ở hình lẫn chữ trong 1 đến 5 giây, nên không để tiêu đề đến muộn. Gợi ý thêm: cứ 3 đến 5 giây có một thứ mới, và shot cuối nối được về shot đầu để xem lặp. Clip ngang mà phóng đầy khung dọc bị mất mặt thì đặt trên nền trơn, đừng ép.

## Bước 3: Nối shot có lý do

- **Mỗi hành động quan trọng cần một cú phản ứng** (mặt, ánh mắt, tay của người chứng kiến). Với từng shot, hỏi "thì sao?"; không trả lời được thì bỏ.
- **Cắt khi có lý do**: hành động hoàn tất, ánh mắt đổi hướng, câu nói hết ý, hoặc phách nhạc. Phách nhạc là gợi ý, câu chuyện quyết định.
- **Mỗi chỗ cắt chọn một mối nối**, theo thứ tự nên thử: động tác tiếp nối động tác, ánh nhìn rồi thứ được nhìn, hình dạng hoặc vị trí giống nhau, vật che ống kính, tiếng đi trước hình, rồi mới tới dissolve. "Kho Báu" 2:13: tung mũ, bầu trời có mũ bay, cả nhóm ngước nhìn; ba shot đổi nghĩa từ vui sang chia xa.
- **Cùng khung, vật thay đổi**: canh các shot sao cho chủ thể nằm đúng một chỗ (dùng `cx`, `cy`, `zoom`), mỗi shot 0,5 đến 0,8 s. RICE dùng để kể quá trình làm đầu lân.
- **Dissolve là dấu câu**, chỉ cho đổi thời gian hoặc trạng thái, thường không quá 2 đến 4 lần trong 2 phút, độ dài thay đổi theo cảm xúc (8 đến 40 frame). Không dùng zoom giật, xoay, glitch trừ khi được yêu cầu.
- **Zoom số rất chậm** thì nên dùng: đẩy vào khi căng dần, lùi ra khi buông (cột `push`, 0.05 là 5% trong cả shot). Hai shot liền nhau cùng hướng và tốc độ sẽ dính vào nhau.
- **Mắt không phải đi tìm:** chủ thể shot sau nằm gần chỗ mắt đang nhìn ở cuối shot trước. Cỡ cảnh thì giống hẳn hoặc khác hẳn, đừng lưng chừng.
- **Động tác trúng phách** (bước chân, cú chạm, cái chớp mắt), còn điểm cắt lệch vài frame trước đó.
- **Tránh jump cut lỗi**: hai shot liền nhau của cùng chủ thể phải khác cỡ cảnh hoặc góc máy rõ rệt. Nếu không, chèn B-roll hoặc cắt theo chuyển động.

## Bước 4: Âm thanh kể chuyện

- Lời nói rõ nhất, nhạc nền thấp hơn lời khoảng 15 đến 20 dB (đo trung bình). Đồng hồ trong phần mềm dựng hiện mức **đỉnh**, là thang khác: ở đó lời khoảng -5, nhạc quanh -15. Đừng trộn hai thang. Chồng thêm lớp thì hạ mỗi lớp khoảng 4 dB.
- **Tiếng thật là ký ức:** tiếng lớp học, tiếng cười, tiếng phố. Đưa về mức đều bằng `gain` dạng `=-27` (dB trung bình) cho nền, `=-20` cho khoảnh khắc cần nghe rõ. Nghe hoặc nhờ người dùng nghe để loại tiếng gió và lời riêng tư.
- **Cho tiếng vào trước hình** 0,5 đến 2 giây khi sang cảnh mới: thêm một dòng `A2` trỏ vào clip của cảnh sau với `start` sớm hơn.
- **Có ít nhất một khoảng lặng.** Hạ hoặc tắt nhạc ngay trước đỉnh hoặc trước hình cuối. "Kho Báu" để gần như im lặng ở 26 giây đầu và từ 3:44; "Nơi Ta Chờ Em" hạ khoảng 20 dB ở 0:56 rồi bật lại ở 1:14.
- **Một tiếng nền phủ nhiều clip** cùng nơi (sóng, chợ, lớp học) thay cho tiếng riêng từng clip, để tiếng không giật ở chỗ cắt.
- **Nhạc phải có kết.** Đừng fade khi nhạc đang lên: cắt ở phách 1 rồi nối đoạn kết thật của bài. Không có đoạn kết đẹp thì lấy nốt cuối của bài đặt vào phách 1.
- **Một câu then chốt giữa nhạc**, mỗi video một lần: ngắt nhạc ở nốt cao trào sắp ngưng, hạ xuống im trong khoảng 1,8 giây với đuôi vang, lời vào lúc nhạc vừa xuống, rồi nhạc vào lại NGAY khi dứt câu bằng một cú hit khác của bài. Bản sao đuôi vang đảo ngược, đỉnh trùng cú hit, thành tiếng dồn cùng tông.
- **Nối hai bài**: crossfade trơn nghe yếu. Để bài cũ ngân ra, thêm tiếng dồn vào bài mới. SFX có cao độ phải cùng tông với nhạc.
- **Tiếng nền phải thấp trước, sạch sau.** Người xem thấy "ồn" thường vì nhiều tiếng nền chồng lên nhau rồi bị nâng gain. Hạ mức trước, còn rít hoặc ù mới dùng `clean`.

| Tiếng | `gain` bắt đầu thử | `clean` |
|---|---|---|
| Sân, ve, gió, đường phố ở đoạn lặng | `=-48` đến `=-42` | `san` |
| Tiếng lớp, đám đông như ký ức xa | `=-34` | `xa` (mỏng, hơi vang) |
| Nền dưới nhạc | `=-32` đến `=-27` | `nhe` nếu ồn |
| Khoảnh khắc cần nghe, tiếng cười vào trước hình | `=-26` đến `=-20` | không, hoặc `nhe` |

- **Lời nói thu bằng máy quay hay điện thoại mà nền ồn:** `clean` là `giong` (tự đo nền của đoạn đó, hạ 18 dB, giữ độ to), chỗ rất ồn thì `giong-manh`. Không dùng cho nhạc, tiếng cười, tiếng nơi chốn. Người dùng đã chọn mức lọc giọng trong app thì theo đúng mức đó.
- **Các mức lọc mới chỉ được đo, chưa ai nghe xác nhận.** Không dùng `nhe`, `san` hay `xa` cho lời thoại, và nhờ người dùng nghe bản có lọc cạnh bản gốc.
- **Mở đầu lặng**: gần như im, một tiếng thật hiện dần, tắt khoảng 1 giây trước khi nhạc vào.
- **Nhạc nhường chỗ**: hạ khoảng 7 dB ở đoạn giữ mặt hoặc câu nói, trở lại trong 1,5 giây, bằng cột `muc` của dòng nhạc. Đừng cắt bài ra để hạ, và đừng trộn sẵn thành file mới: dòng nhạc luôn trỏ vào bài gốc trong `Sound/Music`.
- **Cắt thoại** thì chừa hơi thở giữa hai câu, cắt ngay trước chữ. Chỗ nhảy hình thì phóng to clip ở giữa hoặc chèn B-roll. Trong Resolve, đặt hiệu ứng thoại ở cấp track để clip thêm sau cũng ăn; thoại ở track mono, nhạc stereo.
- **Chỉ nhấn nặng ở đỉnh.** Hit và bass dành cho một, hai chỗ lớn nhất; chỗ nhỏ một lớp nhẹ là đủ, không nhấn mọi điểm cắt. Không lặp y nguyên một hiệu ứng. Ngoài khoảng lặng có chủ ý, luôn có chút tiếng nền.
- SFX đúng hành động trên hình, mỗi lớp một track. Tiếng và sticker có sẵn, cách dùng: `3b-hieu-ung-va-chu.md`. Dựng theo thứ tự: nhạc, tiếng nền và tiếng của vật, rồi tiếng sáng tạo. Biển tên, bản đồ, bàn tay có thể làm dấu chương thay cho chữ.

## Bước 5: Chữ và màu theo chuyện

- **Hai cỡ chữ tương phản mạnh**, không có cỡ lưng chừng: một dòng lớn, một dòng nhỏ (`card --sub`). Chữ tránh mặt và tránh chữ có sẵn trên áo, biển hiệu.
- **Loạt chữ cùng kiểu** (tên người, địa điểm) giữ nguyên cỡ và vị trí qua mọi shot, mỗi shot khoảng 1 giây; hình đổi còn chữ đứng yên. Tên nhân vật trong cảnh thường thì để nhỏ, cạnh mặt, ở vùng trống.
- **Câu dài** đặt trên cảnh trống được làm tối nhẹ, giữ đủ đọc hai lần.
- **Màu phân lớp thời gian**: hiện tại xám và tối hơn, ký ức ấm và sáng; không cần đen trắng. Khi màu mang nghĩa như vậy, làm một lớp LUT nhẹ ngay từ rough cut, còn cân màu kỹ vẫn để sau khi chốt hình.

## Quy tắc trình bày

- **Text**: tối đa 2 font, một hệ cỡ chữ, nằm trong vùng an toàn (chừa 10% mỗi cạnh; video dọc chừa khoảng 15% trên, 20% dưới và 15% bên phải cho nút của app). Đủ lâu để đọc hai lần. Poppins bản Google không có bộ chữ tiếng Việt, nên dùng FzPoppins hoặc Roboto. Font nào cũng thử với "Ấm ữ ệ ợ đ Ẵ" trước.
- **Xếp track**: V1 là mạch chính, V2 trở lên cho cảnh chồng và title. A1 tiếng gốc, A2 đến A8 lời và SFX, nhạc ở track dưới cùng. Khi đổi bài, để hai bài gối nhau trên hai track rồi fade chéo trong Resolve.
- **Shot dự phòng**: đặt sau điểm kết của video, cách một khoảng trống, chỉ trong timeline gửi cho người dùng. Preview và bản xuất dùng plan không có phần này.

**Bản quyền nhạc.** Dự án cá nhân: dùng nhạc người dùng đưa, kể cả nhạc có bản quyền, không dừng lại hỏi giấy phép; ghi `licenses.csv` là "người dùng cung cấp". Dự án có thu tiền hoặc quảng cáo thì theo luật sau: chữ "free music" trên YouTube không phải bằng chứng. Mở trang giấy phép ở nguồn gốc (YouTube Audio Library, Pixabay, trang của tác giả), rồi ghi `licenses.csv`: file, tác giả, link, loại giấy phép, có cần ghi nguồn không, được dùng thương mại không, ngày tải. Không xác minh được thì không dùng. Ở cả hai loại dự án: không tải nhạc từ YouTube hay Spotify, không gỡ khóa file.

## Đặt nhạc theo cảm xúc

Nhạc đi từ nhỏ, dâng dần, tới đỉnh, rồi xuống êm. Người xem không được thấy nhạc bị thay hay bị tắt khi cảm xúc đang lên.

- **Một bài chủ đạo.** Số bài tối đa: phim dưới 90 giây 1 bài, tới 2:30 là 2, tới 4:00 là 3, mỗi 90 giây thêm được 1 bài.
- **Chỉ đổi bài khi sang chương**, không đổi khi nhạc đang dâng, không đổi trong 8 giây quanh đỉnh. Bài mới vào ở phách 1, bài cũ xuống hoặc ngân ra bên dưới.
- **Đỉnh của bài trùng đỉnh câu chuyện**, lệch không quá 2 giây. Tính từ `do.json`: `start` của bài = giây đỉnh trên phim trừ (đỉnh trong bài trừ `in`).
- **Không kéo từng đoạn về cùng một độ to.** Mỗi bài một `gain` duy nhất; lên xuống là của bài nhạc. Chỉ hạ thêm bằng `muc` khi có lời. Có lời thì tránh đoạn có người hát.
- **Đi xuống bằng đoạn lắng thật của bài**, kết bằng đoạn kết thật. Bài phải dừng giữa chừng thì đặt đuôi ngân sau chỗ dừng: `python Project/Docs/nhac.py duoi Sound/Music/x.mp3 --tai 58.2 --dai 2 --ra Sound/Music/Duoi/x.wav`.
- **Lặng có chủ ý** được, tốt nhất ngay trước đỉnh, nhưng phải ghi trong `cam-xuc.json` với `"lang": true` và lý do.

Hình đi theo nhạc: đoạn dâng shot ngắn dần, đỉnh giữ shot dài, đoạn lắng thưa cắt. Dựng xong chạy:

```
python Project/Docs/nhac.py soi Project/Docs/plan.csv --fps 30
```

Sửa mọi dòng `LOI`, tối đa 2 lần. Vẫn còn thì cứ gửi, ghi rõ mốc giây và lý do còn sai trong tóm tắt. `DAT` chỉ là đúng số đo, chưa phải là hay.

## Nhịp nhạc

`nhac.py do` cho BPM và phách đầu. Muốn có sẵn mốc mỗi 4 phách thì chạy `python Project/Docs/vedit.py beat Sound/Music/theme.wav`. Đặt điểm cắt quan trọng trùng mốc (cộng `start` và trừ `in` của bài nhạc), không cần mọi cắt đều trúng. Nếu báo `YEU`, hoặc BPM có thể bị gấp đôi hay một nửa, thì nhờ người dùng nghe. Nhạc dài hơn video: cắt bỏ một đoạn có độ dài là bội số của 4 phách rồi nối hai phần, và để bài kết thúc tự nhiên.

## plan.csv

Mỗi dòng là một clip, theo thứ tự thời gian trên từng track. Lưu UTF-8.

```
track,file,in,out,start,fade,lut,gain,note
V1+A1,../../Video raw/A roll/C001.mp4,1.0,4.0,,,,-3,SC01 mở đầu
V1,../../Video raw/B roll/C007.mp4,2.0,5.0,,16,,,SC02 dissolve 16 frame
V1,../../Converted/SC03_MISSING.mp4,0,3,,,,,MISSING SC03
V2,../../Graphics/Others/title.mov,0,2,1.0,,,,
A2,../../Sound/Music/theme.wav,0,9,0,,,-18,
```

- `in`, `out`, `start` tính bằng giây. `start` trống nghĩa là nối ngay sau clip trước trên track đó. Đường dẫn tính từ folder chứa plan.
- Cột thêm khi cần, không dùng thì đừng tạo cột:
  - `toc`: tốc độ clip, `0.1` tới `10`; số âm là tua ngược. `in` và `out` vẫn là giây trong file gốc.
  - `hinh`: đặt hình trong khung và màu, các mục cách nhau bằng dấu cách. `co` cỡ (1 là vừa khung), `x` `y` lệch khỏi giữa (1 là một bề ngang hoặc một chiều cao khung), `xoay` độ, `mo` độ đậm 0 tới 1, `lat` `n`/`d`/`nd`, `vua` `tron`/`kin`, `nen` `den`/`mo` (nền mờ cho video dọc trong khung ngang), `ct` `cl` `cp` `cd` cắt mép trên, trái, phải, dưới 0 tới 0.9, `sang` `tuong` `am` `bao` -1 tới 1. Đổi dần theo thời gian: `giá trị@giây từ đầu clip~nhịp`, nối bằng `>`; nhịp là `em`, `deu`, `vao`, `ra`. Ví dụ zoom chậm vào mặt: `co:1@0~em>1.15@3~em`.
  - `fx`, `chuyen`, `chu`, `kieu`: hiệu ứng, bộ lọc, chuyển cảnh, chữ. Cách viết và danh sách tên ở `3b-hieu-ung-va-chu.md`. Motion graphic cũng nằm ở `chu` và `kieu`, đọc `3c-do-hoa.md`.
  - `lopdb`: âm lượng cả lớp tiếng (dB), hoặc `tat`. Người dùng đặt trong app, giữ nguyên.
- Ảnh tĩnh đặt như clip: `in` là 0, `out` là số giây hiện trên phim.
- `V1+A1` lấy cả hình lẫn tiếng. `fade` là số frame dissolve từ clip trước sang, cần dư nửa số đó ở hai clip. `gain` tính bằng dB. `note` thành marker. Ở dòng nhạc riêng (`A2`...), `fade` là số frame fade vào và ra trong bản preview.
- `muc` (cột tùy chọn, cho dòng tiếng): âm lượng lên xuống trong một clip, dạng `giây:dB giây:dB`, giây tính từ đầu clip, cộng thêm vào `gain`. `12:0 12.5:-7 18:-7 19.5:0` là hạ 7 dB từ giây 12,5 tới 18 rồi trở lại trong 1,5 giây.
- `gain` là số dB cộng thêm, hoặc `=-27` để tự đo đoạn đó và đưa về mức -27 dB trung bình.
- Cột tùy chọn cho `prep`, bỏ hẳn cũng được: `rotate`; `cx`, `cy` từ 0 đến 1 để chọn phần giữ lại khi cắt khung (0 là trái/trên, 0.5 là giữa); `zoom` (1.3 là phóng 130%, quá 1.5 sẽ mềm hình); `slow` (2 là chậm gấp đôi, shot dài ra gấp đôi và mất tiếng). `push` là zoom chậm (0.05 đẩy vào, -0.05 lùi ra). `slow` chỉ mượt tới mức fps source chia fps timeline (60 fps trên timeline 30 là 2); chậm hơn là giật. Với clip time-lapse, `slow` 4 đến 6 hòa các khung nhảy vào nhau, nhưng cú nhảy có sẵn trong source thì vẫn còn: chọn đoạn khác.
- `clean` (cột tùy chọn cho `prep`): `giong`, `giong-manh`, `nhe`, `san`, `xa`, hoặc một chuỗi bộ lọc FFmpeg đặt trong ngoặc kép. Nên đặt ở dòng tiếng riêng (`A1`, `A2`...) để chỉ tạo file wav; đặt ở dòng `V1+A1` sẽ phải chuyển đổi cả hình. Tiếng đã lọc nằm trong file mới nên đi theo timeline sang Resolve, còn file gốc giữ nguyên.
- Chữ: dùng cột `chu` để người dùng còn sửa được. Chỉ khi cần file `.mov` rời mới dùng `python Project/Docs/vedit.py card "Dòng lớn" Graphics/Others/title.mov --sub "dòng nhỏ" --alpha --x 0.5 --y 0.8 --sec 3 --fps 30 --font "<đậm.ttf>" --font2 "<mảnh.ttf>"`.

Viết `plan0.csv` trỏ thẳng vào source gốc, rồi để `prep` chuyển đổi mọi clip cần thiết và ghi ra plan mới:

```
python Project/Docs/vedit.py prep Project/Docs/plan0.csv Converted plan.csv --fps 30 --fill 1080x1920
```

- `prep` kiểm tra cả plan trước (file thiếu, in/out ngoài file, thiếu tiếng) rồi mới đổi, và giữ tiếng khớp hình với clip có tiếng bắt đầu muộn.
- `prep` chỉ lấy đoạn được chọn, dư tối đa 1 giây mỗi đầu. Clip không cần đổi thì giữ nguyên file gốc. Dòng tiếng trỏ vào clip máy quay được tách thành `.wav`. Muốn sửa bản dựng thì luôn sửa `plan0.csv` rồi chạy lại; file đã có được dùng lại nên chỉ mất vài giây.
- `--fill` cắt các clip khác tỷ lệ cho đầy khung, tránh viền đen trong video dọc. Đánh đổi: phần bị cắt không lấy lại được trong Resolve. Xem lại từng clip bị cắt xem có mất đầu, mất mặt không và chỉnh `cx`, `cy`. Bỏ `--fill` nếu người dùng muốn tự chỉnh khung.
- Clip 8-bit khoảng 0,4 GB mỗi phút source ở 1080p. Clip 10-bit thành DNxHR HQX khoảng 1,7 GB mỗi phút ở 1080p30, gấp 4 ở 4K. Ước tính trước khi chạy.

```
python Project/Docs/vedit.py build Project/Docs/plan.csv "Project/DR/TenDuAn_Edit_001" --fps 30 --name "TenDuAn_[OFFLINE]_Edit_001"
python Project/Docs/vedit.py preview Project/Docs/plan.csv "Export/Preview/Edit_001.mp4" --fps 30
```

**Một lệnh thay cho bốn** (`build`, `preview`, `match`, `qc`), nên dùng khi gửi bản dựng:

```
python Project/Docs/vedit.py xong Project/Docs/plan.csv "Export/Preview/Edit_001.mp4" --fps 30 --size 960x540 --timeline "Project/DR/TenDuAn_Edit_001" --name "TenDuAn_[OFFLINE]_Edit_001" --cho davinci
```

Đọc cả phần `match` và `qc` nó in ra; ảnh màu ở `Edit_001.mau.jpg`, storyboard ở `Edit_001.board01.jpg`. `--cho premiere` khi brief ghi Premiere. Trong dự án của app Mebo, sửa một cảnh rồi chạy lại chỉ dựng lại cảnh đó và mối nối cạnh nó.

`build` từ chối plan bị chồng clip, thiếu handle, sai fps hoặc codec cần chuyển đổi. Hãy sửa plan, đừng lách. Video dọc thì thêm `--size 720x1280` cho preview. Sau đó chạy `qc` với `--plan` trên bản preview và đọc hết các trang storyboard trước khi gửi.

## Tự chấm trước khi gửi

Xem lại storyboard và kết quả `pace` như một người xem khó tính, rồi trả lời từng câu. Chạy thêm `kiem_kho_tang.py G3` trước khi gửi. Câu nào "không" thì sửa trước, đừng gửi kèm lời xin lỗi:
1. Tắt chữ đi, người lạ có hiểu chuyện gì đang diễn ra không?
2. 5 giây đầu có lý do để xem tiếp không?
3. Có đoạn dồn và ngay sau đó có shot giữ không?
4. Có hình nào ở đầu quay lại với nghĩa khác không?
5. Bỏ thử từng shot: shot nào mất đi mà chuyện vẫn nguyên thì cắt.
6. Có khoảng lặng và ít nhất một chỗ tiếng thật được nghe rõ không?
7. Hình nặng nhất có được giữ lâu nhất và nằm đúng chỗ không?
8. `nhac.py soi` còn dòng `LOI` nào không?
9. Phim có thể loại Hài: `pace` còn dòng `XEM LAI hai` nào không? Tắt tiếng xem storyboard, miếng nào vẫn hiểu được?

**G3:** gửi preview, bảng cảnh theo mốc thời gian, placeholder còn lại và 1 đến 3 câu hỏi về nhịp hoặc lựa chọn. Góp ý có mốc thời gian (từ chat hoặc Frame.io) thì chuyển thành bảng: Mốc | Yêu cầu | Cách sửa | Xong chưa, sửa hết rồi gửi bản Edit số tiếp theo kèm bảng đó. Góp ý mâu thuẫn hoặc cần footage không có thì hỏi lại. Lặp đến khi chốt hình rồi mới làm màu kỹ, vì đổi cắt sau khi grade sẽ tốn công gấp đôi.
