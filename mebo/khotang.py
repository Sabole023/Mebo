"""Lọc kho tàng cho từng phim: đọc hết kịch bản, brief và bảng quét, rồi ghép đúng phần AI cần vào lời giao việc.
Không gọi AI. Mục cốt lõi phim nào cũng có; mục khác chỉ thêm khi phim cần; phần còn lại vẫn có mục lục để AI tự mở."""
import csv
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .tep import doc_json, ghi_chu
from .trangthai import APP

DOCS = "Project/Docs"
QUY_TRINH = f"{DOCS}/quy-trinh"  # nơi antigravity.chuan_bi chép quy trình vào dự án
MO_THEM = 3
HAI = r"(?<!\w)hài(?!\w)"
HIEU_UNG = "quy-trinh/3b-hieu-ung-va-chu.md"  # tra cứu, chỉ mở khi cần
DO_HOA = "quy-trinh/3c-do-hoa.md"

# Dấu hiệu trong kịch bản và brief -> vì sao đáng chú ý
DAU_HIEU = {
    "ky_niem": ("có kỷ niệm, đồ vật cũ", r"kỷ niệm|kỉ niệm|ký ức|kí ức|hồi ức|ngày xưa|hồi đó|hoài niệm|album|ảnh cũ|tuổi thơ|nhớ lại|quay về|năm ấy|memor(?:y|ies)|nostalg|childhood|old photo|flashback"),
    "mat_mat": ("có chia xa, mất mát", r"chia tay|chia xa|tạm biệt|mất mát|đã mất|qua đời|ra đi|vắng bóng|cô đơn|một mình|không còn nữa|goodbye|farewell|leaves|alone|passed away|breakup"),
    "xuc_dong": ("có khoảnh khắc xúc động", r"xúc động|ấm áp|cảm động|nước mắt|khóc|ôm|gia đình|bố|mẹ|bà|ông nội|ông ngoại|biết ơn|cảm ơn|tears|cry|hug|family|grandma|grandpa|mother|father|touching"),
    "nghe": ("kể về người và nghề", r"nghề|thợ|nghệ nhân|xưởng|lò rèn|tay nghề|gia truyền|chủ quán|đầu bếp|chân dung|phỏng vấn|nhân vật kể|craft\w*|artisan|workshop|interview|portrait"),
    "hanh_trinh": ("là một chuyến đi", r"chuyến đi|du lịch|hành trình|khám phá|phượt|sân bay|lên đường|điểm đến|check[- ]?in|trip|travel|journey|road ?trip"),
    "thu_thach": ("có thử thách hoặc luật chơi", r"thử thách|24 giờ|trong một ngày|luật chơi|challenge"),
    "lop": ("về lớp, trường, nhóm bạn", r"kỷ yếu|kỉ yếu|tốt nghiệp|lớp học|cả lớp|lớp mình|lớp tôi|học sinh|sinh viên|bạn bè|graduation|classmates?|yearbook"),
    "bung": ("có đoạn lặng rồi cao trào", r"cao trào|bùng nổ|bùng lên|vỡ òa|im lặng|lặng đi|hào hứng|kịch tính|climax|silence|explo\w+|drop"),
    "cu_chi": ("nhiều người, nhiều cử chỉ", r"đám đông|người lạ|mọi người|người qua đường|cử chỉ|nụ cười|ánh mắt|crowd|strangers?|smiles?|gestures?"),
    "mot_cu": ("có cú máy dài", r"cảnh dài|một cú máy|one[- ]take|long take|oner"),
    "ai": ("có cảnh tạo bằng AI", r"tạo bằng ai|phim ai|cảnh ai|hoạt hình|animation|ai[- ]generated"),
    "chat_lieu": ("dùng chất liệu cũ hoặc màn hình", r"giấy báo|phim nhựa|retro|vintage|băng cũ|vhs|quay màn hình|màn hình|hoài cổ|newspaper|film grain|screen record\w*"),
    "loi": ("có lời nói", r"lời thoại|lời bình|lời đọc|thoại|voice|phỏng vấn|nói:|hỏi:|dialogue|narrat\w+"),
    "dien_thoai": ("quay bằng điện thoại", r"điện thoại|iphone|smartphone"),
}


