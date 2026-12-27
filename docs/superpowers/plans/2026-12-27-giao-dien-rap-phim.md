# Giao diện Rạp phim - Kế hoạch thực hiện

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mebo 0.7.0: phim lớn ở giữa, nút lớn, câu hỏi kiểu trò chơi, màn chỉ có layer, và chọn bố cục Rạp phim hoặc Bàn dựng trong Cài đặt.

**Architecture:** Phần Python chỉ thêm dữ liệu (thẻ câu hỏi, thông tin đoạn, hình sóng, cài đặt `bo_cuc`), không đổi luồng duyệt. Phần giao diện tách khỏi `app.js` thành các file theo màn. Quy tắc "nút nào là nút chính" và "còn câu nào chưa trả lời" nằm trong `logic.js`, không đụng tới trang nên kiểm được bằng node.

**Tech Stack:** Python 3.13, unittest, FFmpeg, HTML/CSS/JS thuần, pywebview.

**Spec:** `docs/superpowers/specs/2026-12-27-giao-dien-rap-phim-design.md`

## Global Constraints

- Không thêm thư viện. CSP chặn thuộc tính `style` trong HTML: đặt qua `e.style`. Chữ của AI chỉ vào trang bằng `textContent`.
- Mỗi màn đúng một nút đỏ (`button.chinh`). Nút hành động cao ít nhất 44px, chữ nhỏ nhất 14px.
- Câu hỏi: `hoi` tối đa 8 chữ, `lua_chon` tối đa 4 mục và 4 chữ mỗi mục, `phu` tối đa 7 chữ, `tom_tat` tối đa 3 câu. Quá giới hạn vẫn hiện đủ.
- `bo_cuc`: `rap_phim` (mặc định) hoặc `ban_dung`.
- Kiểm ở 2000x1050, 1240x780, 820x560; phim dọc và ngang; cả hai bố cục.
- Dự án cũ mở được ngay. Không đụng dự án thật của người dùng. Nhánh `giao-dien-rap-phim`, không làm trên `main`.
- Phát hành (đẩy `main`, tag `v0.7.0`) chỉ khi người dùng đã đồng ý.

## Review Focus

1. AI viết câu hỏi kiểu cũ, dài hoặc 6 lựa chọn: vẫn đọc và chọn được hết (Việc 1, 4).
2. Có lượt AI mới trong lúc đang mở câu hỏi: đóng màn câu hỏi, không gửi câu trả lời cũ cho câu hỏi mới (Việc 4).
3. Vào rồi ra màn layer khi phim đang chạy: phim không về giây 0, không có hai tiếng chồng nhau (Việc 5).
4. File nhạc trong plan đã bị xóa hoặc nằm ngoài dự án và thư viện: không đọc, hàng đó là thanh trơn (Việc 2).
5. Đổi bố cục khi đang gõ ghi chú hoặc AI đang chạy: chữ đang gõ và lượt chạy không mất (Việc 6).

## Các file

| File | Việc |
|---|---|
| `mebo/trangthai.py` | Kiểm và dọn `phu`, `hinh`, `link`, `them` của câu hỏi |
| `mebo/song.py` (mới) | Đọc hình sóng từng đoạn, có lưu lại |
| `mebo/canh.py` | Mỗi đoạn có thêm `file`, `vao`, `gain`, `muc` |
| `mebo/caidat.py`, `mebo/api.py` | `bo_cuc`, `dat_bo_cuc`, `song` |
| `ui/logic.js` (mới) | Quy tắc thuần, không đụng trang |
| `ui/cauhoi.js` (mới) | Màn câu hỏi |
| `ui/layer.js` (mới) | Vẽ các layer, màn chỉ có layer |
| `ui/dung.js` (mới) | Màn phim: trình phát, nút trái, nút phải, hai bố cục |
| `ui/app.js`, `ui/app.css`, `ui/index.html`, `ui/nhac.js` | Bỏ phần đã tách, đổi kiểu |
| `quy-uoc-app.md` | Luật viết câu hỏi ngắn |

