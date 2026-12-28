<h1><picture><source media="(prefers-color-scheme: dark)" srcset="ui/logo-toi.png"><img src="ui/logo-sang.png" alt="Mebo" height="72"></picture></h1>

App Windows nhẹ để dựng video cùng AI. Bạn viết hoặc thả kịch bản và source, AI đọc nhanh, báo cảnh nào còn thiếu, rồi phân loại cảnh, dựng, chỉnh màu và xuất theo một quy trình có sẵn. Mebo dừng ở từng bước để bạn xem, ghi chú theo mốc giây và duyệt. Kết quả là timeline mở được trong Premiere hoặc DaVinci Resolve, kèm bản xem thử.

*Mebo is a light Windows app that edits video with an AI agent. You fill in a brief, the agent follows a built-in editing workflow, and you approve each stage. The interface is in Vietnamese.*

## Cần gì

- Windows 11 (64-bit)
- [FFmpeg](https://ffmpeg.org/download.html). Máy chưa có thì bộ cài hỏi để tải giúp
- Một AI trong bảng dưới

| Bạn có | Cài gì | Tình trạng |
|---|---|---|
| Tài khoản Google (miễn phí, AI Pro hoặc Ultra) | [Antigravity CLI](https://antigravity.google/docs/install/), mở một lần và đăng nhập | **Thử nghiệm.** Đã chạy thật bước đọc brief và phân loại với 3 clip giả ngắn (Antigravity CLI 1.6.4). Bước dựng, màu và xuất chưa thử |
| Gemini API key | Antigravity CLI, làm theo mục [Using a Gemini API key](https://antigravity.google/docs/install/) | Thử nghiệm, chưa chạy thật |
| Claude API key | [Claude Code](https://code.claude.com/docs) và biến môi trường `ANTHROPIC_API_KEY` | Đang dùng thật |

Gói tháng không kèm API key; API tính tiền riêng theo lượng dùng. Google Flow không dựng phim: tạo clip ở đó, tải về rồi thêm vào source.

## Phần bổ sung, không bắt buộc

Mebo hỏi trước khi tải, và gỡ được trong **Cài đặt**. Cả hai miễn phí và chạy ngay trên máy bạn.

| Tên | Dùng để | Dung lượng tải |
|---|---|---|
| [Auto Editor](https://github.com/WyattBlue/auto-editor) | Tìm khoảng lặng để cắt. Thiếu thì Mebo dùng FFmpeg | 44 MB |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Nghe lời nói, chép thành phụ đề để bạn soát | khoảng 3,1 GB (card NVIDIA), 1,7 GB (không card) hoặc 0,6 GB (bản nhẹ) |

## Cài

1. Tải **[Mebo-Cai-Dat.exe](https://github.com/Sabole023/Mebo/releases/latest/download/Mebo-Cai-Dat.exe)** và mở lên. Không cần cài Python, không cần quyền quản trị.
2. Bộ cài chưa ký số nên Windows có thể hiện cảnh báo SmartScreen. Kiểm tra bạn tải đúng từ trang GitHub này; tin thì chọn **More info > Run anyway**.
3. Mở **Mebo** trên màn hình, vào **Cài đặt**, chọn AI và folder dự án, bấm **Lưu**. Thiếu gì thì trang này liệt kê; đủ rồi thì hiện *Máy đã sẵn sàng*.

<details><summary>Cài từ mã nguồn</summary>

Cần [Python](https://www.python.org/downloads/) 3.11 trở lên (tích "Add python.exe to PATH") và FFmpeg gọi được bằng lệnh `ffmpeg`. Tải ZIP, giải nén vào một folder cố định, mở PowerShell trong đó và chạy `python cai_dat.py`.

</details>

**Dùng Antigravity:** mở `%USERPROFILE%\.gemini\antigravity-cli\settings.json` và cho phép ba lệnh mà quy trình cần:

```json
{
  "permissions": {
    "allow": [
      "command(regex:python( ([^;|&$`\"'<>\\r\\n]|\"[^\"`$\\r\\n]*\"|'[^'\\r\\n]*')*)?)",
      "command(regex:ffmpeg( ([^;|&$`\"'<>\\r\\n]|\"[^\"`$\\r\\n]*\"|'[^'\\r\\n]*')*)?)",
      "command(regex:ffprobe( ([^;|&$`\"'<>\\r\\n]|\"[^\"`$\\r\\n]*\"|'[^'\\r\\n]*')*)?)"
    ]
  }
}
```

Mẫu này chặn việc nối thêm lệnh khác sau ba lệnh trên. Dù vậy, cho chạy `python` vẫn là quyền rộng: AI có thể chạy mọi đoạn mã Python, kể cả đọc và sửa file ngoài dự án. Chỉ thêm khi bạn chấp nhận điều đó.

## Cập nhật

Khi mở và mỗi 3 giờ, Mebo hỏi GitHub xem có bản phát hành mới không. Có thì tự tải về rồi mời bạn mở lại; lần mở sau hiện bảng ghi số phiên bản và những gì đã đổi. Mebo không cập nhật khi AI đang làm việc. Cài đặt, hồ sơ và dự án của bạn được giữ nguyên.

## An toàn và riêng tư

- **Mỗi máy là riêng.** Dự án, source, cài đặt và hồ sơ nằm trên máy bạn. Mebo không có máy chủ, không tài khoản, không đồng bộ giữa các máy. Bản thân app chỉ ra mạng để hỏi số phiên bản, tải mã mới từ GitHub, tải phần bổ sung khi bạn đồng ý (GitHub, PyPI, Hugging Face), và thử xem link nghe nhạc được gợi ý còn mở được không; không gửi kèm gì về bạn. Đặt folder dự án trong OneDrive hay Google Drive thì chính dịch vụ đó sẽ đồng bộ.
- **Sao lưu source trước.** Mebo di chuyển source vào dự án sau khi bạn duyệt bảng phân loại, và so dấu vân tay của source trước và sau mỗi lượt AI chạy.
- Ảnh trích từ video, kịch bản, lời chép từ clip và nội dung brief được gửi tới hãng AI bạn chọn.
- Gemini API key loại miễn phí: Google có thể dùng và cho người đọc dữ liệu bạn gửi. Đừng dùng với hình người thật.
- Mebo không nhận, không đọc, không lưu mật khẩu hay API key. Bạn đăng nhập trong CLI của hãng.

## Tốn bao nhiêu

Đo với Claude trên một dự án thật (29 video dài 32 phút và 56 ảnh), từ đọc brief tới phân loại xong, quy ra giá API:

| Chế độ | Chi phí | Thời gian |
|---|---|---|
| **Tiết kiệm token** (mặc định) | khoảng 1,2 USD | 4 phút |
| Chất lượng cao nhất | khoảng 2,4 USD | 5 phút |

Mỗi chế độ mới đo một, hai lượt nên con số chỉ để ước lượng. Bước dựng và màu tốn hơn và chưa đo; ở đó hai chế độ dùng cùng một model mạnh. Antigravity tính theo hạn mức tuần, không theo USD; Google không công bố con số. Xem phần còn lại bằng lệnh `agy usage --json`. Trong buổi thử của chúng tôi, khoảng 30 lượt hỏi ngắn cùng hai lượt chạy 3 clip giả đã dùng gần nửa hạn mức tuần, nên một dự án thật có thể không vừa.

Rê chuột vào dấu **?** ở góc trên bên phải để xem dự án đã dùng bao nhiêu token.

## Giới hạn đã biết

- AI xem ảnh tĩnh, không nghe được tiếng và không thấy chuyển động. Bạn cần xem và nghe bản xem thử.
- Mới chạy thật với một dự án, tới bản dựng thử đầu tiên. Các bước màu và xuất mới thử với clip giả ngắn.

## Cho người sửa mã

```powershell
python -X utf8 tests/chay_het.py
```

Mỗi AI là một module, xem `mebo/bo_may.py`. Logo xuất từ `cong_cu/ve_logo.py`. Đẩy nhãn `v` kèm số trong `PHIEN-BAN` thì GitHub tự đóng bộ cài, cài thử rồi mới đăng. Giấy phép MIT. Font Be Vietnam Pro đi kèm theo giấy phép SIL OFL 1.1 (`ui/font/OFL.txt`).