@dataclass(frozen=True)
class Nen:
    """Preset của một thể loại: điểm xuất phát, kịch bản còn thêm bớt. hang: dòng số đo trong bảng thể loại; trống là kho tàng chưa đo."""
    ten: str
    loai: str  # thể loại người dùng chọn
    hop: str  # dấu hiệu trong kịch bản
    mau: tuple[int, ...]
    hang: str = ""
    muc: tuple[tuple[int, str], ...] = ()


NEN = {
    "vlog_yen": Nen("Vlog yên tĩnh", r"vlog|đời thường|daily", r"bình yên|yên tĩnh|nhẹ nhàng|thư giãn|chậm rãi|pha cà phê|một ngày bình thường|peaceful|calm|slow life|routine", (11, 8, 1), "Vlog yên tĩnh", ((4, "Chuỗi cú"), (8, "2. "))),
    "vlog_di": Nen("Vlog hành trình", r"vlog|du lịch|travel", DAU_HIEU["hanh_trinh"][1] + "|" + DAU_HIEU["thu_thach"][1], (10, 11, 8), "Vlog hành trình", ((4, "Dựng vlog du lịch"), (4, "Chuỗi cú"), (8, "2. "), (6, "4. "))),
    "mv": Nen("MV", r"mv|music video|ca nhạc", r"mv|music video|ca khúc|ca sĩ|điệp khúc|lời bài hát|chorus|lyrics?", (1, 5, 4), "MV cốt truyện", ((4, "Căng rồi buông"), (8, "6. "), (6, "2. "), (6, "4. "))),
    "recap": Nen("Recap", r"recap|tổng kết|highlight", r"recap|tổng kết|nhìn lại|highlights?|khoảnh khắc đẹp nhất", (8, 10, 12), "Recap", ((8, "6. "), (8, "2. "), (6, "2. "), (6, "4. "), (3, "9. "))),
    "quang_cao": Nen("Quảng cáo, sản phẩm", r"quảng cáo|tvc|sản phẩm|thương hiệu|ads?|commercial", r"sản phẩm|thương hiệu|khách hàng|ưu đãi|đặt mua|ra mắt|products?|brand|call to action|cta", (9, 6, 5), "", ((8, "7. "), (6, "3. "), (4, "Căng rồi buông"))),
    "phong_van": Nen("Phỏng vấn, chân dung", r"phỏng vấn|chân dung|interview|portrait", DAU_HIEU["nghe"][1], (6, 9, 3), "Phỏng vấn, chân dung", ((3, "3. "), (3, "6. "), (6, "2. "))),
    "tai_lieu": Nen("Tài liệu", r"tài liệu|phóng sự|documentary", r"tài liệu|phóng sự|tư liệu|lịch sử|nhân chứng|documentary|archive", (6, 3, 2), "Tài liệu chân dung", ((3, "6. "), (3, "8. "), (6, "2. "))),
    "phim_ngan": Nen("Phim ngắn", r"phim ngắn|truyện|short film", r"nhân vật|int\.|ext\.|nội cảnh|ngoại cảnh|phân cảnh|character", (3, 2, 5), "Truyện ngắn", ((4, "Năm cách"), (4, "Căng rồi buông"), (6, "2. "), (6, "4. "))),
    "gia_dinh": Nen("Kỷ niệm, gia đình", r"kỷ niệm|gia đình|family", DAU_HIEU["ky_niem"][1] + r"|gia đình|family|grandma|grandpa", (1, 2, 11), "", ((4, "Năm cách"), (6, "6. "), (3, "8. "))),
    "ky_yeu": Nen("Kỷ yếu, lớp, nhóm bạn", r"kỷ yếu|lớp|trường|graduation", DAU_HIEU["lop"][1], (12, 1, 8), "", ((4, "Năm cách"), (6, "4. "))),
    "su_kien": Nen("Sự kiện, đám cưới", r"sự kiện|cưới|lễ|event|wedding", r"đám cưới|lễ cưới|cô dâu|chú rể|sự kiện|khai trương|hội nghị|buổi lễ|sân khấu|wedding|bride|groom|event|conference", (8, 1, 5), "", ((4, "Năm cách"), (8, "6. "), (6, "4. "))),
    "am_thuc": Nen("Ẩm thực", r"ẩm thực|nấu ăn|món ăn|food|cooking", r"món ăn|nấu|nguyên liệu|đầu bếp|quán ăn|hương vị|công thức|recipe|cook\w*|chef|dish", (6, 9, 11), "", ((6, "4. "), (6, "3. "))),
    "huong_dan": Nen("Hướng dẫn", r"hướng dẫn|tutorial|review|how to", r"hướng dẫn|bước 1|cách làm|mẹo|đánh giá|so sánh|tutorial|step 1|how to|review", (6, 9, 8), "Hướng dẫn", ((6, "3. "), (3, "7. "), (3, "9. "))),
    "the_thao": Nen("Thể thao, hành động", r"thể thao|sport|hành động|action", r"trận đấu|bàn thắng|cầu thủ|tập luyện|chạy bộ|đua|vận động viên|match|goal|athletes?|training|race", (10, 5, 9), "", ((8, "6. "), (6, "2. "), (6, "4. "), (4, "Căng rồi buông"))),
    "phim_ai": Nen("Phim AI, hoạt hình", r"phim ai|hoạt hình|animation", DAU_HIEU["ai"][1], (3, 4, 5), "", ((3, "10. "), (6, "4. "))),
}
VI = {"nhac": "có nhạc", "nhieu_bai": "có từ hai bài nhạc", "chu": "có chữ, phụ đề", "doc": "khung dọc", "ngan": "phim ngắn, tới một phút", "dai": "phim từ năm phút", "nhieu_noi": "đi qua nhiều cảnh",
      "log": "source log, HDR hoặc chưa rõ màu", "nhieu_may": "source từ nhiều máy", "nhieu_clip": "có từ 20 clip", "video_mau": "có video mẫu", "hai": "thuộc thể loại Hài do người dùng chọn", "recap": "là phim recap, nhìn lại"}

