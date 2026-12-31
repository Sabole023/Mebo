---
name: dung-video
description: "Dựng video từ source gốc đến bản cuối theo kho tàng editor bắt buộc: phân loại, kiểm đủ cảnh, dựng, timeline DaVinci Resolve, chỉnh màu, xuất, QC. Dùng khi cần dựng, edit, cắt, lọc footage, chỉnh màu, làm vlog, recap, MV, social / edit raw video."
---

# Dựng video từ source gốc đến bản hoàn chỉnh

> **Bản gộp.** Skill này đã chứa toàn bộ nội dung của hai skill plugin `dung-video:dung-video` và `dung-video-cong-cu` (kể cả `vedit.py`), cộng kho tàng editor và cấu trúc thư mục riêng của người dùng. Chỗ nào khác nhau thì **theo bản này**. Không cần tách lại `vedit.py` từ `dung-video-cong-cu`.

## Skill đi kèm mỗi khi làm video

| Skill | Khi nào nạp | Dùng cho |
|---|---|---|
| Auto Editor (`auto-editor-31130:*`) | Tự động | Cắt khoảng lặng, chép lời, cắt theo lời nói, xuất sang Premiere hoặc Resolve |
| Superpowers (`superpowers:*`) | Tự động | Lên kế hoạch, kiểm chứng trước khi báo xong, gỡ lỗi |
| `antialgorithm` | **Hỏi người dùng trước** | Ý tưởng, tiêu đề, phong cách hình cần khác lạ |

Các skill này là công cụ; thứ tự làm việc và cổng duyệt vẫn theo file này. Khi Auto Editor cắt khoảng lặng, giữ hơi thở giữa hai câu và làm trên bản xuất ra, không ghi đè source.

Đầu ra chính là **một timeline mở được và chỉnh tiếp được trong Premiere hoặc DaVinci Resolve Free** (theo brief), kèm bản xem thử, LUT màu và báo cáo QC. Người dùng quyết định về sáng tạo. Bạn làm phần nặng, đề xuất rõ ràng và dừng ở các cổng duyệt.

Trả lời bằng ngôn ngữ người dùng đang dùng (mặc định tiếng Việt). Folder của skill: `${CLAUDE_SKILL_DIR}`. Mọi đường dẫn `quy-trinh/`, `kho-tang/`, `scripts/` và `ho-so-nguoi-dung.md` tính từ đó.

## Luật kho tàng (bắt buộc)

Kho tàng editor là cách dựng phải theo, không phải tài liệu đọc thêm. Ở **mỗi giai đoạn**, làm đủ 4 bước:

1. **Đọc trọn** file quy trình và các file kho tàng trong bảng dưới, bằng công cụ Read, **trước khi** làm. Không làm theo trí nhớ, không chỉ đọc phần đầu. Nếu hội thoại vừa được nén hoặc sang phiên mới, đọc lại các file của giai đoạn đang làm.
2. **Chọn phương pháp** hợp với footage và làm đúng từng bước của phương pháp đó.
3. **Ghi** vào `Project/Docs/kho-tang-ap-dung.md`, mỗi phương pháp một dòng. Cột Mục chép đúng tên mục trong file hoặc cụm in đậm đầu dòng (một phần tên cũng được). Mục không hợp thì ghi "Không dùng: lý do"; mỗi file bắt buộc cần ít nhất một dòng.
4. **Kiểm** trước khi gửi duyệt. Còn `FAIL` thì chưa được qua cổng. Gửi kèm bảng này (rút gọn) cho người dùng.

```
| Cổng | File | Mục | Áp dụng ở đâu |
|---|---|---|---|
| G3 | 5 | Món đồ mở ra ký ức | Shot 1 đến 9 (0:00 đến 0:21): mở bằng chiếc hộp, 7 hình vật đều quay lại sau 0:40 |
```

```
python Project/Docs/kiem_kho_tang.py G3 Project/Docs/kho-tang-ap-dung.md "${CLAUDE_SKILL_DIR}/kho-tang"
```

