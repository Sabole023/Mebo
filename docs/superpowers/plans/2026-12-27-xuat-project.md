# Kế hoạch: Xuất project

**Mục tiêu:** một nút tạo folder gọn để mở tiếp trong Premiere, DaVinci hoặc CapCut.
**Thiết kế:** `docs/superpowers/specs/2026-12-27-xuat-project-design.md`
**Cách làm:** `mebo/xuat.py` gom file và so khớp, rồi gọi `vedit.py` trên một plan mới nằm trong folder đó. Làm trong một phiên, viết bài kiểm trước, soát một lần ở cuối.

## Ràng buộc chung
- Không thêm thư viện. Source chỉ được đọc. Không gọi AI.
- Chép vào folder tạm, xong hết mới đặt tên thật. Chỉ xóa folder tạm do chính lần đó tạo.
- Mọi lời báo bằng tiếng Việt, không lộ mã lỗi thô khi có thể nói rõ hơn.

## Việc 1: `vedit.py build` ghi âm lượng
- `moc_am(c, fps) -> [(frame từ đầu đoạn, dB hoặc -inf)]`: gộp `gain`, `muc`, `fade`; dốc lớn chia nhỏ, mỗi bước tối đa 3 dB.
- `build` có thêm `--size` và `--tieng <folder>`. Đoạn có mốc trên 12 dB được xuất thành WAV đã chỉnh sẵn trong folder đó.
- XML: mỗi đoạn tiếng có bộ lọc `audiolevels`, giá trị `10^(dB/20)`, mốc tính từ đầu file như `in`.
- Kiểm: giá trị từng mốc; `gain` "=-20" dùng số đã đo; trên 12 dB thì trỏ sang WAV; không có `--tieng` thì giữ ở 12 dB và in cảnh báo.

## Việc 2: `vedit.py layers plan folder --fps --size`
- Mỗi track một file, cùng độ dài với V1, bắt đầu ở giây 0: V1 `.mp4`, V2 trở lên ProRes 4444 `.mov` nền trong, tiếng `.wav` 48 kHz.
- Kiểm: độ dài bằng nhau; ngoài đoạn chữ thì trong suốt; tổng các file tiếng lệch bản xem thử dưới 1 dB.

## Việc 3: `mebo/xuat.py`
- `do(du_an, video, dich) -> dict`, `xuat(du_an, video, phan_mem, dich, ten, bao, huy) -> Path`, lỗi là `LoiXuat`.
- Kiểm: đúng folder theo track; trùng tên; file dùng hai lần chép một lần; thiếu file; hủy; xuất lại không ghi đè; bản không rõ kế hoạch; tên có dấu; source không đổi; đường dẫn XML trỏ vào folder thật.

## Việc 4: API và giao diện
- API: `do_xuat`, `xuat`, `mo_xuat`; dùng chung thanh tiến độ và nút Hủy với phần chép dự án.
- Bảng chọn ba phần mềm, số file, dung lượng, nơi lưu. Khóa khi AI đang chạy.

## Việc 5: Soát
- Cả bộ kiểm, `kiem_repo`, ba cỡ cửa sổ, hai bố cục.
- Mở thật bằng Premiere và DaVinci với phim giả, có tiếng trái phải khác nhau và nhạc lên xuống; đo sai số dưới 1 dB. Lệch thì dùng file tiếng đã chỉnh sẵn.

## Dễ sai nhất
1. Đoạn tiếng không bắt đầu từ giây 0 của file: mốc âm lượng phải dời theo.
2. Hai file khác folder trùng tên.
3. Source đã bị dời hoặc xóa sau khi dựng.
4. Bấm Hủy lúc FFmpeg đang chạy: không để lại folder dở hay tiến trình thừa.
5. Tên phim có ký tự Windows cấm.
