# Nhạc và nhịp cảm xúc Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Người dùng chốt nhạc bằng tai trước khi dựng tinh, và bản dựng có nhạc lên xuống theo đúng câu chuyện (Mebo 0.6.0).

**Architecture:** Công cụ `nhac.py` cạnh `vedit.py` lo phần đo, ghép thử và kiểm nhạc. `mebo/nhac.py` đọc và ghi dữ liệu nhạc của dự án; `dieuphoi.py` thêm hai lần dừng nằm trong G3. Giao diện có hai màn hình mới trong mục Dựng phim.

**Tech Stack:** Python 3.13, numpy, FFmpeg, unittest, HTML/CSS/JS thuần. Không thêm thư viện.

**Spec:** `docs/superpowers/specs/2026-12-27-nhac-va-nhip-design.md`

## Global Constraints

- `requirements.txt` không đổi, để bản cập nhật tự động vẫn chạy.
- Mebo không tải nhạc và không chỉ cách lấy nhạc từ YouTube, Spotify hay gỡ khóa file. Nhạc của người dùng không lên GitHub, không gửi đi nơi khác.
- Không ghi đè, không xóa: file gốc của người dùng, bản dựng cũ, file trong `Sound/Music`.
- Không câu chữ nào nói Mebo hay AI đã "nghe" nhạc.
- Chữ trên giao diện tiếng Việt, ít chữ, giải thích nằm trong dấu `?`; đen đỏ, Be Vietnam Pro; không dùng thuộc tính `style` trong HTML (CSP chặn), đặt qua `e.style`.
- Dòng nhạc trong plan là dòng có file nằm trong `Sound/Music`. Dòng nhạc trỏ thẳng vào bài gốc, không trỏ vào file đã cắt hay trộn sẵn.
- Ngưỡng ở mục 6 của thiết kế là hằng số đặt cùng một chỗ đầu `nhac.py`.
- Test: `python -X utf8 tests\chay_het.py`; riêng tư: `python -X utf8 cong_cu\kiem_repo.py`.

## Review Focus

1. Dự án mở từ bản 0.5.0 đang ở G3, G4, G5 hoặc đã xong: vẫn mở và duyệt như cũ, không bị kéo về bước nhạc (Việc 4).
2. App tắt hoặc AI lỗi giữa bước nhạc: Chạy tiếp làm đúng bước đó, file đã đưa vào còn nguyên (Việc 4).
3. Hai file khác nhau trùng tên, hoặc cùng một file thả hai lần: không ghi đè, không nhân đôi (Việc 3).
4. Bài ngắn hơn phim, hoặc chỉ có một bài: vẫn ra ba phương án hợp lệ, không đọc quá cuối file (Việc 2).
5. AI đưa link lạ hoặc link vào mạng nội bộ: app không gọi tới (Việc 3).

## File Structure

| File | Việc |
|---|---|
| `quy-trinh/skills/dung-video/scripts/nhac.py` (mới) | `do`, `duoi`, `ghep`, `soi`, `tach`, `moc` |
| `quy-trinh/skills/dung-video/scripts/vedit.py` | tách `nhip()`, thêm cột `muc` |
| `mebo/nhac.py` (mới) | đọc dữ liệu cho giao diện, chép file vào, kiểm link |
| `mebo/dieuphoi.py`, `mebo/trangthai.py`, `mebo/api.py` | hai lần dừng, làm lại nhạc |
| `ui/nhac.js` (mới), `ui/app.js`, `ui/app.css`, `ui/index.html` | hai màn hình |
| `quy-uoc-app.md`, `quy-trinh/**.md` | luật mới cho AI |

**Dữ liệu trong `Project/Docs/nhac/`** (mọi việc bên dưới dùng đúng dạng này; giây tính trên phim trừ khi ghi khác):