---

### Việc 1: Câu hỏi ngắn và có hình (dữ liệu)

**Files:** Modify `mebo/trangthai.py`, `quy-uoc-app.md`; Test `tests/test_trangthai.py`

**Interfaces:** Produces: mỗi câu hỏi trong `ket_qua.cau_hoi` luôn có `phu: list[str]`, `hinh: list[None | {"anh": str} | {"giay": float}]`, `link: list[str | None]`, cùng độ dài với `lua_chon`; `them: str` (lấy `ly_do` nếu AI không ghi `them`).

- [ ] Viết test `test_the_cau_hoi`: `lua_chon` 2 mục, `phu: ["Yên"]`, `hinh: ["Project/Docs/a.jpg", 12.5]`, `link: ["https://a.vn/x", "javascript:1"]` cho ra `phu == ["Yên", ""]`, `hinh == [{"anh": "Project/Docs/a.jpg"}, {"giay": 12.5}]`, `link == ["https://a.vn/x", None]`.
- [ ] Viết test `test_the_cau_hoi_hong`: `hinh` là `"../../mat.jpg"`, file không tồn tại, file `.exe`, `True`, `-1`, `NaN` đều thành `None`; `phu`, `link` không phải danh sách thì thành rỗng đúng độ dài; câu hỏi kiểu 0.6.0 vẫn đọc được và giữ nguyên `hoi`, `lua_chon`, `de_xuat`.
- [ ] Chạy `python -X utf8 -m unittest tests.test_trangthai`. Expected: FAIL, thiếu khóa `phu`.
- [ ] Viết `_the(du_an: Path, h: dict) -> dict` trong `trangthai.py`, gọi trong `doc_cho_duyet`. Ảnh chỉ nhận `.jpg .jpeg .png` nằm trong dự án; link chỉ nhận `http`, `https`.
- [ ] Chạy lại. Expected: OK.
- [ ] Sửa `quy-uoc-app.md`: ví dụ JSON có đủ trường mới, bảng giới hạn chữ trong Global Constraints, và câu "Mỗi câu hỏi một việc. Giải thích dài để trong `them`". Thêm vào `tests/test_repo.py` kiểm ví dụ JSON trong file này đọc được bằng `doc_cho_duyet`.
- [ ] Chạy `python -X utf8 tests\chay_het.py`. Expected: mọi nhóm đạt. Commit.

### Việc 2: Dữ liệu layer và hình sóng

**Files:** Create `mebo/song.py`, `tests/test_song.py`; Modify `mebo/canh.py`, `mebo/api.py`; Test `tests/test_canh.py`, `tests/test_api.py`

**Interfaces:** Produces: mỗi đoạn trong `dai.lop[...]` có thêm `file` (tên file), `vao: float`, `gain: float`, `muc: [[giay, dB], ...]`. API `song(ten) -> {track: [None | list[int 0..100], ...]}` cùng thứ tự với `dai.lop`, chỉ các track A.

- [ ] Viết test trong `test_canh.py`: dòng nhạc có `gain="-18"`, `muc="2:0 2.5:-12"` cho ra `gain == -18.0`, `muc == [[2.0, 0.0], [2.5, -12.0]]`; `muc="hỏng"` cho ra `[]`; `gain="=-20"` cho ra `0.0`; không có trường nào chứa đường dẫn đầy đủ.
- [ ] Viết `test_song.py` với WAV tạo bằng `wave`: 1 giây im rồi 1 giây to cho nửa đầu dưới 5 và nửa sau trên 90; gọi lần hai không chạy FFmpeg; đổi file thì đọc lại; file thiếu, file hỏng, file ngoài dự án và thư viện cho `None`.
- [ ] Chạy hai file test. Expected: FAIL.
- [ ] Viết `song.doc(du_an: Path, thu_vien: Path) -> dict`: FFmpeg `-ss vao -t dai`, một kênh, 8000 Hz; lấy đỉnh mỗi 0,05 giây; lưu `Project/Docs/app/song.json` theo khóa file, cỡ, giờ sửa, vào, dài; tối đa 4 file cùng lúc, mỗi file chờ tối đa 60 giây. Thêm `song` vào danh sách hàm được gọi của `api.py`.
- [ ] Chạy lại cả bộ. Expected: đạt. Commit.

