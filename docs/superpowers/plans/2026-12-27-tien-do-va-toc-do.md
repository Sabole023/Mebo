# Kế hoạch: Tiến độ và tốc độ (0.8.0)

**Mục tiêu:** nhìn là biết đang làm gì, xong bao nhiêu, còn bao lâu; thấy màu trước và sau; xuất nhanh gấp đôi.
**Thiết kế:** `docs/superpowers/specs/2026-12-27-tien-do-va-toc-do-design.md`
**Cách làm:** `vedit.py` nhanh hơn và tự ghi số việc đã xong; `mebo/tiendo.py` suy ra danh sách việc từ sự kiện AI và file có thật; giao diện chỉ vẽ. Làm trong một phiên, viết bài kiểm trước, soát một lần ở cuối.

## Ràng buộc chung
- Không thêm thư viện. Source chỉ được đọc. Không tốn thêm token để báo tiến độ.
- Phần trăm không bao giờ giảm trong một lượt. Không hiện con số giả là chắc chắn.
- Thời gian đo được nằm trong `caidat` riêng trên máy, không vào repo.
- Không đẩy GitHub, không nâng phiên bản khi người dùng chưa đồng ý phát hành.

## Việc 1: Màu vào DaVinci
- Thử trên project giả: EDL có `ASC_SOP`/`ASC_SAT`, và FCPXML kèm thông tin màu. Đo màu thật, không tin mắt.
- Được: `vedit.py build --cho davinci` ghi thêm file màu, bảng ghi rõ đoạn nào phải áp LUT tay. Không được: giữ cách 0.7.0 và báo.

## Việc 2: Tốc độ (`vedit.py`)
- `co_card() -> bool`: thử nén thật một khung bằng `h264_nvenc`, nhớ kết quả trong lần chạy. `--card auto|khong`.
- `look` thu nhỏ trước khi áp LUT; đọc video bằng card, lỗi thì đọc lại bằng CPU.
- Kho đoạn: `kho_doan(plan)` nằm ở `Project/Docs/app/doan`, khóa gồm file, dung lượng, giờ sửa, điểm vào ra, nội dung LUT, khung, fps, số phiên bản cách dựng. Ghi file tạm rồi đổi tên. Quá 10 GB thì bỏ cái lâu không dùng. Plan nằm ngoài dự án thì không dùng kho.
- `may(viec, xong, tong)` ghi `Project/Docs/app/may.json`, không bao giờ làm hỏng lệnh chính.
- `xong plan out`: build, preview, qc và match trong một lệnh.
- Kiểm: khung hình khớp cách cũ; số khung bằng nhau; đổi LUT cùng tên thì làm lại; card hỏng vẫn ra phim; đổi một đoạn chỉ làm lại đoạn đó và mối nối kề.

## Việc 3: `mebo/tiendo.py`
- `VIEC: dict[str, list[Viec]]`, mỗi việc có `ma`, `ten`, phần thời gian mặc định và cách nhận ra (lệnh, file).
- `class TienDo`: `su_kien(d)`, `anh_chup() -> {"viec": [...], "phan": 0..1, "con": [ít, nhiều] | None, "con_ca_phim": [...] | None, "tre": bool}`.
- `LichSu(f)`: ghi `{khoa, giay, co}` cho mỗi việc xong; `doan(khoa, co) -> (ít, nhiều)`; dưới 3 lần thì khoảng rộng.
- Kiểm: đúng thứ tự và sai thứ tự; lệnh lỗi không được tích; tắt app rồi mở lại; quá giờ; lượt sửa; phần trăm không giảm.

## Việc 4: Giao diện
- Màn đang chạy: vòng lớn, giờ dự kiến, danh sách việc, nhật ký gập lại. Ô nhỏ trên thanh bước khi người dùng xem mục khác.
- Tab Chỉnh màu: ảnh lớn kéo so trước và sau, dải cảnh, ghi chú theo cảnh, nút Xem phim. API `mau_canh(ten, video)` trả danh sách; ảnh lấy qua `media` như ảnh cảnh.
- Cài đặt: Bản cuối "Nhanh" hoặc "Kỹ nhất".
- Máy quét trước: tạo dự án xong thì app chạy `vedit.py scan`; lời giao việc báo đã có bảng.

## Việc 5: Soát
- Cả bộ kiểm, `kiem_repo`, ba cỡ cửa sổ, hai bố cục, bàn phím.
- Chạy AI thật trên phim giả; so thời gian và hình với 0.7.0.

## Dễ sai nhất
1. LUT đổi nội dung nhưng giữ tên: đoạn cũ bị dùng nhầm.
2. Hai lệnh cùng ghi một đoạn trong kho.
3. Có card nhưng trình điều khiển từ chối nén (hết phiên, bản cũ).
4. AI chạy lệnh lỗi rồi chạy lại: việc bị tích sớm.
5. File màu bị thiếu hoặc plan đang ghi dở lúc app đọc.