```json
cam-xuc.json   {"dai": 180, "dinh": 125, "chuong": [55, 140],
                "doan": [{"tu": 0, "den": 15, "ten": "Mở", "cam_giac": "tò mò", "muc": 2, "lang": false, "ly_do": ""}]}
goi-y.json     {"bai": [{"ten": "", "nguoi": "", "nhom": "Hoài niệm", "hop": "Hợp đoạn gặp lại", "link": "https://...", "giay_phep": ""}]}
do.json        {"Sound/Music/x.mp3": {"dai": 210.4, "bpm": 92.1, "phach_dau": 0.31, "chac": true, "muc": [[0.0, -31.2]],
                "dang": [[40.0, 58.0]], "dinh": 63.5, "lang": [[120.0, 134.0]], "ket_that": true, "phang": false}}
phuong-an.json {"phuong_an": [{"id": "a", "ten": "Chậm, hoài niệm", "ghi": "", "dat":
                [{"file": "Sound/Music/x.mp3", "vao": 12.0, "ra": 67.0, "luc": 0.0, "gain": -18, "fade": 10, "muc": ""}]}]}
```

`vao`, `ra` là giây trong bài; `muc` trong `do.json` là cặp [giây, dB] mỗi 0,5 giây.

---

### Task 1: `vedit.py` cho nhạc nhường lời

**Files:** Modify `scripts/vedit.py` (`beat`, `load`, `preview`, `build`); Create `scripts/test_vedit_muc.py`

**Interfaces — Produces:**
- `nhip(file) -> tuple[float, float, float]`: BPM, giây của phách đầu, độ rõ; `ValueError` nếu dưới 8 giây. `beat` in y như cũ từ hàm này.
- Cột tùy chọn `muc` trong plan: `"giây:dB giây:dB"`, giây tính từ đầu clip, nối thẳng giữa các mốc, giữ nguyên ngoài hai đầu, cộng thêm vào `gain`.
- `duong_muc(s: str) -> list[tuple[float, float]]`; sai dạng hoặc giây không tăng dần thì `load` báo `LOI PLAN` kèm số dòng.

- [ ] **Step 1: Viết test hỏng trước.** Clip sin 1 kHz dài 6 giây, dòng `A2` có `muc` là `2:0 2.5:-12 4:-12 4.5:0`, chạy `preview`:

```python
self.assertAlmostEqual(self.db(1.5) - self.db(3.2), 12, delta=1)
self.assertAlmostEqual(self.db(1.5), self.db(5.2), delta=1)
self.assertIn("dong 3", self.loi_plan(muc="4:0 2:-3"))
self.assertEqual(self.preview_khong_cot_muc(), 0)   # plan cũ không có cột này
```

- [ ] **Step 2:** `python -X utf8 -m unittest test_vedit_muc` trong folder scripts. Expected: FAIL vì chưa có `muc`.
- [ ] **Step 3: Làm.** Trong `preview`, đổi `muc` thành biểu thức `volume=...:eval=frame` đặt sau `volume` của `gain`. `build` ghi thêm cột `muc` vào `.bang.csv`.
- [ ] **Step 4:** Chạy lại, và chạy `test_vedit_khop`, `test_vedit_xml`, `test_vedit_scan`. Expected: PASS.
- [ ] **Step 5:** Commit `vedit: nhạc hạ và lên trong một clip`.

### Task 2: `nhac.py` đo, ghép và kiểm

**Files:** Create `scripts/nhac.py`, `scripts/test_nhac.py`

**Interfaces:**
- Consumes: `vedit.nhip`, `vedit.load`, `vedit.duong_muc`, `vedit.preview`, `vedit.export`.
- Produces (dòng lệnh, chạy từ gốc dự án):
  - `do <file...> --ra Project/Docs/nhac/do.json`: cập nhật từng bài, giữ kết quả bài cũ chưa đổi.
  - `duoi <file> --tai 58.2 --dai 2.0 --ra Sound/Music/Duoi/x.wav`: chỉ phần đuôi ngân, để đặt sau chỗ nhạc dừng.
  - `ghep <plan-tho.csv> --size 540x960 --fps 30`: đọc `phuong-an.json`, dựng hình **một lần**, ra `Export/Preview/nhac/<id>.mp4`.
  - `soi <plan.csv> --fps 30`: in từng dòng `DAT` hoặc `LOI <mốc giây> <lý do>`; mã thoát 1 nếu có `LOI`.
  - `tach <plan.csv> <ra.csv>`: plan không có dòng nhạc. `moc <plan.csv> <gan-nhac.txt>`.
