# Thiết kế: mã cảnh theo kịch bản và cảnh quay lặp

Ngày 28/12/2026. Người dùng đồng ý từng phần khi trao đổi và cho làm tiếp cùng ngày.

**Khác với bản thiết kế khi làm:** không thêm cột `nen_dung` và `nhom_may`, vì `verdict` và `scan/nhom.csv` đã đủ. Nhãn A/B/C đọc từ `bang.csv`, đổi ở thanh Đặt mã. Chép lời nói là việc AI làm khi cần, không tự chạy. Kịch bản không có mã thì đánh S1, S2...

## Vì sao làm

Một cảnh thường được quay nhiều lần, cùng góc hoặc khác góc. Hiện clip mang tên máy quay, nên bạn không thấy ngay cảnh nào đủ, cảnh nào thiếu, bản nào thay được cho bản nào. AI cũng phải xem kỹ từng clip dù chúng gần giống nhau, tốn token.

Xong đợt này: mỗi clip có mã theo kịch bản, các bản quay của cùng cảnh nằm cạnh nhau, và bước Dựng phim biết chúng là một cảnh để chọn bản.

**Không làm ở đợt này:** nhạc theo từng phần, mark in/out, lọc giọng, hiệu ứng, project CapCut. Mỗi việc là một đợt riêng.

**Không được xảy ra:** đổi tên file trước khi bạn duyệt; AI sửa mã bạn đã nhập; clip không khớp kịch bản bị giấu đi; mất tên gốc.

## Các cách đã cân nhắc

1. **Máy gom trước, AI xếp sau (bạn chọn).** Ít token, có lúc gom nhầm nhưng bạn sửa được.
2. AI xem kỹ từng clip. Ít nhầm hơn, nhưng quay 5 lần thì tốn khoảng 5 lần.

## Mã cảnh

| Trường hợp | Mã |
|---|---|
| Kịch bản có mã (A5, 12B, Cảnh 3) | Giữ đúng mã. "Cảnh 3" thành `3` |
| Có kịch bản nhưng không có mã, hoặc không có kịch bản | Tự đánh `S1`, `S2`... theo thứ tự nội dung (dùng S để khỏi lẫn với A/B/C-roll) |
| Bạn tự nhập | Luôn thắng, AI không đổi được |

- **Hậu tố:** bản quay sớm nhất giữ mã gốc, bản sau là `.1`, `.2`. Quay 3 lần: `A5`, `A5.1`, `A5.2`. Không có giờ quay thì theo tên file.
- **Kịch bản đã dùng dấu chấm** (cảnh 5.1, 5.2): hậu tố đổi thành `5.1-1`, `5.1-2` để không nhầm bản quay với cảnh.
- **Một clip chứa nhiều cảnh:** mang mã cảnh đầu, kèm ghi chú "có cả A6". Cảnh A6 không bị báo thiếu.
- **Không khớp cảnh nào:** không có mã, vẫn hiện ở nhóm "Ngoài kịch bản", giữ tên file cũ.
- AI chỉ ghi mã gốc. Hậu tố do Mebo tính, nên không bao giờ có hai file trùng tên.

## Tab Phân loại

```
[Tất cả 42] [Đã chọn 30] [Không chọn 12]
[A-roll 12] [B-roll 22] [C-roll 8]      Sắp xếp: [Theo kịch bản]

 A5  Cô giáo vào lớp                              3 bản quay
 ✓ [ảnh]        [ảnh]         [ảnh]
 A-ROLL         A-ROLL        A-ROLL
 A5             A5.1          A5.2
                khác góc      rung

 A6  Sân trường                                   Chưa có clip

 Ngoài kịch bản                                   4 clip
```

- **Nhãn A/B/C-roll** ở góc dưới ảnh, mỗi loại một màu và luôn có chữ. Bấm vào nhãn để đổi loại.
- **Lọc:** loại A/B/C dùng chung được với Đã chọn, Không chọn.
- **Sắp xếp:** thêm "Theo kịch bản", là mặc định khi clip đã có mã. Các kiểu cũ còn nguyên.
- **Nhập mã:** bấm vào tên dưới ảnh rồi gõ. `a7`, `A 7` đều hiểu là A7. Clip nhảy về đúng chỗ. Muốn bản khác giữ mã gốc thì bấm "Làm bản gốc" trên clip đó.
- **Nhập cho nhiều clip:** nút "Nhập mã" bật chế độ đánh dấu riêng, không lẫn với dấu tích chọn vào phim. Gõ một mã, Mebo chia hậu tố theo giờ quay.
- Gõ mã chưa có trong kịch bản thì tạo cảnh mới, xếp cạnh mã gần nhất (A7B sau A7).
- **Cảnh chưa có clip** vẫn hiện một dòng, để biết phần nào thiếu.
- Mã, loại A/B/C đổi được tới khi duyệt chuyển source. Muốn đổi sau đó thì bấm "Đưa source về chỗ cũ" trước. Chọn và bỏ clip vẫn đổi được như hiện nay.

