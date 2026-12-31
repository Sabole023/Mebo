> **Trước khi làm:** đọc trọn `kho-tang/3-dung-va-tieng-mean-tinh.md`, `kho-tang/4-cac-thay-khac.md`. Trước cổng G5: ghi `kho-tang-ap-dung.md` và chạy `kiem_kho_tang.py G5` (cách làm ở SKILL.md).

# Giai đoạn 6: Xuất và QC (cổng G5)

Bitrate đề xuất (YouTube theo khuyến nghị của Google cho SDR, 24 đến 30 fps | 48 đến 60 fps; phần còn lại là lựa chọn của skill):

| Loại | Khung | H.264 |
|---|---|---|
| YouTube 1080p | 1920x1080 | tối thiểu 8 \| 12 Mbps, đề xuất 16 \| 24 |
| YouTube 4K | 3840x2160 | 35 đến 45 \| 53 đến 68 Mbps |
| TikTok, Reels, Shorts | 1080x1920 | 15 đến 20 Mbps |
| Bản lưu cá nhân | theo timeline | H.265 CRF 18, hoặc DNxHR HQ |

Âm thanh AAC 48 kHz 384 kbps. Độ lớn mặc định -14 LUFS, true peak không quá -1 dBTP. YouTube nhận H.265. Resolve Free giới hạn ở UHD 3840x2160.

`export` nén hình một lần, tự đưa tiếng về đúng độ lớn và chặn đỉnh:

```
python Project/Docs/vedit.py export Project/Docs/plan.csv Export/Final/TenDuAn_1080p_v01.mp4 --fps 30 --size 1920x1080 --mbps 16 --lufs -14
python Project/Docs/vedit.py export master.mov Export/Final/TenDuAn_1080p_v01.mp4 --mbps 16
```

- Dòng đầu xuất thẳng từ plan, khi người dùng không chỉnh gì thêm trong Resolve. Dòng sau dùng master DNxHR HQ `.mov` xuất từ trang Deliver, nên giữ mọi chỉnh sửa của người dùng.
- Máy có card NVIDIA thì `export` tự nén bằng card, không có hoặc lỗi thì tự về CPU. `--card khong` để luôn dùng CPU. Trong app Mebo, người dùng chọn điều này ở Cài đặt, đừng tự thêm `--card`.
- Thêm `--h265` cho bản chất lượng cao (CRF 18, bỏ qua `--mbps`).
- Báo limiter phải ép nhiều nghĩa là có một tiếng quá to: hạ nó trong plan, đừng để limiter làm bẹp cả bài.

Giữ `yuv420p`: H.264 10-bit là nguyên nhân hay gặp của lỗi chỉ có tiếng mà không có hình.

```
python Project/Docs/vedit.py qc final.mp4 --fps 30 --size 1920x1080 --lufs -14 --plan Project/Docs/plan.csv
```

`qc` bắt: thiếu hình hoặc tiếng, pixel format khó phát, lỗi giải mã, sai fps/khung, hình và tiếng lệch độ dài, frame lặp (giật), shot dưới 7 frame, hình đổi đột ngột không có trong plan, khung đen, đứng hình, im lặng, độ lớn âm thanh. Luôn thêm `--plan`: nhờ đó script biết điểm cắt thật và tách frame lặp do source quay fps thấp khỏi lỗi giật khi xuất.

Mỗi dòng `FAIL` phải sửa và xuất lại. Mỗi dòng `XEM LAI` phải trích 8 khung liên tiếp quanh mốc đó ra xem. Title tĩnh và placeholder báo "đứng hình" là bình thường; `FAIL` frame lặp mà mọi mốc đều nằm trong thẻ tĩnh cũng vậy, nhưng phải đối chiếu từng mốc với plan. "Đổi đột ngột" hay gặp ở clip time-lapse hoặc clip bị tay che ống kính: nếu là một frame lạc, dời điểm vào/ra để tránh nó.

Sau đó tự xem:
- Các trang `.board01.jpg`...: khung đầu, giữa, cuối của từng shot, hai shot một hàng (phim dọc có thể ba shot một hàng). Tìm frame thừa của shot khác, jump cut, nhảy màu, mặt bị cắt.
- Mỗi dissolve: trích khung đầu, giữa, cuối. Script không nhận ra dissolve là điểm cắt.
- Mọi text: chính tả, dấu tiếng Việt, tên riêng, vùng an toàn.
- **Có nhạc thì xuất thêm bản không nhạc** để người dùng gắn nhạc trong app đăng video: `python Project/Docs/nhac.py tach Project/Docs/plan.csv Project/Docs/plan_khong-nhac.csv`, rồi `export` plan đó thành `TenDuAn_1080p_v01_khong-nhac.mp4`. Chạy `python Project/Docs/nhac.py moc Project/Docs/plan.csv Export/Final/gan-nhac.txt`. Nhạc có bản quyền thì nhắc người dùng: đăng bản có nhạc có thể bị tắt tiếng hoặc gỡ.
- Không còn chữ `MISSING`, không còn clip "Media Offline", nhạc nào cũng có dòng trong `licenses.csv`, tên file đúng `TenDuAn_1080p_v01.mp4`.

**G5:** gửi bản cuối, bảng QC (Đạt / Đã sửa / Cần người xem) và nhắc người dùng xem trọn một lần trên điện thoại có đeo tai nghe, vì độ mượt và đồng bộ môi cần người kiểm. Sau khi chốt, hỏi có gì muốn nhớ cho lần sau, rồi đề xuất câu chữ cần sửa trong `ho-so-nguoi-dung.md`, quy trình hoặc kho tàng. Chỉ sửa sau khi người dùng đồng ý.