- Hằng số: `IM = 1.0`, `VUN = 20.0`, `QUANH_DINH = 8.0`, `CHENH = 4.0`, `LECH_DINH = 2.0`, `NGAN = 60.0`.
- `so_bai_toi_da(dai: float) -> int`.

- [ ] **Step 1: Test cho `do`.** Bài giả 100 BPM dài 60 giây: nhỏ tới giây 20, dâng 20 đến 30, to nhất 30 đến 40, lắng dần và tắt hẳn ở 58.

```python
self.assertAlmostEqual(d["bpm"], 100, delta=1)
self.assertTrue(30 <= d["dinh"] <= 40)
self.assertTrue(any(a <= 26 and b >= 24 for a, b in d["dang"]))
self.assertTrue(d["ket_that"] and not d["phang"])
self.assertFalse(self.do(self.cat_ngang)["ket_that"])   # cùng bài, bị cắt ở giây 35
self.assertTrue(self.do(self.deu_deu)["phang"])
```

- [ ] **Step 2: Test cho `soi`.** Một plan đúng phải `DAT` hết. Mỗi plan sai dưới đây ra đúng một loại lỗi, đúng mốc giây:

| Plan sai | Phải báo |
|---|---|
| nhạc hở 3 giây ở giây 20, `cam-xuc` không ghi lặng | nhạc tắt |
| cùng chỗ hở đó nhưng đoạn có `lang: true` | `DAT` |
| một đoạn nhạc 5 giây giữa phim 90 giây | đoạn vụn |
| đổi bài cách đỉnh 4 giây | đổi bài sai chỗ |
| bài đều đều | nhạc phẳng |
| đỉnh nhạc cách đỉnh phim 6 giây | đỉnh lệch |
| bài bị cắt ngang ở cuối phim | kết cụt |
| 4 bài trong phim 3 phút | quá số bài |

```python
self.assertEqual([so_bai_toi_da(x) for x in (60, 89, 90, 150, 151, 240, 241, 331)], [1, 1, 2, 2, 3, 3, 4, 5])
```

- [ ] **Step 3: Test cho `ghep`, `tach`, `moc`.** Ba bản dài bằng nhau, luồng hình giống hệt (so `ffmpeg -c copy -f md5`), luồng tiếng khác nhau. `ra` quá cuối bài thì báo tên bài và độ dài thật, không tạo file. `tach` giữ mọi dòng khác nguyên thứ tự. `moc` của plan hai đoạn có câu `Không gắn lại được bằng một âm thanh trên TikTok`.
- [ ] **Step 4:** `python -X utf8 -m unittest test_nhac`. Expected: FAIL vì chưa có `nhac.py`.
- [ ] **Step 5: Làm.** Đường độ to: RMS mỗi 0,5 giây, làm mượt 4 giây. Đoạn dâng: tăng ít nhất 4 dB trong tối đa 16 giây. Đỉnh: giữa cửa sổ 8 giây to nhất. `phang`: chênh giữa mức 10% và 90% dưới 4 dB. `soi` trộn riêng các dòng nhạc bằng numpy (tính cả `gain`, `muc`, `fade`) rồi mới đo. File trong `Sound/Music/Duoi` không tính là một bài hay một đoạn. Bỏ qua kiểm nhạc phẳng và đỉnh lệch khi đỉnh nằm trong đoạn `lang`.
- [ ] **Step 6:** Chạy lại. Expected: PASS.
- [ ] **Step 7:** Commit `nhac.py: đo, ghép thử và kiểm nhạc`.

### Task 3: `mebo/nhac.py` nhận file và đọc dữ liệu

**Files:** Create `mebo/nhac.py`, `tests/test_nhac.py`

**Interfaces — Produces:**
- `class LoiNhac(Exception)`
- `them(du_an: Path, files: list[str]) -> dict`: `{"xong": [tên], "loi": [[tên, lý do]]}`; chép vào `Sound/Music`.
- `cac_file(du_an) -> list[dict]`: `{"file": "Sound/Music/x.mp3", "ten", "dai"}`, không gồm `Duoi/` và `Cat/`.
- `doc(du_an) -> dict`: `cam_xuc`, `goi_y`, `file`, `phuong_an` (kèm `video` và `duong` là đường độ to ghép theo giây của phim); thiếu hoặc hỏng thì phần đó rỗng.
- `kiem(du_an, buoc: str, thuong_mai: bool) -> None`: ném `LoiNhac` nếu kết quả AI chưa đủ.
- `kiem_link(ds: list[str], mo=...) -> set[str]`: các link **chắc chắn** hỏng.