# (file, đầu tên mục, giai đoạn, cần dấu hiệu nào). "" là luôn có. N là bước chọn nhạc.
BANG = [
    (1, "Chọn cách dựng", "G0 G2", ""), (1, "Kể chuyện", "G2 G3", ""), (1, "Góc máy", "G2", ""), (1, "Nhịp cắt", "G3", ""),
    (1, "Nhạc, tiếng thật", "G3 N", "nhac"), (1, "Chỉnh màu", "G4", "ky_niem mat_mat nhieu_noi"), (1, "Chữ, tiêu đề", "G3", "chu"),
    (2, "1. ", "G4", ""), (2, "2. ", "G4", ""), (2, "3. ", "G4", "mat_mat ky_niem"), (2, "4. ", "G4", "log"), (2, "5. ", "G4", "dien_thoai"),
    (2, "6. ", "G4", "nhieu_may"), (2, "7. ", "G4", "video_mau"), (2, "8. ", "G4", ""), (2, "Thứ tự nên làm", "G4", "dien_thoai"),
    (3, "1. ", "G1", ""), (3, "1. ", "G3", "nhieu_clip"), (3, "2. ", "G1 G3 G5", ""), (3, "3. ", "G3", "loi+nhac"), (3, "4. ", "G3", "nhac"), (3, "5. ", "G3", "nhieu_bai"),
    (3, "6. ", "G3", "loi"), (3, "6. ", "G5", ""), (3, "7. ", "G3", "chu"), (3, "8. ", "G3", "chat_lieu"), (3, "9. ", "G3", "chat_lieu"), (3, "10. ", "G2 G3", "ai"),
    (4, "Biến một cảnh", "G2 G3", ""), (4, "Công thức 9 cú", "G1 G2", ""), (4, "Năm cách", "G3", "xuc_dong ky_niem mat_mat"), (4, "Biết lúc nào", "G3", ""),
    (4, "Nhịp là tốc độ", "G1 G3", ""), (4, "Vẽ bản đồ", "G2 G3", ""), (4, "Bảy kiểu cắt", "G3", ""), (4, "Căng rồi buông", "G3", "bung xuc_dong mat_mat"),
    (4, "Chuỗi cú", "G3", "hanh_trinh"), (4, "Dựng vlog du lịch", "G3", "hanh_trinh"), (4, "Thiết kế âm thanh", "G3 G5", ""), (4, "Da thật", "G4", ""),
    (4, "Khớp các cú", "G4", ""), (4, "Màu điện thoại", "G4", "dien_thoai"),
    (5, "Chọn mẫu nào", "G0 G3", ""),
    (6, "A. ", "G3", ""), (6, "B. ", "G3", ""), (6, "C. ", "G3", ""), (6, "D. ", "G3 N", "nhac"), (6, "E. ", "G4", ""),
    (6, "F. ", "G3 N", ""), (6, "1. ", "G3", ""), (6, "2. ", "G3", "bung dai"), (6, "3. ", "G3", "chu"), (6, "4. ", "G3", "cu_chi nhieu_noi"), (6, "5. ", "G3 N", ""), (6, "6. ", "G3 G4", "ky_niem mat_mat"),
    (7, "1. ", "G4", ""), (7, "2. ", "G4", ""), (7, "3. ", "G4", ""), (7, "4. ", "G4", ""), (7, "5. ", "G3", "loi+nhac"), (7, "6. ", "G3", "nhieu_clip"),
    (8, "1. ", "G3", ""), (8, "2. ", "G3", "dien_thoai hanh_trinh"), (8, "3. ", "G3", ""), (8, "4. ", "G3", ""), (8, "5. ", "G3 N", "ngan+nhac"), (8, "6. ", "G3 N", "nhac"),
    (8, "7. ", "G3", "doc"), (8, "8. ", "G3", ""), (8, "9. ", "G3", ""),
    (9, "1. ", "G2 G3", "hai"), (9, "2. ", "G2 G3", "hai"), (9, "3. ", "G3", "hai"), (9, "4. ", "G2 G3", "hai"), (9, "5. ", "G3", "hai"), (9, "6. ", "G3", "hai"), (9, "7. ", "G3 G5", "hai"),
    (10, "1. ", "G2 G3", ""), (10, "2. ", "G2 G3", ""), (10, "3. ", "G2 G3", ""), (10, "4. ", "G3", ""),
    (11, "1. ", "G2 G3", "recap"), (11, "2. ", "G2 G3 N", "recap"), (11, "3. ", "G3", "recap"), (11, "4. ", "G1 G2 G3", "recap"), (11, "5. ", "G3", "recap"),
    (11, "6. ", "G3", "recap"), (11, "7. ", "G3 N", "recap+nhac"), (11, "8. ", "G3", "recap"), (11, "9. ", "G3", "recap"),
]
# Mẫu dựng của file 5: điểm từ dấu hiệu trong kịch bản, cộng điểm nền của thể loại, rồi lấy ba mẫu hợp nhất
MAU = {1: "ky_niem ky_niem xuc_dong lop", 2: "mat_mat mat_mat ky_niem", 3: "dai dai", 4: "nhieu_noi", 5: "bung bung mat_mat", 6: "nghe nghe",
       7: "mot_cu mot_cu mot_cu", 8: "cu_chi cu_chi", 9: "nghe", 10: "thu_thach thu_thach hanh_trinh", 11: "hanh_trinh", 12: "lop lop lop"}