### Việc 3: Quy tắc nút chính, và bố cục trong cài đặt

**Files:** Create `ui/logic.js`, `tests/test_logic.py`; Modify `mebo/caidat.py`, `mebo/api.py`; Test `tests/test_api.py`, `tests/test_brief_caidat.py`

**Interfaces:**
- Produces (JS, hàm toàn cục, cuối file có `if (typeof module !== "undefined") module.exports = {...}`):
  - `conHoi(cauHoi, chon) -> string[]`: id các câu chưa trả lời.
  - `chonHet(cauHoi, chon) -> chon`: điền đề xuất cho câu chưa trả lời; câu không có đề xuất để nguyên.
  - `nutChinh({trang_thai, giai_doan, soHoi, soGhi, dangSua}) -> {do: string, xam: string | null}`, giá trị thuộc `"hoi" | "duyet" | "gui_ghi" | "gui_sua" | "duyet_khong_sua" | "can_sua" | "mo_ban_cuoi"`.
  - `tenTrack(lop) -> [{ma, ten}]`: V1 "Hình"; V khác "Chữ" nếu mọi đoạn là T.., nếu không "Hình chồng"; A1 "Tiếng thật"; track A có đoạn dài nhất "Nhạc"; A còn lại "Hiệu ứng".
- API `dat_bo_cuc(v: str)`; `cau_hinh().cd.bo_cuc`.

- [ ] Viết `test_logic.py` chạy node với bảng ca: có 2 câu chưa trả lời thì `do == "hoi"`, `xam == "can_sua"`; hết câu, 0 ghi chú thì `"duyet"`; hết câu, 2 ghi chú thì `"gui_ghi"` và `"duyet_khong_sua"`; `xong` thì `"mo_ban_cuoi"`; `chonHet` với câu không đề xuất vẫn còn trong `conHoi`; `tenTrack` với plan chỉ có V1, A1 không gọi A1 là Nhạc.
- [ ] Viết test Python: `dat_bo_cuc("ban_dung")` lưu được cả khi AI đang chạy và giữ nguyên các cài đặt khác; giá trị lạ báo lỗi; `caidat.json` ghi giá trị lạ thì đọc ra `rap_phim`; `luu_cai_dat` không làm mất `bo_cuc`.
- [ ] Chạy. Expected: FAIL. Viết code. Chạy lại cả bộ. Expected: đạt. Commit.

### Việc 4: Màn câu hỏi

**Files:** Create `ui/cauhoi.js`; Modify `ui/index.html`, `ui/app.js` (`go.chon` bắt đầu rỗng, không chọn sẵn đề xuất), `ui/app.css`

**Interfaces:** Consumes Việc 1, 3. Produces `moCauHoi()`, `dongCauHoi()`; đọc và ghi `go.chon`, `go.khac`.

- [ ] Tách phần kiểm ra `cong_cu/thu_ui.py` từ script thử hiện có: máy chủ với dự án giả, có đủ ca trong Review Focus 1.
- [ ] Viết màn: một câu mỗi lần, thẻ hình, nhãn "Claude chọn", phím số, Ý khác, quay lại câu trước, Để Claude chọn hết, ô gõ và Bỏ qua cho câu không có lựa chọn. Hình `giay` lấy từ bản dựng đang xem như `layHinh`. Lượt AI đổi thì gọi `dongCauHoi()`.
- [ ] Kiểm trong trình duyệt ở ba cỡ: chọn bằng chuột và phím; dữ liệu dài không tràn; không nút Duyệt nào bấm được khi `conHoi` còn câu; dữ liệu gửi đi đúng câu đã chọn. Expected: không lỗi trong console. Commit.

### Việc 5: Layer

