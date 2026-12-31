"""Vẽ bộ sticker đi kèm Mebo bằng hình cơ bản và font có giấy phép OFL trong ui/phong: python -X utf8 cong_cu/tao_sticker.py (cần Pillow).
Ra mebo/kem/sticker/<ma>.png và danh-sach.json: {ma: [tên, nhóm]}."""
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

G = Path(__file__).resolve().parent.parent
RA, PHONG, N = G / "mebo/kem/sticker", G / "ui/phong", 1024
DO, VANG, DEN, TRANG, XANH, LA, CAM, HONG, TIM = "#e3202b", "#ffd21f", "#161616", "#ffffff", "#2f8cff", "#2fbf5b", "#ff7a1a", "#ff6fa8", "#8b4dff"


def nen():
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def vien(im, day=26):
    """Viền trắng bọc quanh như sticker cắt, thêm bóng nhẹ."""
    a = im.getchannel("A")
    b = a.filter(ImageFilter.GaussianBlur(day / 1.6)).point(lambda v: min(255, max(0, (v - 14) * 9)))
    ra = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bong = ImageChops.offset(b, 0, 12).filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 90 // 255)
    ra.paste((0, 0, 0, 255), mask=bong)
    t = Image.new("RGBA", im.size, (255, 255, 255, 0))
    t.putalpha(b)
    ra.alpha_composite(t)
    ra.alpha_composite(im)
    return ra


def sao(d, x, y, r1, r2, n, mau, goc=-90.0, **k):
    d.polygon([(x + (r1 if i % 2 == 0 else r2) * math.cos(math.radians(goc + 180 * i / n)), y + (r1 if i % 2 == 0 else r2) * math.sin(math.radians(goc + 180 * i / n))) for i in range(2 * n)], fill=mau, **k)