- [ ] **Step 1: Viết test.**
  - `them`: mp3, wav, m4a, aac, flac, ogg đều vào; file gốc còn nguyên từng byte; cùng file thả hai lần còn một; khác nội dung trùng tên thành `x (2).mp3`; file rác và file giải mã không được nằm trong `loi` mà các file khác vẫn vào; đuôi lạ bị từ chối.
  - `kiem("goi_y")`: 19 bài thì ném lỗi, 20 bài khác nhau có link `https` thì qua; trùng tên và người trình bày chỉ tính một; `thuong_mai=True` mà thiếu `giay_phep` thì ném lỗi.
  - `kiem("nghe")`: phải đúng 3 phương án, `id` khác nhau và chỉ gồm chữ thường, số; đủ 3 file mp4 mới hơn `phuong-an.json`.
  - `doc`: json hỏng không làm app lỗi.
  - `kiem_link`: `http://127.0.0.1`, `http://192.168.1.1`, `https://la.example` **không được gọi** (hàm `mo` giả đếm số lần); YouTube trả 404 thì vào tập hỏng; mất mạng thì tập rỗng.
- [ ] **Step 2:** `python -X utf8 -m unittest tests.test_nhac`. Expected: FAIL.
- [ ] **Step 3: Làm.** Thử file bằng cách cho FFmpeg giải mã 5 giây đầu. Chỉ gọi mạng tới danh sách cố định: `youtube.com`, `youtu.be`, `music.youtube.com` (qua trang oEmbed), `open.spotify.com`, `music.apple.com`, `soundcloud.com`, `mixkit.co`, `pixabay.com`, `incompetech.com`; chờ tối đa 5 giây, 8 link một lúc, không gửi gì ngoài địa chỉ. Link ở trang khác vẫn hiện, chỉ là không kiểm. Sửa câu "chỗ duy nhất ra mạng" ở đầu `capnhat.py` và trong README nếu có.
- [ ] **Step 4:** Chạy lại. Expected: PASS.
- [ ] **Step 5:** Commit `Nhận file nhạc và đọc dữ liệu nhạc của dự án`.

### Task 4: Hai lần dừng trong G3

**Files:** Modify `mebo/trangthai.py`, `mebo/dieuphoi.py`, `mebo/api.py`, `tests/claude_gia.py`, `tests/test_dieuphoi.py`, `tests/test_api.py`

**Interfaces:**
- Consumes: `nhac.kiem`, `nhac.them`, `nhac.doc`, `nhac.cac_file`, `luu.luu`.
- Produces:
  - `trangthai.MOI["nhac"] = None`; giá trị khác: `"goi_y"`, `"nghe"`, `"da_chon"`. `None` nghĩa là chưa tới bước nhạc, hoặc dự án cũ.
  - `DieuPhoi.dung_nhac(du_an, files: list[str])`, `goi_y_lai(du_an, them: str)`, `chon_phuong_an(du_an, id: str)`, `chua_hop(du_an, them: str)`, `khong_nhac(du_an)`, `lam_lai_nhac(du_an)`.
  - API cùng tên nhận `ten` thay cho `du_an`, thêm `them_nhac(ten, files, xac_nhan=False)`. `du_an()` trả thêm `nhac: {"buoc": ..., **nhac.doc()}`.

**Luật chuyển bước**

| Từ | Việc | Sang |
|---|---|---|
| duyệt tới một lượt có G3, `nhac` là `None` | có nhạc trong `Sound/Music` hoặc brief trỏ tới file có thật: chép vào | `nghe` |
| như trên, không có nhạc | | `goi_y` |
| `goi_y`, `goi_y_lai` | làm danh sách khác, giữ file đã có | `goi_y` |
| `goi_y`, `dung_nhac` (ít nhất 1 file) | đo và ghép 3 phương án | `nghe` |
| `nghe`, `chua_hop` | | `goi_y` |
| `nghe`, `chon_phuong_an` | dựng tinh, dừng ở cổng G3 như cũ | `da_chon` |
| `goi_y`, `khong_nhac` | dựng không nhạc | `da_chon` |
| G3 đến G5 đang chờ duyệt hoặc đã xong, `lam_lai_nhac` | lưu mốc, chép lại công cụ, về G3 | `goi_y` |