**Files:** Create `ui/layer.js`; Modify `ui/index.html`, `ui/app.css`

**Interfaces:** Consumes Việc 2, 3. Produces `veLayer(noi: Element, video: HTMLVideoElement)` dùng cho cả Bàn dựng và màn trọn cửa sổ; `moLayer()`, `dongLayer()`.

- [ ] Viết: hàng theo `tenTrack`, ảnh cảnh, hình sóng, đường `muc`, kim chạy, tua, phóng 1 đến 8 lần, bấm đoạn hiện tên file, độ dài, chỗ bắt đầu. Dùng chung đúng một thẻ `video` với màn phim, không tạo thẻ thứ hai có tiếng.
- [ ] Kiểm với plan 3 và 20 track, thiếu file, không `muc`; vào ra khi đang chạy ở giây 12: lệch dưới 0,2 giây, vẫn đang chạy; phím V và Esc. Commit.

### Việc 6: Màn phim và hai bố cục

**Files:** Create `ui/dung.js`; Modify `ui/app.js` (bỏ `veVideo` đến `veMoc`, phần video của `veViec`), `ui/app.css`, `ui/nhac.js` (`nutLamLai`)

**Interfaces:** Consumes Việc 3, 4, 5. Produces `veDung()`; lớp CSS `rap-phim`, `ban-dung` trên khung ngoài.

- [ ] Viết theo spec: nút trái, hai nút phải từ `nutChinh`, tấm Cần sửa, cửa sổ Claude gồm báo cáo và hỏi đáp với chấm chưa đọc, đổi bản, dải cảnh có số ghi chú. Đổi bố cục chỉ đổi lớp CSS và vẽ hoặc gỡ `veLayer`, không dựng lại `video`.
- [ ] Cài đặt có mục Bố cục với hai thẻ có hình, bấm là gọi `dat_bo_cuc`.
- [ ] Kiểm mọi tổ hợp cỡ, chiều phim, bố cục bằng đoạn mã đo: không nút nào chồng nhau hay ra ngoài cửa sổ, đúng một nút đỏ thấy được, phim không thấp hơn 160px. Kiểm Review Focus 3 và 5. Commit.

### Việc 7: Các màn còn lại

**Files:** Modify `ui/app.js`, `ui/app.css`, `ui/index.html`, `ui/nhac.js`

- [ ] Thanh trên: một nút Lưu mở ba lựa chọn, nút Mở folder. Ctrl+S vẫn mở Lưu mốc.
- [ ] Dự án thành tấm bìa, phim cần làm đứng trước. Dự án mới, Phân loại, Phân tích, đang chạy, lỗi, chọn nhạc, nghe 3 phương án, hộp thoại, cài đặt theo luật chung. Hỏi sao lưu nằm trong hộp di chuyển source, vẫn gửi `xac_nhan` như cũ.
- [ ] Ô sáng: chỉ trượt khi bấm; đo vị trí ngay khung hình đầu sau khi đổi dự án và đổi cỡ cửa sổ, lệch 0px.
- [ ] Chạy lại phép đo của Việc 6 cho mọi màn. Đi trọn một dự án giả từ brief đến bản cuối chỉ bằng bàn phím. Commit.

### Việc 8: AI thật, soát và phát hành

- [ ] Chạy AI thật một lượt trên phim giả: đếm chữ câu hỏi theo giới hạn, xem thẻ có hình. Ghi lại số token và tiền.
- [ ] Mở cửa sổ Mebo thật từ nhánh này với dự án giả, xem cả hai bố cục.
- [ ] Soát toàn bộ thay đổi một lần, sửa lỗi bằng test trước.
- [ ] Nâng `PHIEN-BAN` lên 0.7.0, viết `## 0.7.0` trong `CO-GI-MOI.md`. Chạy `tests\chay_het.py` và `cong_cu\kiem_repo.py`. Expected: đạt và sạch.
- [ ] Khi người dùng đã đồng ý phát hành: bản cài thử, rồi `main` và tag `v0.7.0`; kiểm trang phát hành và tải được file cài.