def chu(noi_dung, mau, font="Bangers-Regular", nghieng=-6, nen_=None):
    im, d = nen()
    dong = noi_dung.split("\n")
    c = 420
    while c > 40:
        f = ImageFont.truetype(str(PHONG / f"{font}.ttf"), c)
        o = [d.textbbox((0, 0), x, font=f, stroke_width=c // 14) for x in dong]
        if max(b[2] - b[0] for b in o) <= 800 and sum(b[3] - b[1] for b in o) + 30 * (len(o) - 1) <= 640:
            break
        c -= 6
    cao, y = sum(b[3] - b[1] for b in o) + 30 * (len(o) - 1), 0
    y = (N - cao) / 2
    if nen_:
        r = max(b[2] - b[0] for b in o) / 2 + 50
        d.rounded_rectangle((N / 2 - r, y - 44, N / 2 + r, y + cao + 44), 60, fill=nen_)
    for x, b in zip(dong, o):
        d.text(((N - b[2] - b[0]) / 2, y - b[1]), x, font=f, fill=mau, stroke_width=0 if nen_ else c // 14, stroke_fill=DEN)
        y += b[3] - b[1] + 30
    return im.rotate(-nghieng, Image.Resampling.BICUBIC)


def mat(ve, mau=VANG):
    im, d = nen()
    d.ellipse((152, 152, 872, 872), fill=mau, outline=DEN, width=22)
    ve(d)
    return im


def mat_dac(d, x, y, r=44):
    d.ellipse((x - r, y - r * 1.3, x + r, y + r * 1.3), fill=DEN)


def mat_cuoi(d, x, y):
    d.arc((x - 90, y - 60, x + 90, y + 120), 190, 350, fill=DEN, width=30)


def cuoi_xiu(d):
    for x in (350, 674):
        mat_cuoi(d, x, 400)
        d.ellipse((x - 150 if x < 512 else x + 40, 460, x - 40 if x < 512 else x + 150, 640), fill=XANH, outline=DEN, width=12)
    d.chord((320, 440, 704, 800), 0, 180, fill=DEN)
    d.chord((400, 660, 624, 790), 0, 180, fill=DO)


def khoc(d):
    for x in (370, 654):
        d.rectangle((x - 42, 440, x + 42, 800), fill=XANH)
        d.arc((x - 80, 350, x + 80, 470), 10, 170, fill=DEN, width=28)
    d.chord((410, 620, 614, 800), 180, 360, fill=DEN)


def soc(d):
    for x in (380, 644):
        d.ellipse((x - 95, 330, x + 95, 520), fill=TRANG, outline=DEN, width=16)
        d.ellipse((x - 22, 402, x + 22, 446), fill=DEN)
    d.ellipse((430, 590, 594, 800), fill=DEN)


def gian(d):
    d.line((290, 340, 460, 420), fill=DEN, width=34)
    d.line((734, 340, 564, 420), fill=DEN, width=34)
    mat_dac(d, 390, 480)
    mat_dac(d, 634, 480)
    d.arc((370, 640, 654, 860), 200, 340, fill=DEN, width=34)


def do(d):
    d.line((290, 440, 460, 440), fill=DEN, width=32)
    d.line((564, 440, 734, 440), fill=DEN, width=32)
    d.line((390, 680, 634, 680), fill=DEN, width=32)


def yeu(d):
    for x in (365, 659):
        tim(d, x, 440, 105, DO)
    d.chord((350, 500, 674, 790), 10, 170, fill=DEN)


def nhay(d):
    mat_dac(d, 380, 440)
    d.arc((560, 400, 740, 520), 190, 350, fill=DEN, width=32)
    d.arc((350, 470, 674, 760), 20, 160, fill=DEN, width=34)


def ngu(d):
    for x in (380, 644):
        d.arc((x - 80, 380, x + 80, 500), 10, 170, fill=DEN, width=28)
    d.ellipse((465, 630, 560, 730), fill=DEN)


def tim(d, x, y, r, mau, **k):
    d.polygon([(x + r / 17 * 16 * math.sin(t) ** 3, y - r / 17 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (i * math.pi / 60 for i in range(120))], fill=mau, **k)


def hinh(ham):
    im, d = nen()
    ham(d)
    return im


def mui_ten(d):
    d.polygon([(130, 420), (560, 420), (560, 250), (900, 512), (560, 774), (560, 604), (130, 604)], fill=DO, outline=DEN, width=20)


def mui_cong(d):
    d.arc((180, 260, 860, 1060), 185, 318, fill=DO, width=70)
    d.polygon([(690, 440), (905, 350), (860, 610)], fill=DO)


def khoanh(d):
    for i in range(3):
        d.arc((140 + i * 16, 280 - i * 14, 880 - i * 10, 750 + i * 16), -80 + i * 25, 285 + i * 20, fill=DO, width=26)


def gach(d):
    d.line([(150 + i * 60, 512 + (34 if i % 2 else -34)) for i in range(13)], fill=DO, width=36, joint="curve")


def dau_x(d):
    for a, b in (((250, 250), (774, 774)), ((774, 250), (250, 774))):
        d.line((a, b), fill=DO, width=130)


def dau_v(d):
    d.line(((210, 540), (430, 760), (820, 290)), fill=LA, width=130, joint="curve")


def no(d):
    sao(d, 512, 512, 440, 270, 13, DO)
    sao(d, 512, 512, 330, 200, 13, CAM, -80)
    sao(d, 512, 512, 210, 120, 13, VANG, -90)


def tia(d):
    for i in range(20):
        a = math.radians(i * 18)
        r = 260 if i % 2 else 300
        d.polygon([(512 + r * math.cos(a), 512 + r * math.sin(a)), (512 + 480 * math.cos(a - .05), 512 + 480 * math.sin(a - .05)), (512 + 480 * math.cos(a + .05), 512 + 480 * math.sin(a + .05))], fill=DEN)


def set_(d):
    d.polygon([(590, 110), (270, 560), (480, 560), (400, 914), (760, 420), (540, 420)], fill=VANG, outline=DEN, width=22)


def lap_lanh(d):
    for x, y, r in ((430, 560, 330), (770, 280, 170), (780, 770, 120)):
        sao(d, x, y, r, r * .2, 4, VANG)


def mo_hoi(d):
    for x, y, r in ((360, 380, 110), (660, 560, 150)):
        d.polygon([(x, y - r * 2), (x - r * .92, y - r * .3), (x + r * .92, y - r * .3)], fill=XANH)
        d.ellipse((x - r, y - r, x + r, y + r), fill=XANH)
        d.arc((x - r * .65, y - r * .65, x + r * .65, y + r * .65), 100, 170, fill=TRANG, width=int(r * .16))


def gan(d):
    for a in range(4):
        g = a * math.pi / 2
        p = [(512 + (q * math.cos(g) - w * math.sin(g)), 512 + (q * math.sin(g) + w * math.cos(g))) for q, w in ((90, 380), (110, 150), (150, 110), (380, 90))]
        d.line(p, fill=DO, width=84, joint="curve")


def vuong_mien(d):
    d.polygon([(170, 330), (360, 520), (512, 230), (664, 520), (854, 330), (800, 760), (224, 760)], fill=VANG, outline=DEN, width=22)
    for x, y in ((170, 320), (512, 220), (854, 320)):
        d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=DO, outline=DEN, width=14)


def kinh(d):
    o = 56
    for y, hang in enumerate(("################", "#WW#####.#WW####", "##WW####.##WW###", ".######...#####.", "..####.....###..")):
        for x, c in enumerate(hang):
            if c != ".":
                d.rectangle((64 + x * o, 370 + y * o, 64 + (x + 1) * o, 370 + (y + 1) * o), fill=TRANG if c == "W" else DEN)


def bong_noi(d):
    d.polygon([(300, 640), (240, 900), (520, 690)], fill=TRANG, outline=DEN, width=22)
    d.ellipse((100, 170, 924, 740), fill=TRANG, outline=DEN, width=22)
    d.polygon([(318, 640), (270, 850), (480, 690)], fill=TRANG)


def bong_nghi(d):
    for x, y, r in ((330, 420, 190), (520, 330, 200), (720, 430, 190), (610, 560, 180), (400, 580, 170)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=DEN)
    for x, y, r in ((280, 820, 62), (190, 920, 38)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=TRANG, outline=DEN, width=20)
    for x, y, r in ((330, 420, 168), (520, 330, 178), (720, 430, 168), (610, 560, 158), (400, 580, 148)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=TRANG)


def lua(d):
    for s, m in ((1, DO), (.68, CAM), (.38, VANG)):
        p = [(512, 90), (640, 330), (720, 260), (810, 560), (740, 810), (512, 920), (284, 810), (214, 560), (330, 400), (400, 470)]
        d.polygon([(512 + (x - 512) * s, 900 + (y - 900) * s) for x, y in p], fill=m)


def dau_vet(d):
    for y, a, b in ((330, 160, 780), (512, 240, 900), (694, 130, 700)):
        d.polygon([(a, y - 8), (b, y - 34), (b, y + 34), (a, y + 8)], fill=DEN)



def den(d):
    d.ellipse((290, 130, 734, 600), fill=VANG, outline=DEN, width=22)
    d.polygon([(400, 560), (624, 560), (600, 720), (424, 720)], fill=VANG, outline=DEN, width=18)
    for y in (730, 790):
        d.rounded_rectangle((410, y, 614, y + 48), 20, fill="#8f8f8f", outline=DEN, width=12)


def chong_chong(d):  # vòng xoáy chóng mặt
    p = [(512 + (30 + 4.2 * i) * math.cos(i * .22), 512 + (30 + 4.2 * i) * math.sin(i * .22)) for i in range(90)]
    d.line(p, fill=TIM, width=52, joint="curve")


V, C, D_, T_ = "Chữ vui", "Cảm xúc", "Chỉ dẫn", "Trang trí"
CHU = {"ha": ("HẢ?", VANG), "ua": ("ỦA?", XANH), "wow": ("WOW!", CAM), "troi-oi": ("TRỜI ƠI!", DO), "xin": ("XỊN!", LA), "gi-vay": ("GÌ VẬY?", HONG), "cuoi-xiu": ("CƯỜI\nXỈU", VANG), "khong": ("KHÔNG!!", DO), "het-cuu": ("HẾT\nCỨU", TIM),
       "dinh": ("ĐỈNH!", CAM), "soc": ("SỐC!", DO), "chay": ("CHẠY!!", VANG), "thoi-xong": ("THÔI\nXONG", XANH), "toang": ("TOANG!", DO), "yeu": ("YÊU QUÁ", HONG), "bup": ("BỤP!", VANG), "mlem": ("MLEM", HONG), "kho-hieu": ("???", TRANG)}
NHAN = {"ket-qua": ("KẾT QUẢ", DO, TRANG), "it-phut-sau": ("ÍT PHÚT SAU", DEN, VANG), "luu-y": ("LƯU Ý", VANG, DEN), "truoc": ("TRƯỚC", DEN, TRANG), "sau": ("SAU", LA, TRANG), "phan-1": ("PHẦN 1", TIM, TRANG), "con-nua": ("CÒN NỮA", XANH, TRANG)}
DS = {**{f"chu-{k}": (x.replace("\n", " ").capitalize(), V, lambda x=x, m=m: chu(x, m)) for k, (x, m) in CHU.items()},
      **{f"nhan-{k}": (x.capitalize(), D_, lambda x=x, n=n, m=m: chu(x, m, "Baloo2-Bold", 0, n)) for k, (x, n, m) in NHAN.items()},
      **{f"mat-{k}": (t, C, lambda h=h, m=m: mat(h, m)) for k, t, h, m in (("cuoi-xiu", "Cười chảy nước mắt", cuoi_xiu, VANG), ("khoc", "Khóc", khoc, VANG), ("soc", "Mặt sốc", soc, VANG), ("gian", "Giận", gian, "#ff5a3c"), ("do", "Đơ", do, VANG), ("yeu", "Mắt tim", yeu, VANG), ("nhay", "Nháy mắt", nhay, VANG), ("ngu", "Buồn ngủ", ngu, "#9cc7ff"))},
      **{k: (t, n, lambda h=h: hinh(h)) for k, t, n, h in (("mui-ten", "Mũi tên", D_, mui_ten), ("mui-ten-cong", "Mũi tên cong", D_, mui_cong), ("khoanh-do", "Khoanh đỏ", D_, khoanh), ("gach-chan", "Gạch chân", D_, gach), ("dau-x", "Dấu X", D_, dau_x), ("dau-v", "Dấu đúng", D_, dau_v),
       ("bong-noi", "Bóng thoại", T_, bong_noi), ("bong-nghi", "Bóng suy nghĩ", T_, bong_nghi), ("no", "Nổ", T_, no), ("tia-nhan", "Tia nhấn", T_, tia), ("tia-set", "Tia sét", T_, set_), ("lap-lanh", "Lấp lánh", T_, lap_lanh), ("lua", "Lửa", T_, lua), ("vuong-mien", "Vương miện", T_, vuong_mien),
       ("kinh-ngau", "Kính ngầu", T_, kinh), ("tim-do", "Trái tim", T_, lambda d: tim(d, 512, 490, 380, DO)), ("ngoi-sao", "Ngôi sao", T_, lambda d: sao(d, 512, 540, 420, 180, 5, VANG)), ("vach-toc-do", "Vạch tốc độ", T_, dau_vet), ("bong-den", "Ý tưởng", T_, den),
       ("mo-hoi", "Mồ hôi", C, mo_hoi), ("gan-gian", "Nổi gân", C, gan), ("chong-mat", "Chóng mặt", C, chong_chong))}}


def main():
    RA.mkdir(parents=True, exist_ok=True)
    for ma, (_, _, ham) in DS.items():
        im = vien(ham())
        im = im.crop(im.getbbox())
        im.thumbnail((512, 512), Image.Resampling.LANCZOS)
        im = im.crop((0, 0, im.width // 2 * 2, im.height // 2 * 2))
        im.quantize(200, method=Image.Quantize.FASTOCTREE).save(RA / f"{ma}.png", optimize=True)
    (RA / "danh-sach.json").write_text(json.dumps({k: v[:2] for k, v in DS.items()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
