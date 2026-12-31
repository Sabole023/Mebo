# Dựng phim hài

> Phần 9 của kho tàng editor. **Chỉ dùng khi người dùng chọn Hài trong Thể loại.** Khi dùng thì bắt buộc làm theo. Khi hai chỗ nói khác nhau, xem mục "Khi các nguồn khác nhau" trong SKILL.md.

**Mức chứng cứ:** 30 video hài, Việt và nước ngoài. **[xem]** xem khung hình và đo điểm cắt, chỗ lặng, độ to; **[đọc]** lời giảng của người dạy dựng hài; **[suy ra]** lý do vì sao cười, hoặc nối từ hai loại trên. Không nghe được giọng diễn và tiếng cười, nên số đo chỉ là điểm thử. Danh sách nguồn ở `nguon-da-xem.md`.

## 1. Đánh dấu miếng hài trước khi dựng

Miếng hài có bốn phần. Tìm đủ bốn phần trong source rồi mới dựng; thiếu gài hoặc thiếu chốt thì đó chưa phải miếng hài.

| Phần | Việc của nó | Thường giữ |
|---|---|---|
| **Gài** | Cho người xem đoán chuyện sẽ đi hướng nào. Rõ và bình thường | 2 đến 6 s |
| **Nghỉ** | Im, để người xem đoán xong. Có miếng không cần | 0,5 đến 1,4 s |
| **Chốt** | Chuyện rẽ sang hướng khác. Một thứ duy nhất | Đủ hiểu, rồi cắt |
| **Phản ứng** | Mặt người khác, hoặc hậu quả. Cho phép người xem cười | 1 đến 2 s |

- Ghi vào cột `note` của `plan.csv`, số là số miếng: `[gài 1]`, `[nghỉ 1]`, `[chốt 1]`, `[phản ứng 1]`. Ở phần gài ghi thêm kiểu miếng lấy ở mục 2: `[gài 1: lặp ba]`. Khoảng nghỉ nằm trong một clip dài thì ghi giây tính từ đầu clip: `[nghỉ 1: 2.4-3.2]`. Một clip mang nhiều dấu cũng được: `[chốt 1] [phản ứng 1]`.
- `vedit.py pace` và `vedit.py xong` đọc các dấu này và in `XEM LAI hai` khi thiếu phần, khi có tiếng hoặc chữ đè lên chỗ nghỉ, khi một kiểu lặp từ ba lần, khi các miếng rơi cách đều nhau. Xem lại từng dòng; giữ vì cố ý thì nói lý do.
- Ở G2 gửi bảng miếng hài: số, kiểu, clip gài, clip chốt, clip phản ứng, chỗ thiếu. Người dùng chọn miếng nào giữ. **Bạn không biết chắc miếng nào buồn cười**, nên nói miếng nào mạnh nhất theo bạn và vì sao, rồi để họ quyết.
- Không bịa miếng hài không có trong source, không làm người thật thành trò cười ngoài ý họ. Đùa về ngoại hình, tai nạn, trẻ em, hoặc trò hơi bậy thì hỏi trước.

## 2. Mười hai kiểu miếng hài

Mỗi kiểu ghi: dấu hiệu nhận ra trong source, cách dựng, mốc xem mẫu, khi nào không dùng.

