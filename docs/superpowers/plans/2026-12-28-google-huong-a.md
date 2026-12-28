# Chạy đúng với Google: kế hoạch

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Làm trong một phiên, soát một lần ở cuối.

**Goal:** Dựng trọn một phim bằng Mebo chỉ với tài khoản Google.
**Architecture:** Mọi điều riêng của Google nằm trong `mebo/antigravity.py`. `dieuphoi.py` chỉ gọi thêm hàm nếu bộ máy có. Giao diện đọc `han_muc` cùng dạng với Claude.
**Spec:** `docs/superpowers/specs/2026-12-28-google-huong-a-design.md`

## Đã thử thật (agy 1.6.4, 28/12/2026)

- `--mode plan` đọc được ảnh gộp và trả JSON ngay.
- `--settings '{"permissions":{"allow":[...]}}'` có tác dụng cho đúng lần chạy đó. Đối chứng: bỏ ra thì lệnh bị chặn.
- Có công cụ `search_web`. Link trả về là link chuyển hướng `vertexaisearch.cloud.google.com/grounding-api-redirect/...`.
- Mỗi lượt ngắn tốn khoảng 1% hạn mức tuần của gói Pro dùng thử.

## Global Constraints

- Không dùng cờ bỏ qua hỏi quyền. Không ghi vào settings.json của người dùng. Quyền họ đã cấm thì vẫn cấm.
- Không tự bật AI credits. Không đổi cách chạy bằng Claude.
- Chữ giao diện ngắn, tiếng Việt.

## Review Focus

- `agy usage` lỗi hoặc chậm: app vẫn chạy, chỉ không hiện phần trăm.
- Hết hạn mức giữa lượt: giữ tiến độ, báo giờ có lại.
- Tài khoản không có model Mebo muốn: để agy tự chọn.
- settings.json của người dùng có `deny`: vẫn còn trong quyền gửi kèm.
- Link chuyển hướng dẫn tới trang lạ: bỏ link, không mở theo.

## Task 1: Hạn mức, model, quyền (`mebo/antigravity.py`, `tests/test_bo_may.py`)

- [ ] `doc_han(d: dict) -> dict`: `{"seven_day": {"utilization": 0.53, "resets_at": "..."}}`, thêm `five_hour` khi có. Chỉ lấy nhóm Gemini. Dữ liệu lạ thì `{}`.
- [ ] `han_muc(cd) -> dict`, `cac_model(cd) -> list[str]` (nhớ lại khi thành công).
- [ ] `model`, `model_nhe`: người dùng đặt thì theo họ; không thì `gemini-helium-medium` cho việc nhẹ, `gemini-helium-high` cho dựng và màu, chỉ khi có trong danh sách.
- [ ] `quyen_mot_lan(f) -> str`: JSON gồm quyền sẵn có của người dùng cộng `QUYEN`; `lenh` gửi qua `--settings`. `lenh_nhe` không gửi.
- [ ] `doan_loi(chu, han) -> str | None`: `het_han_muc`, `chua_dang_nhap` hoặc `None`.
- [ ] `Dich` đổi tên công cụ đọc, ghi, tìm web sang tên app đã biết.

## Task 2: Điều phối và nhạc (`mebo/dieuphoi.py`, `mebo/kichban.py`, `mebo/nhac.py`, `mebo/api.py`)

- [ ] `DieuPhoi.xem_han(cho=False)`: hỏi hạn mức; `cho=False` thì chạy nền. Gọi khi mở app và sau mỗi lượt.
- [ ] `DieuPhoi.ro_loi(k)`: lỗi "khac" được đoán lại bằng `doan_loi`. Lời báo hết hạn mức có giờ nạp lại.
- [ ] `nhac.giai_link(du_an, mo=...)`: đổi link chuyển hướng của Google trong `goi-y.json` thành link thật, chạy trước `nhac.kiem`.
- [ ] Lời giao việc và lời đọc nhanh hợp với công cụ của Gemini.

## Task 3: Giao diện (`ui/app.js`, `ui/logic.js`, `tests/test_logic.py`)

- [ ] `conHan(hanMuc)`, `nenHoiHan(hanMuc, boMay, ham, ts, D)` trong `logic.js`.
- [ ] Góc trên hiện phần trăm khi chỉ có hạn mức tuần, kèm giờ nạp lại.
- [ ] Còn dưới 15% mà bước tới có dựng hoặc màu thì hỏi "Chạy luôn" hay "Để sau".
- [ ] Ghi chú riêng tư cạnh ô chọn AI; README.

## Task 4: Chạy thật

- [ ] Phim giả 20 giây, sáu clip, từ đọc nhanh tới bản cuối. Ghi hạn mức từng bước, dừng khi còn 15%.
- [ ] Ghi số đo vào README. Soát toàn bộ khác biệt một lần.
