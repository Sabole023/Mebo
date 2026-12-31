"""Mở giao diện với dự án giả để thử bằng trình duyệt: python -X utf8 cong_cu/thu_ui.py <folder trống>

AI là bản giả nên không tốn hạn mức. Địa chỉ nằm trong <folder>/url.txt. Hình và tiếng do FFmpeg vẽ ra."""
import csv
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))
os.environ["GIA"] = "ok"
from mebo import ghichu, mayphat, trangthai  # noqa: E402
from mebo.api import Api  # noqa: E402

N = Path(sys.argv[1]).resolve()
if N.exists() and any(N.iterdir()):
    sys.exit(f"{N} phải là folder trống")
for x in ("goc", "tv", "src"):
    (N / x).mkdir(parents=True)
(N / "cd.json").write_text(json.dumps({"goc": str(N / "goc"), "thu_vien": str(N / "tv")}), encoding="utf-8")
GIA = [sys.executable, "-X", "utf8", str(APP / "tests/claude_gia.py")]
api = Api(N / "cd.json", tao_lenh=lambda c, s, q, m: GIA + (["--resume", s] if s else []))


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


viec = [("-f", "lavfi", "-i", f"testsrc2=s={s}:r=30:d=30", "-f", "lavfi", "-i", "sine=440:d=30", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "34", "-shortest", N / ten)
        for s, ten in (("540x960", "doc.mp4"), ("960x540", "ngang.mp4"))]
viec += [("-f", "lavfi", "-i", "anoisesrc=d=40:a=0.6,volume='0.15+0.85*abs(sin(t/6))':eval=frame", N / "tv/nhac.wav"), ("-f", "lavfi", "-i", "anoisesrc=d=1:a=0.5", N / "tv/vut.wav")]
viec += [("-f", "lavfi", "-i", f"{m}=s={'426x240' if i % 3 else '240x426'}:r=9", "-frames:v", 1, "-vf", f"tile=3x3,hue=h={i * 30}", N / f"src/{i}.jpg")
         for i, m in enumerate(["testsrc2", "mandelbrot", "smptebars", "cellauto", "rgbtestsrc", "life"] * 2, 1)]
with ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda v: ff(*v), viec))