BANG += [(5, f"{n}. ", "", f"mau{n}") for n in MAU]
MAU_KHI_KHONG_RO = (11, 8, 9)


@dataclass
class Muc:
    file: int
    ten: str
    chu: str
    tu: int  # dòng đầu và dòng cuối trong file gốc
    den: int
    vi: str = ""


def _chuan(x) -> str:
    return unicodedata.normalize("NFC", str(x)).lower()


def _bo_dau(x: str) -> str:
    x = unicodedata.normalize("NFD", x.replace("đ", "d"))
    return "".join(c for c in x if not unicodedata.combining(c))


def _tim(mau: str, chu: str, khong_dau: bool) -> bool:
    return bool(re.search(rf"(?<!\w)(?:{_bo_dau(mau) if khong_dau else mau})(?!\w)", chu))


def _kho(skill: Path) -> list[tuple[int, Path]]:
    return sorted((int(m[1]), f) for f in (Path(skill) / "kho-tang").glob("*.md") if (m := re.match(r"(\d+)-", f.name)))


def doc(skill: Path) -> list[Muc]:
    """Mỗi mục `##` là một phần; riêng mục F của file 6 rất dài nên tách tới `###`."""
    ra = []
    for so, f in _kho(skill):
        dong, dau, sau_f = f.read_text(encoding="utf-8-sig").splitlines(), [], False
        for i, d in enumerate(dong):
            if d.startswith("## "):
                sau_f = so == 6 and d.startswith("## F.")
            if d.startswith("## ") or sau_f and d.startswith("### "):
                dau.append(i)
        ra += [Muc(so, dong[a].lstrip("# ").strip(), "\n".join(dong[a + 1:b]).strip(), a + 1, b) for a, b in zip(dau, [*dau[1:], len(dong)])]
    return ra


