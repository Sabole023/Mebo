> **Trước khi làm:** đọc trọn `kho-tang/1-tong-quan.md`, `kho-tang/5-mau-dung-mv-rice.md` và `ho-so-nguoi-dung.md`. Trước cổng G0: ghi `kho-tang-ap-dung.md` và chạy `kiem_kho_tang.py G0` (cách làm ở SKILL.md).

# Chuẩn bị

1. **Source phải nằm trên máy đang chạy lệnh.** Tốt nhất là làm trực tiếp trên folder ở máy người dùng. Nếu source ở Google Drive: kết nối Drive có thể từ chối file trên 10 MB; với folder người dùng đã chia sẻ bằng link, tải từng file bằng `curl -L -o "<tên>" "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"` rồi so dung lượng với Drive. Nếu mạng chặn, nhờ người dùng cho phép host đó hoặc dùng folder trên máy. Khi dựng ở máy khác máy người dùng, xem mục "Dựng ở máy khác" trong Giai đoạn 4.
2. Kiểm tra `ffmpeg -version`, `python --version`. Nếu thiếu, xin phép rồi cài: `winget install Gyan.FFmpeg`, `winget install Python.Python.3.13`, mở terminal mới, rồi `python -m pip install opentimelineio otio-fcp-adapter pillow numpy`.
3. Chép `vedit.py` và `kiem_kho_tang.py` từ folder `scripts` của skill vào `Project/Docs/` của dự án (lệnh `cp` ở SKILL.md). Kiểm tra bằng `python Project/Docs/vedit.py --help`: phải hiện đủ 12 lệnh.
4. Chạy mọi lệnh từ folder gốc của dự án. Riêng đường dẫn bên trong plan.csv thì tính từ folder chứa plan.
5. Tạo dự án bằng script, không tạo tay (bỏ `--so` thì tự lấy số tiếp theo, bỏ `--to-chuc` nếu là dự án cá nhân):

```
python "${CLAUDE_SKILL_DIR}/scripts/tao_du_an.py" tao --ten "Chuyến đi Huế" --to-chuc "RICE" --goc "F:/"
```

```
001_ChuyenDiHue_RICE_271226/     số dự án_tên dự án_tên tổ chức (tùy chọn)_ngàythángnăm
  Video raw/   A roll/ B roll/ C roll/ SoundMic/     source gốc
  Sound/       Soundfx/ Music/
  Graphics/    Fonts/ Images/ Others/                title, LUT nằm trong Others/
  Project/     PR/ DR/ Docs/                         Docs: vedit.py, brief.md, cau-chuyen.md, kho-tang-ap-dung.md, scan/, licenses.csv, các plan*.csv
  Converted/                                         bản chuyển đổi, placeholder
  Export/      Preview/ Final/
```

| Roll | Gồm |
|---|---|
| A roll | Lời thoại, phỏng vấn, hành động chính |
| B roll | Cảnh minh họa, đặc tả, phản ứng, không gian |
| C roll | Mọi thứ còn lại không thuộc A hoặc B: drone, timelapse, hậu trường, stock, quay màn hình... |
| SoundMic | Tiếng thu từ mic hoặc thu riêng |

**Bin và sequence trong Premiere:**

```
RushesRoll/  A roll, B Roll, C Roll
Others/      Soundfx, Music, Ambiences
Sequences/
  0_Prep             toàn bộ source A, B, C, chưa cắt
  1_Assembly Edits   bản sao của Prep; đoạn được chọn thì cắt và nhấc lên 1 layer, phần không chọn để nguyên bên dưới
  2_Offline Edits    chỉ lấy các đoạn đã chọn, ghép thô
  3_Online Edits     màu, nhạc, chữ, hiệu ứng, hoàn thiện
  4_QC               kiểm chất lượng, phụ đề nếu cần, logo, intro
```

Các bin này có sẵn trong `Mau/MAU_Premiere.prproj` của folder thư viện dùng chung (đường dẫn ghi trong lời giao việc), nếu máy có. Chép file đó vào `Project/PR/<Tên dự án>.prproj` rồi mở bản chép, không sửa file mẫu. Tạo sequence sau khi biết fps và khung hình trong brief.

**Bin trong DaVinci:** `A roll`, `B roll`, `C roll`, `SoundMic`, `Music`, `Soundfx`, `Graphics`, `Timeline`. Không có bin Sequences; mọi timeline nằm trong `Timeline`. Mẫu có sẵn: import `Mau/MAU_Resolve.drp` của folder thư viện, nếu máy có, trong Project Manager rồi đổi tên theo dự án. Đặt fps và khung hình theo brief trước khi đưa media vào, vì sau đó Resolve khóa fps.

Tên sequence và timeline: `<Tên dự án>_PREP_A`, `_ASSEMBLY_v001`, `_OFFLINE_v001`, `_ONLINE_v001`, `_QC_v001` (Premiere); `_SELECTS`, `_EDIT_v001`, `_MASTER_v001` (DaVinci). Nếu có nhiều phiên bản nội dung thì thêm `VER_Short`, `VER_Dai`. Mỗi lần gửi duyệt tăng số, không ghi đè bản cũ.

# Giai đoạn 0: Brief (cổng G0)

Mỗi dự án một khác, nên hỏi trước khi mở source. Bỏ qua câu đã có câu trả lời, câu nào người dùng không rõ thì tự đề xuất:

0. Dựng bằng Premiere hay DaVinci Resolve?
1. Thể loại (vlog, recap, animation, social, quảng cáo), mục đích, người xem, cảm xúc cần đọng lại?
2. Đăng ở đâu, tỷ lệ khung (16:9, 9:16, 1:1), thời lượng, hạn?
3. Kịch bản hoặc danh sách cảnh ở đâu? Nếu không có, bạn sẽ xem source rồi viết dàn ý để duyệt.
4. Quay bằng máy gì, profile màu gì (Rec.709, S-Log3, V-Log, HLG...)?
5. Folder source, nhạc, SFX, voice, logo ở đâu? Cảnh hoặc người nào bắt buộc có, hoặc không được xuất hiện?
6. Text trên hình, phụ đề, ngôn ngữ? Video mẫu cho riêng dự án này?

Ghi vào `brief.md`: các câu trả lời, fps, khung hình, danh sách cảnh `SC01, SC02...`. fps lấy theo phần lớn source; quay 50/60 fps mà không cần chuyển động thể thao thì dựng 25/30 để có thể làm slow motion. Clip từ app điện thoại hay ở 15, 20, 24 fps; nếu chúng chiếm đa số thì cân nhắc dựng 24 hoặc 25 để ít lặp frame.

**Không có kịch bản:** xem xong source ở Giai đoạn 1, viết dàn ý 5 đến 8 cảnh từ chính những gì có, hỏi các dữ kiện không nhìn ra được từ hình (địa điểm, năm, tên người, dịp gì), rồi xin duyệt. Dàn ý đã duyệt được dùng làm kịch bản ở Giai đoạn 2. Không tự đặt tên người, trường hay địa điểm lên title.

**Chọn mẫu từ kho tàng:** từ bảng "Chọn cách dựng theo loại video" (file 1) và "Chọn mẫu nào" (file 5), đề xuất 1 mẫu chính và 1 mẫu phụ hợp với footage đang có, nêu lý do, để người dùng chọn cùng lúc với brief.
