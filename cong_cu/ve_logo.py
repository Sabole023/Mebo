"""Xuất logo Mebo ra mọi cỡ từ một hình gốc: python cong_cu/ve_logo.py (cần Pillow).

Chữ m trên khung 64x64, nét giữa là đầu phát trên timeline."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

UI = Path(__file__).resolve().parent.parent / "ui"
NEN, TRANG, DO = "#0b0b0b", "#efefef", "#d3202a"
DAU_PHAT = [(21.5, 7), (42.5, 7), (42.5, 16.5), (36.5, 24), (36.5, 59), (27.5, 59), (27.5, 24), (21.5, 16.5)]
SVG = ('<path fill="none" stroke="{mau}" stroke-width="9" d="M12.5 55V35a8.5 8.5 0 0 1 8.5-8.5h4M39 26.5h4a8.5 8.5 0 0 1 8.5 8.5v20"/>'
       '<path fill="#d3202a" d="M21.5 7h21v9.5l-6 7.5v35h-9V24l-6-7.5z"/>')
NHO = 8  # vẽ to gấp 8 rồi thu lại cho mịn


def ky_hieu(px: int, ti_le: float, nen: bool = True, mau: str = TRANG) -> Image.Image:
    c = px * NHO
    a = Image.new("RGBA", (c, c))
    d = ImageDraw.Draw(a)
    if nen:
        d.rounded_rectangle((0, 0, c - 1, c - 1), c * 13 / 64, fill=NEN)
    s = c / 64 * ti_le

    def p(x, y):
        return c / 2 + (x - 32) * s, c / 2 + (y - 33) * s
    lop = Image.new("L", (c, c))
    v = ImageDraw.Draw(lop)
    for g in (1, -1):  # hai vòm đối xứng quanh nét giữa
        def h(x1, y1, x2, y2):
            a1, a2 = sorted((32 + g * (x1 - 32), 32 + g * (x2 - 32)))
            return *p(a1, y1), *p(a2, y2)
        v.rectangle(h(8, 35, 17, 55), fill=255)
        v.rectangle(h(21, 22, 25, 31), fill=255)
        v.pieslice(h(8, 22, 34, 48), *((180, 270) if g == 1 else (270, 360)), fill=255)
        v.pieslice(h(17, 31, 25, 39), *((180, 270) if g == 1 else (270, 360)), fill=0)
        v.rectangle(h(21, 31, 34, 55), fill=0)
        v.rectangle(h(17, 35, 34, 55), fill=0)
        v.rectangle(h(25.01, 20, 32, 31.5), fill=0)
    a.paste(mau, (0, 0), lop)
    d.polygon([p(*q) for q in DAU_PHAT], fill=DO)
    return a.resize((px, px), Image.LANCZOS)


def ngang(cao: int, mau: str) -> Image.Image:
    """Tên mebo với ký hiệu thay chữ m: hai vòm cao đúng bằng chữ thường, chân chạm đường chữ."""
    ttf = str(UI / "font/BeVietnamPro-Bold.ttf")
    x = ImageFont.truetype(ttf, 1000).getbbox("x", anchor="ls")
    f = ImageFont.truetype(ttf, int(cao * 33 / 64 * 1000 / -x[1]))
    vi_tri, a = cao * 57 / 64, Image.new("RGBA", (cao * 4, cao))
    a.alpha_composite(ky_hieu(cao, 1, False, mau))
    d = ImageDraw.Draw(a)
    for c in "ebo":
        d.text((vi_tri, cao * 54 / 64), c, mau, f, anchor="ls")
        vi_tri += f.getlength(c) - f.size * .035
    return a.crop(a.getbbox())


def ti_le(px: int) -> float:
    return .74 if px > 64 else .82 if px > 32 else .96


def main() -> None:
    co = [256, 128, 64, 48, 40, 32, 24, 20, 16]
    anh = [ky_hieu(x, ti_le(x)) for x in co]
    anh[0].save(UI / "mebo.ico", sizes=[(x, x) for x in co], append_images=anh[1:])
    (UI / "mebo.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="#0b0b0b"/>'
                                 f'<g transform="translate(32 32) scale(.82) translate(-32 -33)">{SVG.format(mau=TRANG)}</g></svg>\n', encoding="utf-8", newline="\n")
    for ten, mau in (("logo-toi.png", TRANG), ("logo-sang.png", NEN)):
        ngang(160, mau).save(UI / ten, optimize=True)


if __name__ == "__main__":
    main()