def thieu(skill: Path) -> list[str]:
    """Kho tàng riêng của người dùng có thể khác: thiếu mục nào trong bảng chọn thì không dùng bản gọn. File 9 trở đi ra sau nên thiếu cả file thì thôi."""
    co = doc(skill)
    ra = [f"{f}: {d}" for f, d, *_ in BANG if (f <= 8 or any(m.file == f for m in co)) and not any(m.file == f and m.ten.startswith(d) for m in co)]
    return ra + [x for x in ("SKILL.md", *(f"quy-trinh/{i}-*.md" for i in range(7))) if not any(Path(skill).glob(x))]


def chon_nen(loai: str, chu: str, khong_dau: bool = False) -> list[str]:
    """Preset chính và phụ. Thể loại người dùng chọn quyết định nhóm; kịch bản chọn trong nhóm đó và thêm preset phụ."""
    diem = {k: len(set(re.findall(rf"(?<!\w)(?:{_bo_dau(n.hop) if khong_dau else n.hop})(?!\w)", chu))) for k, n in NEN.items()}
    khop = [k for k, n in NEN.items() if re.search(rf"(?<!\w)(?:{n.loai})(?!\w)", loai)]
    theo_diem = sorted((k for k in NEN if diem[k]), key=lambda k: -diem[k])
    chinh = max(khop, key=lambda k: diem[k]) if khop else theo_diem[0] if theo_diem else None
    phu = next((k for k in theo_diem if k != chinh and k not in khop), None)
    return [k for k in (chinh, phu) if k]