## Đổi tên file

- Chỉ đổi khi bạn duyệt chuyển source, cùng một bước: `C0012.MP4` thành `Video raw/A roll/A5.1.MP4`. Đuôi file giữ nguyên.
- Bảng duyệt hiện tên cũ và tên mới cạnh nhau.
- Sổ di chuyển lưu tên cũ. "Đưa source về chỗ cũ" và xóa dự án trả đúng tên cũ, đúng chỗ cũ.
- Chỉ đổi tên file video có mã. File âm thanh rời và file phụ của máy quay giữ tên cũ.
- Ký tự Windows không cho đặt tên bị thay bằng `-`.

## Máy gom, AI xếp

1. **Quét** như hiện nay, mỗi clip một ảnh 9 khung.
2. **Máy so** các khung hình với nhau, kèm giờ quay, để gom clip giống nhau. Chạy trên máy, không tốn token. Ngưỡng đặt chặt: thà sót cho AI gộp còn hơn gom nhầm.
3. **Có faster-whisper thì chép 30 giây tiếng đầu** của clip có tiếng, khi kịch bản có thoại. Không có thì bỏ qua, không bắt cài.
4. **AI nhận:** ảnh 9 khung của một clip mỗi nhóm, ảnh gộp cỡ nhỏ của các clip còn lại, lời chép được, và kịch bản. AI ghi mã, loại A/B/C, gộp cảnh khác góc, tách nhóm bị gom nhầm, chấm bản nên dùng.
5. Clip bị nghi mờ hoặc rung thì AI vẫn soi cỡ lớn trước khi loại, như quy trình hiện nay.

AI làm sai định dạng hoặc bỏ sót clip: clip đó hiện "Chưa có mã", không chặn bạn làm tiếp.

## Bước Dựng phim

- AI nhận danh sách bản quay của từng cảnh, và bản nào bạn đã bỏ.
- Khi dựng, AI chọn bản theo: đúng thoại và diễn xuất, nét và vững, nối khớp với cảnh trước sau. Kèm một câu lý do.
- Cùng một cảnh xuất hiện hai lần trong phim mà không phải đổi góc có chủ ý thì Mebo báo để AI hoặc bạn xem lại.
- **Bạn đổi bản:** dừng ở cảnh nào, Mebo hiện mã cảnh và nút "Bản quay 1/3". Bấm vào thấy các bản cạnh nhau, xem thử và chọn. Lựa chọn thành một ghi chú tại đúng đoạn đó và gửi cùng các ghi chú khác. AI dựng lại, chỉnh điểm cắt cho bản mới.

```
 Cảnh A5  Cô giáo vào lớp          [Bản quay 1/3]
   [ảnh] A5       [ảnh] A5.1       [ảnh] A5.2
   Đang dùng      Dùng bản này     Dùng bản này
```

## Dự án đang làm dở

Dự án cũ không bị đổi tên hay xếp lại. Không có mã thì tab Phân loại hiện như bản 0.18.0. Quay về bước chọn source thì lần phân loại sau dùng cách mới.

## Cách ghi (cho người viết mã)

- `inventory.csv` thêm cột `nhom_may` (máy ghi), `ma`, `loai`, `ma_phu`, `nen_dung` (AI ghi). Mã và loại người dùng nhập nằm ở `app/chon.json`, `phanloai.ap` chép vào bảng trước mỗi lượt.
- `app/canh-kich-ban.json`: danh sách cảnh `{ma, ten}` đúng thứ tự, AI ghi, Mebo kiểm.
- Lúc duyệt, Mebo sinh `bang.csv` từ bảng quét và thêm cột tùy chọn `ten`; `tao_du_an.py` không thấy cột này thì chạy như cũ.
- `canh-phim.json` giữ mã `SCxx` nội bộ, thêm `ma` để hiện và để kiểm.
- Kiểm tra cảnh lặp dò theo file gốc trong kế hoạch dựng, không dò theo tên đoán.

## Coi là xong khi

- Mã dạng A5, 12B, Cảnh 3, 5.1 và kịch bản không mã đều ra đúng tên.
- Nhập một mã, nhập nhiều clip, đổi bản gốc: thứ tự và hậu tố đúng, không trùng.
- Chuyển source, dừng giữa chừng, chạy lại, đưa về: tên và nội dung từng file khớp ban đầu.
- Bộ phim giả có clip cùng góc, khác góc, và hai cảnh khác nhau quay cùng chỗ: ghi lại số clip gom đúng, gom nhầm.
- Đo token cách mới với cách cũ trên cùng phim giả bằng Claude. Gemini đo sau ngày 3/1/2027, khi bạn đồng ý.
- Dự án làm từ 0.18.0 mở lại vẫn chạy.

**Chưa chắc:** máy gom đúng tới đâu với video điện thoại thật. Phim giả chỉ cho biết phần nào, nên cần bạn thử trên source thật và báo lại.