- [ ] **Step 1: Viết test.** `claude_gia.py` đọc `BƯỚC NHẠC: goi_y|nghe` trong lời giao để tạo dữ liệu giả hợp lệ.
  - Mức 6 chốt và mức 3 chốt đều dừng đủ hai lần trước khi dựng.
  - `tra_loi(duyet=True)` khi đang ở bước nhạc bị từ chối, trạng thái không đổi.
  - Dự án 0.5.0 (không có khóa `nhac`) ở G3, G4, G5 và xong: duyệt đi tiếp như trước.
  - AI báo xong mà chỉ có 5 bài: trạng thái `loi`, Chạy tiếp gửi lại đúng bước `goi_y`.
  - `lam_lai_nhac`: có mốc mới, `vedit.py` và `nhac.py` trong dự án trùng bản mới, bản trong `Export` còn nguyên, `trang_thai` cũ không bị mất nếu lưu mốc lỗi.
  - `tao` chép cả `nhac.py`.
  - Dự án thương mại: `them_nhac` thiếu `xac_nhan` thì bị từ chối.
- [ ] **Step 2:** `python -X utf8 -m unittest tests.test_dieuphoi tests.test_api`. Expected: các test mới FAIL.
- [ ] **Step 3: Làm.** `_giao` thêm dòng `BƯỚC NHẠC: <bước>` và câu "dừng ở cổng G3" khi `nhac` là `goi_y` hoặc `nghe`. `_ket_thuc` gọi `nhac.kiem` ở hai bước này. Lời giao của `chon_phuong_an` nêu id, tên, và yêu cầu chạy `nhac.py soi`.
- [ ] **Step 4:** Chạy `tests\chay_het.py`. Expected: mọi dòng "đạt".
- [ ] **Step 5:** Commit `Dừng để chốt nhạc trước khi dựng`.

### Task 5: Luật mới cho AI

**Files:** Modify `quy-uoc-app.md`; `SKILL.md:81`; `ho-so-mau.md:12`; `quy-trinh/3-dung.md` (Bước 2, 4, bản quyền, nhịp nhạc, plan.csv, tự chấm); `quy-trinh/6-xuat-va-qc.md:41`; `kho-tang/8-moi-noi-va-chon-nhac.md:68`; Create `tests/test_luat_nhac.py`

- [ ] **Step 1: Test.** Trong các file trên không còn "3 đến 5 bài"; `quy-uoc-app.md` có đủ bốn tên file dữ liệu và hai tên bước; mọi lệnh `nhac.py` nhắc tới trong tài liệu đều có trong `nhac.py --help`.
- [ ] **Step 2:** Chạy `python -X utf8 -m unittest tests.test_luat_nhac`. Expected: FAIL.
- [ ] **Step 3: Viết luật**, ngắn và đúng các ý sau:
  - Bước `goi_y`: viết `cam-xuc.json`, rồi `goi-y.json` ít nhất 20 bài khác nhau, đa dạng cảm giác, ưu tiên bài hay và hợp cảnh. Link phải thấy trong kết quả tìm kiếm, không thấy thì bỏ bài đó. Không tải nhạc, không gợi ý chỗ tải lậu.
  - Bước `nghe`: đo mọi file được chọn, viết `plan-tho.csv` và ba phương án theo hướng một bài chủ đạo, chạy `ghep`. Ba phương án phải khác nhau rõ; ít bài thì khác ở cách đặt đoạn và nói rõ trong `ghi`.
  - Sau khi chọn: quy tắc đặt nhạc ở mục 5 của thiết kế; chạy `soi`, sửa tối đa 2 lần, còn lỗi thì ghi mốc giây vào `tom_tat`.
  - Không kéo từng đoạn về cùng độ to. Nhạc nhường lời bằng cột `muc`, thay cho cách trộn sẵn một file wav.
  - Cá nhân: không dừng vì giấy phép nhạc người dùng đưa, ghi `licenses.csv` là "người dùng cung cấp". Thương mại: giữ luật giấy phép cũ.
  - `ho-so-nguoi-dung.md` trên máy này (không lên GitHub) cũng đang ghi 3 đến 5 bài: sửa dòng đó cho khớp, giữ nguyên phần còn lại.
  - G5: xuất thêm bản `_khong-nhac` bằng `tach` rồi `export`, và `gan-nhac.txt`.