- **Lặng rồi cắt sang hậu quả.** Dấu hiệu: có trước và sau, thiếu cảnh chính, hoặc cảnh chính không nên chiếu. Giữ mặt người, tắt hẳn tiếng, cắt thẳng tới kết quả ở toàn cảnh. [Hết Cứu](https://youtu.be/hciY5idfyRE) im 1,4 s rồi cắt ở 0:38; [1977 Vlog](https://youtu.be/5V39cdKw9fc) 1:54 đến 2:11 thay cảnh chính bằng cây cối rồi sang sáng hôm sau. [xem] Cùng họ: nhân vật vừa nói chắc chắn không làm, cắt thẳng tới lúc đang làm. [đọc] Không dùng khi hậu quả cần giải thích bằng lời.
- **Lặp ba lần, lần ba đổi.** Dấu hiệu: một việc làm đi làm lại, nhiều take giống nhau. Hai lần đầu cùng góc, cùng thứ tự cú, để thành khuôn; lần sau ngắn dần; lần ba đổi đúng một thứ. [Shaun of the Dead](https://youtu.be/MeJzHSxRq40) kể ba kế hoạch bằng cùng chuỗi hình, dài khoảng 19, 13 rồi 12 s, mỗi lần đổi nơi tới và thứ cầm trên tay; [Kem Xôi TV](https://youtu.be/7tw8e3bP3vE) 1:50 đến 2:58 hai lần nhặt đồ trả lại đều êm, lần ba có người lấy ví chạy thật. [xem] Không dùng khi hai lần đầu chưa đủ giống nhau.
- **Hiểu lầm.** Dấu hiệu: hai người nói về hai chuyện khác nhau. Người xem phải biết cả hai phía trước nhân vật. Cắt mặt người nghe sau từng câu, mỗi lần khó hiểu hơn; khi vỡ ra thì chuyển toàn cảnh và cho chuyện chạy nhanh hẳn. [FAPtv](https://youtu.be/jmMW5-UsJIc) 13 cú trong 31 s, kết bằng cảnh đuổi nhau. [xem] Không dùng khi lời thoại nghe không rõ, trừ khi có phụ đề.
- **Nhại thói quen ai cũng gặp.** Dấu hiệu: một người đóng, nhiều chi tiết nhỏ. Một dòng chữ đặt tình huống, rồi mỗi 1 đến 5 s một chi tiết; không cần cú chốt lớn. Đổi vai bằng áo, kính, nhãn chữ nhỏ. [con Cò đây](https://www.tiktok.com/@littlequanzz/video/7501909755888291080), [Việt Phương Thoa](https://youtu.be/xy9hSfXmRj8): kiểu của con chỉ một cú khoảng 5 s, kiểu của mẹ là bốn bộ đồ dồn trong khoảng 7 s. [xem] Chi tiết yếu thì bỏ, đừng kéo cho đủ dài.
- **Đảo thái độ.** Dấu hiệu: cùng một người có hai giọng, hai vẻ mặt trái ngược. Dán sát hai đoạn, không chuyển cảnh mềm. con Cò đây, video trên, từ nựng em bé sang nghiêm mặt ở 0:59; nghỉ khoảng 0,5 s nằm sau cú cắt. [xem] Không dùng khi hai đoạn khác ánh sáng quá nhiều.
- **Làm quá một chuyện nhỏ.** Dấu hiệu: chuyện vặt nhưng người diễn nghiêm túc. Dựng như phim hành động: cú ngắn dần, cận dần, rồi thả về bình thường. [Hot Fuzz](https://youtu.be/fuEG_PSb_Ts) tám cú từ 1,9 xuống 0,6 s trong 0:03 đến 0:11; 1977 Vlog 0:34 đến 0:41 hạ tiếng khoảng 20 dB, ba cú cận. [xem] Mỗi phim một lần.
- **Nhái thể loại, đổi đúng một thứ.** Dấu hiệu: source gợi tới MV, phim điều tra, phim tài liệu, bản tin. Màu, khung, nhạc, kiểu máy làm thật giống bản gốc; chỉ một thứ lạc quẻ. [1977 Vlog](https://youtu.be/5V39cdKw9fc) 0:14; [Huỳnh Lập](https://youtu.be/0qJj49UZvN8) dựng như MV tình cảm, chớp trắng ở mỗi lần rung động. [xem] Đổi từ hai thứ trở lên thì người xem không biết nhìn vào đâu. [đọc]
- **Một khung đứng yên, chuyện xảy ra ở mép hoặc phía sau.** Dấu hiệu: cú dài, khung có chỗ trống. Đừng cắt, đừng phóng, đừng chỉ mũi tên; để người xem tự thấy. [Edgar Wright](https://youtu.be/3FOzD4Sfgag) 5:16 tay thò vào khung; [Kem Xôi TV](https://youtu.be/7tw8e3bP3vE) 0:28 đến 1:47 một cú 79 s, lúc hai người nói thì chuyện diễn ra ở nền, sau cùng chỉ còn khung trống. [xem] Không dùng khi màn hình dọc nhỏ mà việc ở nền chiếm dưới một phần mười khung.
- **Cùng khung, hai kết quả.** Dấu hiệu: hai người làm cùng một việc, hoặc một chỗ trước và sau. Giữ nguyên góc và cỡ. Hot Fuzz: người đầu vượt mọi hàng rào trong một cú 17 s (1:09 đến 1:26), chen mặt bạn khoảng 1,5 s gần như im tiếng, về đúng khung đó thì người bạn làm sập rào. [xem] Lệch khung thì phóng và đặt lại bằng cột `hinh` cho khớp.
- **Cộng dồn hoặc bớt dần.** Dấu hiệu: nhiều người, nhiều món, nhiều lần. Cùng một góc, mỗi lần cắt thêm một người hoặc bớt một người. [Văn phòng GenZ](https://youtu.be/8lpeBwrMvyo) mỗi cú thêm một người vào khung; [Brooklyn Nine-Nine](https://youtu.be/HlBYdiXdUa8) từng người hát nối vào rồi cận mặt nạn nhân kéo về chuyện thật ở 1:05 và hết cảnh sau 2 s; [con Cò đây, lớp học](https://www.tiktok.com/@littlequanzz/video/7567342713427938568) cả nhóm vơi dần tới khi còn một người đi về, từ vui sang chạnh lòng. [xem; cảm giác cuối là suy ra]
- **Càng sửa càng hỏng.** Dấu hiệu: người vụng, việc nhỏ thành to. Mỗi vòng ba cú: việc làm, kết quả tệ hơn, mặt người gây ra. [Mr Bean](https://youtu.be/QTli1HU9axY): một cú 17 s chỉ để chờ hắt hơi (2:19 đến 2:36), rồi mặt giữ khoảng 4 s ở 2:51, sau đó vòng sửa dồn dập, 1,5 đến 5,5 s một cú. [xem] Không giải thích bằng chữ.
- **Chèn hình so sánh.** Dấu hiệu: vlog có lời nói quá, hoặc vẻ mặt giống thứ gì đó. Hình chèn dưới 1 s rồi về ngay. [Jenny Huỳnh](https://youtu.be/8Harvhvwgo8) 2:07 chó nhỏ xen hai hình chó dữ, khoảng 0,5 s mỗi hình; 1:52 đổi đen trắng khoảng 0,3 s. [xem] Hình phải là của người dùng hoặc có quyền dùng; không có thì dùng sticker, chữ hoặc hiệu ứng trong app.

## 3. Nhịp

| Phim mẫu | Trung bình một cú | Ghi chú |
|---|---|---|
| Vlog vui, nhiều hình chèn (Jenny Huỳnh) | 1,7 s | Đoạn dồn 0,5 đến 1 s, đoạn kể để 5 đến 9 s |
| Phim ngắn có thoại, một cảnh (FAPtv, Hết Cứu) | 2,4 đến 2,8 s | Mỗi câu một mặt |
| Phim hài điện ảnh (Shaun of the Dead) | 2,3 s | Chuỗi hình nhanh xen thoại thường |
| Sitcom (Brooklyn Nine-Nine, The Office) | 2,8 đến 5,6 s | The Office có cú 32 s không cắt, rồi cắt ngang giữa tiếng hét |
| Tiểu phẩm Việt, một người đóng (con Cò đây, 1977 Vlog) | 4,8 đến 6 s | Cười nhờ diễn, ít cắt |
| Hài hình thể (Mr Bean) | 5,3 s | Cần thấy trọn động tác |

[xem] Nhanh hay chậm đều có phim được nhiều người xem, nên không ép phim về một con số.

- **Cắt sát sau chốt.** Người dạy kể chỉ bớt 6 khung hình, chỗ im re đã thành chỗ cười. [đọc, [Austen Menges](https://youtu.be/iEmaCsCCmfY)] Nên thử ba bản: cắt ngay, muộn 4 khung, muộn 8 khung. [suy ra]
- **Kéo dài thì phải thấy là cố ý.** Đặt cạnh đoạn nhanh, dài hẳn chứ không hơi dài. Tiếng bước chân đi lâu quá mức được dựng dài hơn bản đầu và buồn cười hơn. [đọc, [Daniel Thrasher](https://youtu.be/sbUrWuyJ43Q) 10:40 đến 11:20]
- **Miếng mạnh cách nhau không đều.** Hai miếng nhỏ sát nhau, một đoạn thở, rồi miếng lớn. Rơi đúng mỗi 10 giây thì người xem đoán được. [suy ra]
- **Kết ở chỗ cười to nhất.** Hết miếng cuối thì dừng trong 1 đến 2 s, đừng thêm lời dặn. [đọc, Daniel Thrasher 21:50; Hết Cứu và Brooklyn Nine-Nine đều kết như vậy]
- **Cắt nhanh dần chỉ có nghĩa khi điểm đầu chậm.** Làm quá một chuyện nhỏ mà vào ngay cú 0,6 s thì mất thang để leo. [suy ra]

## 4. Khung hình cho miếng cười

- **Người lố cần một người bình thường.** Mặt người bình thường là đại diện cho người xem. Có hai người đều lố thì không ai biết nhìn vào đâu. Source thiếu người này thì cắt về toàn cảnh yên ắng, nó làm đúng việc đó. [đọc, Daniel Thrasher 13:30 đến 14:10 và 16:45]
- **Chuyện điên rồi về thực tế.** Đoạn lố dùng cận và nhạc; về thực tế dùng rộng, tắt nhạc. Đi qua lại hai thế giới này, đừng ở lì một bên. [đọc, cùng video]
- **Miếng cười chỉ đúng ở một góc.** Thử góc cho thấy mặt người trước, thứ sắp gây chuyện ở sau. Người xem thấy mà nhân vật chưa thấy. [đọc, [Buster Keaton](https://youtu.be/UWEjxkkB8Xs) 2:33 đến 3:23]
- **Hành động thì để rộng và trọn vẹn.** Cú ngã, cú nhảy, cú trượt cắt nhỏ ra sẽ mất cười. [đọc, Buster Keaton 7:16]
- **Thứ gây cười phải đọc được trong nửa giây.** Nhỏ quá thì thêm một cú cận rồi mới về toàn, hoặc phóng tới 130%. [đọc, Daniel Thrasher 19:00]
- **Phản ứng lấy ở đâu:** người đứng cạnh, người ở nền, chính người gây chuyện, một cái nhìn thẳng ống kính. Không ai phản ứng thì hậu quả trong toàn cảnh là phản ứng.

## 5. Tiếng và khoảng im

- **Nhạc tắt đột ngột là một cú chốt.** Tắt đúng khung hình chốt hoặc sớm hơn 0,5 đến 1,4 s. Đo ở Hết Cứu: im 1,4 s và 0,8 s; các khoảng dừng ở phim ngắn khác phần lớn 0,5 đến 1,4 s. [xem]
- **Trong chỗ nghỉ không có gì khác:** không nhạc, không tiếng meme, không chữ mới. Dùng cột `muc` hạ nhạc xuống từ 20 dB trở lên trong 0,1 s, rồi cho nhạc vào lại sau phản ứng. Tiếng nền rất nhỏ giữ lại để không giống lỗi mất tiếng.
- **Tiếng thật hơn tiếng meme.** Bước chân, ghế kêu, tay nắm cửa, nuốt nước bọt. Thu lại hoặc lấy tiếng rời, đặt đúng khung hình chạm. [đọc, Daniel Thrasher] Làm to hơn đời thật một chút. [suy ra]
- **Người ở ngoài cửa thì nghe như ở ngoài cửa.** Lọc bớt tiếng cao khi người nói bị khuất, bỏ lọc ngay khi họ bước vào. [đọc, cùng video 5:27 đến 6:20]
- **Tiếng meme:** một, hai lần cả phim, đặt ngay sau chốt, không đặt trên lời. Lấy trong `Project/Docs/kho/danh-sach.txt`, ưu tiên nhóm Của tôi.
- **Tiếng báo hiệu lặp lại.** Cùng một tiếng nhỏ mỗi lần một nhân vật xuất hiện; lần ba đổi hoặc để thiếu. [suy ra]

## 6. Chữ và hiệu ứng trong Mebo

| Cần | Viết trong `plan.csv` | Bao lâu |
|---|---|---|
| Dí sát mặt ở câu chốt | `fx` là `phong_cuoi:0.6` trên clip chốt | 0,3 đến 0,8 s |
| Va, ngã, giật mình | `rung:0.6@0~em>0@0.3` | 0,3 s |
| Nhớ lại, làm quá buồn | `den_trang` hoặc `mo_ao:0.5` | Hết đoạn |
| Rung động kiểu MV | `chop:0.6` đúng lúc nhìn thấy nhau | 0,2 đến 0,4 s |
| Che lời, mất sóng | Dòng lớp trên có `fx` là `nhieu_tv:0.8` | 0,2 đến 0,4 s |
| Chữ nói hộ suy nghĩ | `chu` 1 đến 4 từ, `kieu` là `k:ngo_ngac` hoặc `k:meme` | Đủ đọc, tối đa 1,5 s |
| Tên vai khi một người đóng nhiều vai | `chu`, `k:ten_nguoi`, đặt cùng một chỗ mỗi lần | Suốt lượt vai đó |

- Mỗi miếng một hiệu ứng là nhiều nhất. Chữ, rung, tiếng meme cùng rơi vào một chốt là ba trò tranh nhau.
- Chữ không nói trước câu chốt. Phụ đề của câu chốt hiện đúng lúc nói, không sớm hơn.
- [PewPew](https://youtu.be/bLJma8qW65Q) chỉ đưa lên chữ to những câu đáng nghe, kèm hình đầu người đang nói; phần còn lại để trống. [xem]
- Miếng tự nó đã buồn cười thì không thêm gì.

## 7. Lỗi làm mất cười

1. **Hai trò chồng lên nhau.** Tách ra: miếng này xong, về bình thường, rồi miếng kế. [đọc, Daniel Thrasher 18:20]
2. **Nói trước kết quả** bằng chữ, nhạc vui hoặc cú cận quá sớm.
3. **Thiếu phản ứng**, cắt sang chuyện khác ngay khi vừa chốt, người xem chưa kịp cười.
4. **Phản ứng dài quá** khi mặt không còn đổi. Hết đổi thì cắt.
5. **Nhạc vui chạy suốt.** Không còn chỗ im thì không còn chỗ chốt.
6. **Dùng một kiểu tới lần ba mà không đổi**, trừ khi lặp chính là miếng hài.
7. **Giải thích miếng đùa** sau khi đã chốt.
8. **Cắt giữa động tác hình thể**, người xem không tin nó xảy ra thật.
9. **Đùa ngay trong đoạn cảm động.** Để đoạn đó yên ít nhất 10 s, rồi mới tới miếng kế.

**Tự kiểm ở G3 và G5:** tắt tiếng xem storyboard, mỗi miếng còn hiểu được không; đọc hết `XEM LAI hai`; đếm số tiếng meme và hiệu ứng. Rồi nói rõ với người dùng: phần này cần người xem thật cười thử, hãy cho hai, ba người chưa biết chuyện xem và ghi lại giây họ cười.