def dung(ten_goi, gd, tt, kq=None, video="doc.mp4", nhieu=False, **k):
    f = N / "src/a.mp4"
    f.write_bytes(b"x")
    r = api.goi("tao", {"b": {"ten": ten_goi, "phan_mem": "Premiere", "muc_duyet": 6, "the_loai": "Vlog", "noi_dang": "TikTok", "ty_le": "9:16", "thoi_luong": "60 giây",
                              "source": [str(f)], "da_sao_luu": False, "thuong_mai": False}})
    da = N / "goc" / r["du_lieu"]
    sc = da / "Project/Docs/scan/sheets"
    sc.mkdir(parents=True)
    with open(sc.parent / "inventory.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.writer(h)
        w.writerow(["file", "sec", "sheet", "tag", "verdict", "reason"])
        for i in range(1, 31):
            j = (i - 1) % 12 + 1
            if i <= 12:
                (sc / f"C{i:02d}.jpg").write_bytes((N / f"src/{i}.jpg").read_bytes())
            w.writerow([f"F:/x/C{i:02d}.MP4", i * 1.5, f"C{j:02d}.jpg", f"SC{i:02d}_CauTruongTien_Toan", "chon" if i < 22 else "du phong" if i < 28 else "loai", "mờ" if i > 27 else ""])
    with open(da / "Project/Docs/bang.csv", "w", encoding="utf-8-sig", newline="") as h:
        csv.writer(h).writerows([["file", "loai"], [str(f), "A roll"]])
    if gd >= "G3":
        for i, ten in enumerate(("Edit_001.mp4", "Edit_002.mp4")):
            (da / "Export/Preview" / ten).write_bytes((N / video).read_bytes())
            os.utime(da / "Export/Preview" / ten, (time.time() - 99 + i,) * 2)
        with open(da / "Project/Docs/plan.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.writer(h)
            w.writerow(["track", "file", "in", "out", "start", "note", "gain", "muc"])
            for i in range(24):
                w.writerow(["V1+A1", str(da / "Export/Preview/Edit_002.mp4") if i % 3 else f"C{i % 12 + 1:02d}_x.mov", 0, 1.25, "", f"SC{i:02d} cảnh {i}", "", ""])
            w.writerows([["V2", "T01_TieuDe.mov", 0, 3, 1, "CHU T01_Lớp 12 của tụi mình", "", ""], ["V2", "T02_Ket.mov", 0, 2.5, 26, "CHU T02_Cảm ơn", "", ""]])
            w.writerows([["A2", str(N / "tv/vut.wav"), 0, .8, s, "Vút", -6, ""] for s in (4, 11, 19)])
            w.writerow(["A3", str(N / "tv/nhac.wav"), 5, 35, 0, "Nhạc nền", -14, "0:-6 12:0 16:-14 17:-14 19:0"])
            if nhieu:
                w.writerows([[f"{a}{i}", "mat.wav", 0, 2, i, f"Lớp {i}", "", ""] for a, m in (("V", 9), ("A", 15)) for i in range(4, m)])
        os.utime(da / "Project/Docs/plan.csv", (time.time() - 98.5,) * 2)  # sau Edit_001, trước Edit_002
        (da / "Project/PR/Edit_002.xml").write_text("x")
    trangthai.ghi(da, {**trangthai.doc(da), "giai_doan": gd, "trang_thai": tt, "session_id": "p", "luot_bat_dau": time.time() - 200, **k})
    if kq is not None:
        g = da / "Project/Docs/app/cho-duyet.json"
        g.write_text(json.dumps({"cong": gd, "trang_thai": "cho_duyet", "tom_tat": "Bản dựng dài 30 giây, 24 cảnh. Nhịp nhanh dần về cuối. Chưa nghe được nhạc.", "xem": ["Project/Docs/brief.md"], "cau_hoi": [], **kq}, ensure_ascii=False), encoding="utf-8")
        trangthai.ghi(da, {**trangthai.doc(da), "ket_qua": trangthai.doc_cho_duyet(da, 0)})
    return da


S = "Project/Docs/scan/sheets/"
MOI = [{"id": "q1", "hoi": "Mở phim bằng cảnh nào?", "lua_chon": ["Sân trường", "Cổng trường", "Cả lớp cười"], "phu": ["Yên, gợi nhớ", "Vào chuyện nhanh", "Vui ngay từ đầu"],
        "hinh": [S + "C01.jpg", 6.5, S + "C04.jpg"], "de_xuat": 0, "them": "Sân trường gợi tò mò ngay giây đầu."},
       {"id": "q2", "hoi": "Chữ trên phim?", "lua_chon": ["Chữ nhỏ", "Chữ lớn"], "phu": ["Như phim điện ảnh", "Dễ đọc trên điện thoại"], "de_xuat": 1},
       {"id": "q3", "hoi": "Có câu nói nào muốn giữ?", "lua_chon": []}]
DAI = [{"id": "q0", "hoi": "Bạn chọn bài nhạc nào, và cho phép tôi tải về chứ? Nghe thử trước tại: Carefree https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1400037 | Kroks và Long Day https://mixkit.co/free-stock-music/mood/nostalgic-and-sentimental/",
        "lua_chon": ["Carefree (Kevin MacLeod, 3:25): ukulele, guitar, vui nhẹ. Cho tải", "Kroks (Eugenio Mininni, Mixkit, 3:48): guitar mộc, hoài niệm. Cho tải https://mixkit.co/a", "Tôi tự đưa bài khác vào Sound/Music", "Bài thứ tư", "Bài thứ năm", "Bài thứ sáu"], "de_xuat": 0, "ly_do": "Hợp nhịp."},
       {"id": "q1", "hoi": "Không có đề xuất?", "lua_chon": ["Có", "Không"]}]
SOAT = {"buoc": "xong", "chua": "", "loi": [
    {"id": 1, "giay": 4.5, "thay": "Mặt bị cắt mất trán", "vi_sao": "Đây là hình nặng nhất", "tt": "da_sua"}, {"id": 2, "giay": 12, "thay": "Hai cú giống nhau đứng cạnh nhau", "vi_sao": "", "tt": "giu", "ly_do": "cố ý lặp để nhấn"},
    {"id": 3, "giay": 21.5, "thay": "Chữ hiện hơi nhanh, có thể đọc không kịp", "vi_sao": "", "tt": "nen_xem"}]}
da = dung("Kỷ yếu lớp 12", "G3", "cho_duyet", {"cau_hoi": MOI}, soat=SOAT)
dung("Phim ngang có câu hỏi dài", "G3", "cho_duyet", {"cau_hoi": DAI}, "ngang.mp4", nhieu=True)
da = dung("Có ghi chú", "G4", "cho_duyet", {})
ghichu.them(da, "Export/Preview/Edit_002.mp4", 10.4, "Cắt nhanh hơn")
ghichu.them(da, "Export/Preview/Edit_002.mp4", 21.5, "Chữ to hơn một chút")
da = dung("Lễ hội áo dài", "G5", "xong", {}, "ngang.mp4")
(da / "Export/Final/Master.mp4").write_bytes((N / "ngang.mp4").read_bytes())
dung("Chuyến đi Huế mùa thu", "G1", "cho_duyet", {"tom_tat": "Đã xem 30 file. Ba file mờ đã loại."})
dung("Đám cưới Minh Anh", "G2", "cho_duyet", {"tom_tat": "Đủ cảnh cho bản 30 giây.\n\nCòn thiếu một cảnh toàn để kết.", "xem": [S + "C01.jpg", S + "C02.jpg", "Project/Docs/brief.md"], "cau_hoi": MOI[2:]})
dung("Quán cà phê nhỏ", "G2", "loi", thong_bao="Claude dừng mà chưa gửi kết quả. Bấm Chạy tiếp để thử lại.")
da = dung("Về thăm bà", "G2", "cho_duyet", {"tom_tat": "Mình xem xong 30 clip và kịch bản. Phim 52 giây, đi từ yên tĩnh tới ấm áp rồi lắng lại. Còn 3 chỗ cần bạn chọn.", "cau_hoi": [
    {"id": "q1", "hoi": "Mở phim bằng gì?", "lua_chon": ["Cây cầu", "Chợ sáng", "Con tàu"], "phu": ["Yên, gợi nhớ", "Vào chuyện nhanh", "Kể ngược lại"], "hinh": [S + "C01.jpg", S + "C04.jpg", S + "C08.jpg"], "de_xuat": 0, "them": "Cây cầu gợi nhớ ngay giây đầu."}, *MOI[1:]]})
(da / "Project/Docs/app/canh-phim.json").write_text(json.dumps({"canh": [{"id": f"SC{i:02d}", "ten": t, "giay": g, "clip": [f"C{i * 2:02d}.MP4"], "y": "Cảnh thử"} for i, (t, g) in enumerate(
    [("Cầu lúc sáng sớm", 7), ("Bà đi chợ", 12), ("Đạp xe qua phố cũ của ngày xưa", 9.5), ("Bữa cơm gia đình", 14), ("Bà vẫy tay", 4), ("Tàu rời ga", 10)], 1)]}, ensure_ascii=False), encoding="utf-8")
(da / "Project/Docs/app/hoi-dap.json").write_text(json.dumps([{"ai": "ban", "chu": "Phim có buồn quá không?", "g": "G2"}, {"ai": "claude", "chu": "Hơi trầm ở cuối. Mình có thể kết bằng cảnh cơm cho ấm hơn.", "g": "G2"}], ensure_ascii=False), encoding="utf-8")
da = dung("Có phụ đề chờ soát", "G3", "cho_duyet", {})
b = json.loads((da / "Project/Docs/app/brief.json").read_text(encoding="utf-8"))
(da / "Project/Docs/app/brief.json").write_text(json.dumps({**b, "phu_de": "nghe"}), encoding="utf-8")
(da / "Project/Docs/phu-de.srt").write_text("\n".join(f"{i}\n00:00:{i * 2:02d},000 --> 00:00:{i * 2 + 1:02d},500\nCâu nói thứ {i} trong phim\n" for i in range(1, 13)), encoding="utf-8")
da = dung("Kịch bản đang soạn", "G0", "nhap")
kb = {"kieu": "co", "chu": "Cảnh 1. Sáng sớm, cầu Trường Tiền còn sương.\n\nCảnh 2. Bà đi chợ, chọn cá. \"Cá này tươi, mua về kho.\"\n\nCảnh 3. Bà đứng ở cổng vẫy tay."}
api.dp._ghi_ho_so(da, {"ten": "Kịch bản đang soạn", "source": [str(N / "src/a.mp4")], "da_sao_luu": False, "phan_mem": "DaVinci Resolve", "muc_duyet": 6, "kb": kb, "the_loai": "Vlog", "cam_xuc": "Hoài niệm", "noi_dang": "TikTok", "thoi_luong": "1 phút", "ty_le": "9:16", "ai_the": ["the_loai", "cam_xuc", "noi_dang", "thoi_luong", "ty_le"]})
from mebo import kichban, phanloai  # noqa: E402
ma = [c["id"] for c in phanloai.kho(da)]
(da / kichban.LUU).write_text(json.dumps({"tt": "xong", "buoc": "", "loi": "", "dau": kichban.dau(api.dp.brief(da)), "kq": {"the": {}, "nhom": [], "font": [], "canh": [
    {"ten": "Cầu lúc sáng sớm", "can": "du", "clip": ma[:3], "ly_do": "Thấy rõ cầu và sương"}, {"ten": "Bà đi chợ", "can": "nghi", "clip": ma[3:4], "ly_do": "Hơi tối, có thể dùng được"}, {"ten": "Bà vẫy tay ở cổng", "can": "thieu", "clip": [], "ly_do": "Không thấy clip nào"}]}}, ensure_ascii=False), encoding="utf-8")
url, _ = mayphat.mo(api, APP / "ui")
(N / "url.txt").write_text(url)
print(url, flush=True)
time.sleep(4 * 3600)