- [ ] **Step 4:** Chạy lại cùng `test_kiem_kho_tang`. Expected: PASS.
- [ ] **Step 5:** Commit `Quy trình: nhạc trước, hình theo nhạc`.

### Task 6: Hai màn hình nhạc

**Files:** Create `ui/nhac.js`; Modify `ui/index.html`, `ui/app.js` (`veDuAn`, `veViec`, `nghe`), `ui/app.css`, `ui` test cú pháp có sẵn tự nhận file mới

**Interfaces — Consumes:** `D.nhac` và các API ở Task 4. **Produces:** `veNhac()` do `veDuAn` gọi khi mục đang xem là G3, trạng thái `cho_duyet`, và `D.nhac.buoc` là `goi_y` hoặc `nghe`.

- [ ] **Step 1: Màn Chọn nhạc.** Dùng cả chiều ngang, bỏ cột phải. Trên: đường cảm xúc vẽ bằng SVG, có tên đoạn. Giữa: ô thả file (`id="tha"`) và các file đã có, mỗi file một ô chọn. Dưới: gợi ý gom theo nhóm, mỗi bài một dòng, nút **Nghe ↗**; link hỏng thì không có nút và ghi "Tìm theo tên". Nút chính `Dùng N bài này`, khóa khi N là 0. Nút phụ: **Gợi ý bài khác** (mở ô nhập), **Phim này không dùng nhạc** (hỏi lại một lần).
- [ ] **Step 2: Màn Nghe 3 phương án.** Trình phát ở trên, ba thẻ ở dưới: tên cảm giác chữ lớn, tên bài, đường nhạc đỏ chồng lên đường cảm xúc xám. Bấm thẻ thì đổi `src`, giữ giây và trạng thái đang phát; phím 1, 2, 3 cũng đổi. Nút **Chọn bản này** và **Chưa bản nào hợp**.
- [ ] **Step 3: Nối vào app.** `nghe()` nhận file thả khi có `#tha` trên trang. Dự án thương mại hiện ô xác nhận quyền dùng trước khi chép. Nút **Làm lại nhạc** ở mục Dựng phim khi bản dựng đã có, hỏi lại một lần và nói bản cũ được giữ.
- [ ] **Step 4: Kiểm bằng dự án giả** ở 2000x1050, 1240x780, 820x560: không tràn, không chồng, không lỗi console; đổi thẻ khi đang phát ở giây 12 thì bản mới phát từ 12 (lệch dưới 0,3 giây); thả 1 file tốt và 1 file hỏng thì thấy cả hai kết quả; dùng được bằng bàn phím.
- [ ] **Step 5:** Commit `Giao diện chọn nhạc và nghe thử`.

### Task 7: Chạy thật và phát hành 0.6.0

- [ ] **Step 1:** Chạy AI thật qua hai bước nhạc trên một dự án thử với clip giả và 3 bài nhạc giả tự tạo. Expected: đủ 20 gợi ý có link, 3 bản nghe thử, `soi` không còn `LOI`. Ghi số token vào `NHAT-KY.md`.
- [ ] **Step 2:** `tests\chay_het.py` và `cong_cu\kiem_repo.py`. Expected: mọi dòng "đạt" và "Sạch".
- [ ] **Step 3:** Một lượt soát toàn nhánh theo Review Focus, sửa lỗi nặng, chạy lại Step 2.
- [ ] **Step 4:** `PHIEN-BAN` thành `0.6.0`, thêm mục `## 0.6.0` vào `CO-GI-MOI.md`; đẩy nhánh `bo-cai`, chờ bộ cài thử đạt, rồi đẩy `main` và thẻ `v0.6.0`. Expected: `releases/latest` là v0.6.0 và link tải trả 200.
- [ ] **Step 5:** Người dùng bấm **Làm lại nhạc** trên dự án thật và nghe. Chỉnh các ngưỡng theo góp ý.