def _bang_quet(du_an: Path) -> list[dict]:
    try:
        with open(Path(du_an) / DOCS / "scan/inventory.csv", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except (OSError, ValueError, csv.Error):
        return []


def _giay(x) -> float:
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(giây|s\b|sec|phút|p\b|min|m\b)?", _chuan(x or ""))
    return 0 if not m else float(m[1].replace(",", ".")) * (60 if (m[2] or "").startswith(("ph", "p", "m")) else 1)


def tin_hieu(du_an: Path, b: dict) -> dict[str, str]:
    """Đọc trọn kịch bản và mọi thứ đã biết về phim. Trả về dấu hiệu -> lý do viết cho AI đọc."""
    du_an = Path(du_an)
    try:
        kich_ban = (du_an / DOCS / "kich-ban.txt").read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        kich_ban = ""
    try:
        kq = (doc_json(du_an / APP / "kich-ban.json", {}) or {}).get("kq") or {}
        canh = [c for c in kq.get("canh") or kq.get("nhom") or [] if isinstance(c, dict)]
    except (ValueError, AttributeError, OSError):
        canh = []
    loai = _chuan(b.get("the_loai") or "")
    chu = _chuan("\n".join([kich_ban, loai, *(str(b.get(k) or "") for k in ("ten", "muc_dich", "cam_xuc", "bat_buoc_co", "ghi_chu")), *(f"{c.get('ten')} {c.get('ly_do', '')}" for c in canh)]))
    khong_dau = _bo_dau(chu) == chu
    ra = {k: vi for k, (vi, mau) in DAU_HIEU.items() if _tim(mau, chu, khong_dau)}
    nen = chon_nen("" if loai == "de_xuat" else loai, chu, khong_dau)
    ra["nen"] = " ".join(nen)
    ra |= {"recap": VI["recap"]} if "recap" in nen or re.search(NEN["recap"].loai, loai) else {}

    def them(k, dung):
        if dung:
            ra[k] = VI[k]
    bai = [x for x in (b.get("nhac") if isinstance(b.get("nhac"), list) else []) if x]
    thu_muc = du_an / "Sound/Music"
    so_bai = max(len(bai), sum(f.is_file() for f in thu_muc.iterdir()) if thu_muc.is_dir() else 0)
    them("hai", bool(re.search(HAI, loai)) and "the_loai" not in (b.get("ai_the") or []))  # chỉ khi người dùng chọn, không suy từ kịch bản
    them("nhac", b.get("nhac") != "khong")
    them("nhieu_bai", b.get("nhac") != "khong" and so_bai > 1)
    them("chu", b.get("phu_de") in ("nghe", "kich_ban", "file") or bool(b.get("chu")))
    if b.get("phu_de") in ("nghe", "kich_ban", "file") or b.get("khoang_lang") in ("vua", "gat") or b.get("voice") or re.search(r'["“][^"”\n]{8,}["”]', kich_ban):
        ra["loi"] = DAU_HIEU["loi"][0]
    them("doc", str(b.get("ty_le")) in ("9:16", "4:5") or "tiktok" in _chuan(b.get("noi_dang") or ""))
    dai = _giay(b.get("thoi_luong"))
    them("ngan", 0 < dai <= 60)
    them("dai", dai >= 300)
    so_canh = max(len(canh), len(re.findall(r"(?im)^\s*(?:cảnh|canh|scene|sc)\s*\d+", kich_ban)))
    them("nhieu_noi", so_canh >= 4)
    them("video_mau", b.get("video_mau") not in (None, "", "de_xuat"))
    quet = _bang_quet(du_an)
    co = " ".join(str(x.get("flags") or "") for x in quet)
    them("log", b.get("may_quay") in ("slog3", "vlog", "clog3", "lut", "khong_ro") or "HDR" in co)
    if "vfr" in co or any(re.match(r"(IMG|VID|PXL|DJI_MIMO)_", Path(str(x.get("file"))).name, re.I) for x in quet):
        ra["dien_thoai"] = DAU_HIEU["dien_thoai"][0]
    them("nhieu_may", len({(x.get("w"), x.get("h"), x.get("codec"), x.get("pix")) for x in quet if x.get("w") not in (None, "", "0")}) > 1)
    them("nhieu_clip", len(quet) >= 20)
    diem = {n: sum(k in ra for k in ds.split()) + sum(cong for k, diem_nen in zip(nen, ((2.5, 1.5, .5), (1.2, .4, 0))) for m, cong in zip(NEN[k].mau, diem_nen) if m == n) for n, ds in MAU.items()}
    hop = [n for n in sorted(MAU, key=lambda n: -diem[n]) if diem[n]][:3]
    for n in hop or MAU_KHI_KHONG_RO:
        vi = dict.fromkeys([*(ra[k] for k in MAU[n].split() if k in ra), *(f"hợp {NEN[k].ten}" for k in nen if n in NEN[k].mau)])
        ra[f"mau{n}"] = ", ".join(vi) or "chưa rõ loại phim, dùng để so"
    return ra


def chon(skill: Path, gd: list[str], th: dict[str, str]) -> tuple[list[Muc], list[Muc]]:
    """Mục đưa cho AI và mục còn lại. gd: các giai đoạn của lượt này, N là bước chọn nhạc."""
    dung, con, nen = [], [], [NEN[k] for k in th.get("nen", "").split()]
    for m in doc(skill):
        vi = next((f"nền {n.ten}" for n in nen for f, dau in n.muc if f == m.file and m.ten.startswith(dau)
                   and any((f, dau) == x[:2] and set(x[2].split()) & set(gd) and all(k in th for k in ("nhac",) if k in x[3]) for x in BANG)), None)
        for f, dau, o, can in BANG:
            if vi or f != m.file or not m.ten.startswith(dau) or not set(o.split() or ("G0", "G3")) & set(gd):
                continue
            if not can:
                vi = "luôn dùng"
                break
            if ly := [", ".join(th[k] for k in nhom.split("+")) for nhom in can.split() if all(k in th for k in nhom.split("+"))]:
                vi = "; ".join(dict.fromkeys(ly))
        if vi:
            m.vi = vi
        (dung if vi else con).append(m)
    return dung, con


def _bo_link(x: str) -> str:
    """Link video mẫu không giúp gì cho lúc dựng mà rất dài; tên và mốc giây thì giữ."""
    return re.sub(r"\[([^\]\n]+)\]\(https?://[^)\s]*\)", r"\1", x)


def _phan(chu: str, tieu_de: str) -> str:
    """Một mục của SKILL.md, tới tiêu đề kế cùng cấp hoặc cao hơn."""
    m = re.search(rf"(?ms)^(#+) {re.escape(tieu_de)}.*?(?=^#{{1,2}} |\Z)", chu)
    return m[0].strip() if m else ""


def _quy_uoc(f: Path, gd: list[str], nhac: bool, th: dict) -> str:
    ds = {int(m[1]): m[0].strip() for m in re.finditer(r"(?ms)^(\d+)\. .*?(?=^\d+\. |\Z)", Path(f).read_text(encoding="utf-8"))}
    dung = [2, 3, 4, 5, 6, 8, 9, 11, 13, 15]
    dung += [10] if "G1" in gd else []
    dung += [12] if nhac else []
    dung += [14] if {"G2", "G3"} & set(gd) else []
    dung += [16] if {"G2", "G3"} & set(gd) and {"loi", "chu"} & set(th) else []
    return "\n".join(ds[i] for i in sorted(dung) if i in ds).replace("tối đa 60 dòng", "tối đa 25 dòng, mỗi dòng một ý")


def _quy_trinh(skill: Path, gd: list[str], nhac: bool) -> list[str]:
    so = {"G0": "0", "G1": "1", "G2": "2", "G3": "" if nhac else "3", "G4": "45", "G5": "6"}
    ra = []
    for i in "".join(so.get(g, "") for g in gd):
        x = next((Path(skill) / "quy-trinh").glob(f"{i}-*.md")).read_text(encoding="utf-8-sig")
        x = re.sub(r"\A> \*\*Trước khi làm:\*\*.*?\n+", "", x)
        if i == "0":  # app đã tạo dự án và hỏi brief, chỉ còn phần chọn hướng dựng
            x = "# Giai đoạn 0: Chuẩn bị\n\n" + "\n\n".join(d for d in x.split("\n\n") if d.startswith(("Ghi vào `brief.md`", "**Không có kịch bản", "**Chọn mẫu")))
        ra.append(x.strip())
    return ra


def _ho_so(skill: Path) -> str:
    try:
        x = (Path(skill) / "ho-so-nguoi-dung.md").read_text(encoding="utf-8-sig").strip()
        mau = Path(skill) / "ho-so-mau.md"
        return "" if mau.exists() and x == mau.read_text(encoding="utf-8-sig").strip() else x
    except OSError:
        return ""


def _huong(th: dict) -> str:
    nen = [NEN[k] for k in th.get("nen", "").split()]
    if not nen:
        return "# Hướng dựng\n\nChưa rõ thể loại. Xem kịch bản và hình rồi tự chọn hướng, nêu lý do."
    dong = [f"- {'Nền chính' if not i else 'Mượn thêm'}: **{n.ten}**. " + (f"Số đo: dòng \"{n.hang}\" trong bảng thể loại." if n.hang else "Kho tàng chưa có số đo riêng cho loại này: lấy mẫu dựng dưới đây làm điểm thử, nói rõ với người dùng.") for i, n in enumerate(nen)]
    return ("# Hướng dựng\n\n" + "\n".join(dong) + "\n\nĐây là điểm xuất phát, không phải khuôn. Mỗi phim một khác: kịch bản, cảm xúc trong brief và hình thật quyết định mẫu nào giữ, bỏ hay trộn. "
            "Nêu trong `kho-tang-ap-dung.md` vì sao cách dựng này hợp đúng phim này.")


def ghep(skill: Path, quy_uoc: Path, du_an: Path, b: dict, gd: list[str], nhac: bool = False) -> str:
    """Bản hướng dẫn trọn vẹn cho một lượt. Bước chọn nhạc (nhac) thay cho phần dựng của G3."""
    skill, th = Path(skill), tin_hieu(du_an, b)
    loc = [("N" if nhac and g == "G3" else g) for g in gd]
    dung, con = chon(skill, loc, th)
    sk = (skill / "SKILL.md").read_text(encoding="utf-8-sig")
    vi = [v for k, v in th.items() if k != "nen" and not k.startswith("mau")]
    cong = [g for g in loc if g != "N"]
    p = ["# Hướng dẫn cho lượt này\n\nMebo đã đọc kịch bản, brief và bảng quét, rồi chọn sẵn phần quy trình và kho tàng cần cho phim này. "
         "**Mọi thứ phải đọc đã nằm ở đây:** không mở SKILL.md, quy-uoc-app.md, quy-trinh/ hay kho-tang/ để đọc lại. "
         f"Phim này {', '.join(vi) or 'chưa có dấu hiệu rõ'}. Dấu hiệu do máy tìm theo chữ nên có thể nhầm: kịch bản và hình thật đúng hơn.",
         _huong(th),
         "# Luật kho tàng\n\nKho tàng là cách dựng phải theo, không phải tài liệu đọc thêm. Chọn phương pháp hợp với footage, làm đúng từng bước, rồi ghi vào `Project/Docs/kho-tang-ap-dung.md` "
         "bảng `| Cổng | File | Mục | Áp dụng ở đâu |`: cột Mục chép đúng tên mục, cột cuối nêu shot hoặc mốc giây, tối đa 20 chữ. Mỗi file kho tàng dưới đây 1 đến 2 dòng. Mục không hợp thì \"Không dùng: lý do\". "
         "Ghi mà không làm trên timeline là báo cáo sai." + (" Kiểm trước khi gửi duyệt, còn `FAIL` thì sửa: " + ", ".join(f"`python Project/Docs/kiem_kho_tang.py {g} Project/Docs/kho-tang-ap-dung.md {QUY_TRINH}/kho-tang`" for g in cong) + "." if cong else ""),
         "**Viết ngắn:** không kể lại việc đang làm giữa các lệnh, không chép lại nội dung hướng dẫn, bảng thì mỗi ô một ý. Ngắn ở chữ báo cáo, không ngắn ở việc dựng: vẫn làm đủ mọi bước và tự soát.",
         "**Một vòng xuất:** đo và nghe mọi clip sẽ dùng trước khi viết kế hoạch, rồi quyết luôn mức tiếng, chỗ tiếng vào trước hoặc ra sau hình, khoảng lặng, mờ dần và khung phóng. Xuất xong, soát hết một lượt, gom mọi chỗ cần sửa rồi mới xuất lại; lỗi thật thì vẫn phải sửa. "
         "Gộp các lệnh kiểm vào một lần gọi. ffmpeg và ffprobe chỉ in dòng cần: thêm `-hide_banner -nostats`, đo từng nửa giây thì ghi ra file rồi lấy vài số; việc không cần số đo thì dùng `-v error`." if {"G3", "G4", "G5"} & set(gd) and not nhac else "",
         _phan(sk, "Nguyên tắc"), _phan(sk, "Khi các nguồn khác nhau"),
         "# Quy ước của app\n\n" + _quy_uoc(quy_uoc, gd, nhac, th), *_quy_trinh(skill, gd, nhac)]
    if "G3" in gd and not nhac and (skill / HIEU_UNG).exists():
        p.append(f"# Hiệu ứng, chuyển cảnh, bộ lọc và chữ\n\nPhim cần thứ nào trong đây thì mở `{QUY_TRINH}/{HIEU_UNG}` một lần (file này được mở): có cách viết vào plan.csv và đủ tên dùng được. Không tự đặt tên khác, không vẽ `.mov` cho thứ đã có sẵn.")
        if (skill / DO_HOA).exists():
            p.append(f"# Đồ họa (motion graphic)\n\nPhim cần tiêu đề đồ họa, số liệu, bảng tên, khung ảnh, giới thiệu nhân vật thì mở `{QUY_TRINH}/{DO_HOA}` một lần, chọn một bộ phong cách, rồi mở đúng một file của bộ đó trong `{QUY_TRINH}/quy-trinh/do-hoa/`.")
    if {"G0", "G3"} & set(gd) and (hs := _ho_so(skill)):
        p.append("# Gu của người dùng\n\n" + hs)
    p.append("# Kho tàng cho phim này\n\n" + "\n\n".join(f"## [File {m.file}] {m.ten}\n(Vì sao: {m.vi})\n\n{m.chu}".strip() for m in dung))
    ten = {so: f.name for so, f in _kho(skill)}
    p.append(f"# Mục còn lại\n\nPhim cần kỹ thuật nào dưới đây thì mở đúng số dòng đó, tối đa {MO_THEM} mục, và ghi vào bảng kho tàng như mục khác. Folder: `{QUY_TRINH}/kho-tang/`.\n\n"
             + "\n".join(f"- `{ten[f]}`: " + "; ".join(f"{m.ten} (dòng {m.tu}-{m.den})" for m in con if m.file == f) for f in sorted({m.file for m in con})))
    x = _bo_link("\n\n".join(x for x in p if x)).replace("${CLAUDE_SKILL_DIR}", QUY_TRINH)
    ghi_chu(Path(du_an) / APP / f"huong-dan-{gd[-1]}{'-nhac' if nhac else ''}.md", x)
    return x