Script chỉ kiểm việc ghi chép. Ghi một phương pháp mà không làm trên timeline là báo cáo sai.

| Giai đoạn | Đọc quy trình | Đọc kho tàng | Cổng |
|---|---|---|---|
| 0. Chuẩn bị, brief | `quy-trinh/0-chuan-bi-va-brief.md`, `ho-so-nguoi-dung.md` | 1, 5 | G0 |
| 1. Nhập, phân loại | `quy-trinh/1-nhap-va-phan-loai.md` | 3, 4 | G1 |
| 2. Kiểm đủ source | `quy-trinh/2-kiem-du-source.md` | 1, 4, 10 | G2 |
| 3. Dựng | `quy-trinh/3-dung.md`; cần hiệu ứng, chuyển cảnh hoặc chữ thì thêm `quy-trinh/3b-hieu-ung-va-chu.md`; cần motion graphic (tiêu đề, số liệu, bảng tên, khung ảnh) thì `quy-trinh/3c-do-hoa.md` | 1, 3, 4, 5, 6, 8, 10 | G3 |
| 4. Bàn giao Resolve | `quy-trinh/4-ban-giao-resolve.md` | | |
| 5. Màu | `quy-trinh/5-mau.md` | 2, 4, 7 | G4 |
| 6. Xuất, QC | `quy-trinh/6-xuat-va-qc.md` | 3, 4 | G5 |

| Số | File trong `kho-tang/` | Có gì |
|---|---|---|
| 1 | `1-tong-quan.md` | Cách dựng theo loại video, cách mở và kết, góc máy, nhịp, chữ |
| 2 | `2-mau-mean-tinh.md` | Chỉnh màu từng bước, da, log, điện thoại, khớp máy |
| 3 | `3-dung-va-tieng-mean-tinh.md` | Lọc clip, lỗi nghiệp dư, nhạc, thoại, phụ đề, phim AI |
| 4 | `4-cac-thay-khac.md` | Cảm xúc, 9 cú một nơi, 7 kiểu cắt, âm thanh ba lớp, da |
| 5 | `5-mau-dung-mv-rice.md` | 12 mẫu dựng làm lại được, bảng chọn mẫu |
| 6 | `6-so-do-nhip-va-the-loai.md` | Số đo nhịp, chữ, khoảng lặng theo thể loại |
| 7 | `7-so-lieu-mau-va-tieng.md` | Thông số màu và tiếng, chỗ nào cần bản Studio |
| 8 | `8-moi-noi-va-chon-nhac.md` | Mối nối, nối tiếng, cảnh lặp, chọn đoạn nhạc, câu mở đầu |
| 9 | `9-hai.md` | Phim hài: kiểu miếng cười, nhịp gài, nghỉ, chốt, phản ứng, tiếng, lỗi mất cười |
| 10 | `10-goc-may-theo-y.md` | Đọc câu kịch bản ra cỡ cảnh, góc, chuyển động, thời gian giữ |
| 11 | `11-recap.md` | Recap công ty, nhóm bạn: khung truyện, nhịp, chia chỗ cho kỷ niệm, đồ họa, chữ, nhạc, tiếng |

**File 11 chỉ dùng khi phim là recap, tổng kết, nhìn lại:** đọc ở G2 và G3, ghi vào bảng như file khác.

**File 9 chỉ dùng khi người dùng chọn Hài** trong dòng Thể loại của `brief.md` (ví dụ "Vlog + Hài"): đọc thêm ở G2 và G3, ghi vào bảng như file khác. Người dùng không chọn thì không đọc, không tự thêm miếng hài. Thấy phim hợp thì hỏi ở cổng kế tiếp.

`kho-tang/nguon-da-xem.md` là danh sách video gốc và mức đã xem; mở khi cần dẫn nguồn. Việc nhỏ lẻ (chỉ xuất lại, chỉ sửa một lỗi) thì đọc file của đúng giai đoạn đó.

### Khi các nguồn khác nhau

Thứ tự: lời người dùng trong dự án này, rồi Nguyên tắc bên dưới, rồi file quy trình, rồi kho tàng. Các thầy nói khác nhau thì theo cách chọn đã ghi ngay tại chỗ đó; chưa ghi thì nêu hai cách và hỏi. Số trong kho tàng là điểm thử. Không đủ footage để làm đúng một phương pháp thì nói rõ, đừng làm nửa vời rồi báo là đã áp dụng.

## Nguyên tắc

- **Không sửa, đổi tên hay xóa nội dung file gốc.** Di chuyển source chỉ bằng `tao_du_an.py nhap`, đúng một lần khi nhập, sau khi người dùng duyệt bảng phân loại. Mọi thứ tạo ra nằm trong folder dự án. Mất source là lỗi không cứu được.
- **Dừng và hỏi ở mỗi cổng (G0 đến G5).** Mỗi lần hỏi: cho xem thứ cần duyệt, nêu phương án bạn đề xuất và lý do, gom mọi câu hỏi vào một lượt. Trong lúc chờ, làm tiếp phần không phụ thuộc câu trả lời.
- **Nói đúng điều đã kiểm tra.** Script không nghe được nhạc hay và không thấy được cảm xúc. Bạn xem ảnh tĩnh, không xem chuyển động. Phần nào cần mắt và tai người thì nói rõ.
- **Giữ nguyên tên file máy quay** (ví dụ `C005C033_241230TN.MP4`). Tag ghi trong `inventory.csv`, vì đổi tên sẽ làm timeline mất liên kết.

### Gặp các trường hợp này thì hỏi ngay, đừng tự quyết

Thiếu cảnh quan trọng của kịch bản; hai take đều tốt nhưng khác cảm xúc; bỏ một cảnh có trong kịch bản; source HDR/log mà không rõ máy quay; nhạc không rõ bản quyền trong dự án có thu tiền hoặc quảng cáo; có người lạ, trẻ em, giấy tờ tùy thân, tiền mặt, biển số, màn hình rạp phim hoặc thông tin riêng tư trong khung hình; ổ đĩa không đủ chỗ; cần cài phần mềm hoặc mua gì đó.

### Chưa kiểm chứng, luôn nói với người dùng

- File `.otio` (Resolve) và `.xml` (Premiere) mới mở đúng với clip giả ngắn, 3 clip hình và 1 mic; chưa thử với source thật, dissolve hay nhiều track hình (Giai đoạn 4).
- Các mức lọc ồn `clean` (`giong`, `giong-manh`, `nhe`, `san`, `xa`) mới chỉ được đo, chưa ai nghe xác nhận (Giai đoạn 3).
- `vedit.py export` mới thử trên clip mẫu tạo ra để kiểm tra.

## Công cụ

Mỗi dự án, chép hai script vào `Project/Docs/` rồi chạy từ folder gốc của dự án:

```
cp "${CLAUDE_SKILL_DIR}/scripts/vedit.py" "${CLAUDE_SKILL_DIR}/scripts/kiem_kho_tang.py" Project/Docs/
```

(PowerShell: `Copy-Item "${CLAUDE_SKILL_DIR}/scripts/*.py" Project/Docs/`.) `vedit.py` có 15 lệnh: `scan`, `soi`, `prep`, `convert`, `card`, `beat`, `lut`, `build`, `preview`, `match`, `export`, `pace`, `qc`, `layers`, và `xong` gộp `build`, `preview`, `match`, `qc`. `tao_du_an.py` (`tao`, `nhap`) chạy thẳng từ folder skill. Đừng viết lại script; thiếu tính năng thì báo trước khi sửa.

**Bắt đầu:** đọc `ho-so-nguoi-dung.md`, `quy-trinh/0-chuan-bi-va-brief.md`, kho tàng 1 và 5, rồi hỏi các câu của G0. Nếu dự án đã có `brief.md`, đọc nó cùng `kho-tang-ap-dung.md` để biết đang ở giai đoạn nào rồi làm tiếp.
