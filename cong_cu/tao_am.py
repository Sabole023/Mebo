"""Sinh bộ âm thanh đi kèm Mebo bằng công thức, không lấy từ đâu: python -X utf8 cong_cu/tao_am.py (cần numpy, FFmpeg).
Ra mebo/kem/am-thanh/<ma>.ogg và danh-sach.json: {ma: [tên, nhóm, giây]}."""
import json
import subprocess
from pathlib import Path

import numpy as np

R, RA = 48000, Path(__file__).resolve().parent.parent / "mebo/kem/am-thanh"
g = np.random.default_rng(7)
T = lambda s: np.arange(int(s * R)) / R  # noqa: E731
tat = lambda t, k: np.exp(-t * k)  # noqa: E731


def quet(t, f):
    """Sóng sin có cao độ f(t) đổi theo thời gian."""
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / R)


def on(s, thap, cao):
    """Tiếng ồn chỉ giữ dải tần thap..cao."""
    n = int(s * R)
    p = np.fft.rfft(g.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / R)
    p *= 1 / (1 + (thap / np.maximum(f, 1)) ** 4) / (1 + (f / cao) ** 4)
    x = np.fft.irfft(p, n)
    return x / np.abs(x).max()


def dat(*ds):
    """Ghép [(giây bắt đầu, tiếng)] vào một dải."""
    x = np.zeros(max(int(a * R) + len(b) for a, b in ds))
    for a, b in ds:
        x[int(a * R):int(a * R) + len(b)] += b
    return x


def vang(x, dai=1.0, muc=.3):
    n = int(dai * R)
    d = g.standard_normal(n) * np.exp(-np.arange(n) / R * 6 / dai)
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(d, m), m)
    return np.pad(x, (0, n)) + muc * y / (np.abs(y).max() + 1e-9) * np.abs(x).max()


def ken(f, s, rung=0.0):
    """Tiếng kèn đồng: nhiều bồi âm, vào hơi mềm."""
    t = T(s)
    ff = f * (1 + rung * np.sin(2 * np.pi * 5.5 * t))
    x = sum(quet(t, ff * k) / k ** 1.1 for k in range(1, 10))
    return x * np.minimum(1, t / .04) * np.minimum(1, (s - t) / .06)


def chuong(f, s=1.4, k=4):
    t = T(s)
    return sum(a * quet(t, f * b) * tat(t, k * c) for a, b, c in ((1, 1, 1), (.5, 2.76, 1.8), (.25, 5.4, 3)))


def vut(s, a, b, dinh=.6):
    t = T(s) / s
    f0, x, n = a + (b - a) * t, on(s, 100, 12000), int(s * R)
    y, lp, bp = np.zeros(n), 0.0, 0.0
    for i in range(n):  # bộ lọc dải di chuyển, tạo tiếng gió lướt
        k = 2 * np.sin(np.pi * f0[i] / R)
        lp += k * bp
        bp += k * (x[i] - lp - .5 * bp)
        y[i] = bp
    return y * np.where(t < dinh, (t / dinh) ** 2, ((1 - t) / (1 - dinh)) ** 1.5)


t1, t2 = T(1), T(2)
DS = {
    "boom-tram": ("Boom trầm", "Meme", lambda: vang(np.tanh(3 * quet(T(1.6), 38 + 90 * tat(T(1.6), 18)) * tat(T(1.6), 2.4)), 1.4, .25)),
    "boom-rung": ("Boom méo tiếng", "Meme", lambda: np.tanh(9 * quet(t2, 45 + 60 * tat(t2, 9)) * tat(t2, 1.8))),
    "ken-buon": ("Kèn buồn", "Meme", lambda: dat((0, ken(311, .38)), (.42, ken(294, .38)), (.84, ken(277, .38)), (1.26, ken(262, 1.3, .025)))),
    "ken-thang": ("Kèn chiến thắng", "Meme", lambda: vang(dat((0, ken(392, .14)), (.16, ken(392, .14)), (.32, ken(392, .14)), (.48, ken(523, .9)), (.48, .6 * ken(659, .9))), .8, .2)),
    "coi-hoi": ("Còi hơi", "Meme", lambda: np.tanh(1.5 * sum(ken(f, .95) for f in (466, 554, 698)))),
    "coi-hoi-ba": ("Còi hơi ba nhịp", "Meme", lambda: np.tanh(1.5 * sum(dat((0, ken(f, .14)), (.18, ken(f, .14)), (.36, ken(f, .8))) for f in (466, 554, 698)))),
    "de-keu": ("Dế kêu, im lặng", "Hài", lambda: dat(*[(a + i * .055, quet(T(.035), 4300) * np.hanning(len(T(.035)))) for a in (0, .8, 1.6) for i in range(5)])),
    "lo-xo": ("Lò xo bật", "Hài", lambda: quet(t1, 180 + 90 * np.sin(2 * np.pi * (4 + 14 * t1) * t1)) * tat(t1, 4)),
    "nhay-cao": ("Nhảy lên", "Hài", lambda: quet(T(.35), 260 + 900 * (T(.35) / .35) ** 1.6) * np.minimum(1, (.35 - T(.35)) / .08)),
    "roi-xuong": ("Rơi từ trên cao", "Hài", lambda: quet(T(1.5), 1900 - 1500 * (T(1.5) / 1.5) ** 1.2 + 12 * np.sin(38 * T(1.5))) * np.minimum(1, (1.5 - T(1.5)) / .1)),
    "te-bich": ("Té cái bịch", "Hài", lambda: dat((0, quet(T(.4), 60 + 120 * tat(T(.4), 30)) * tat(T(.4), 11)), (0, .5 * on(.15, 200, 2500) * tat(T(.15), 40)))),
    "chat-tay": ("Cú tát", "Hài", lambda: vang(on(.18, 700, 6500) * tat(T(.18), 38), .35, .2)),
    "trong-hai": ("Ba đùm tss", "Hài", lambda: dat((0, quet(T(.25), 110 + 90 * tat(T(.25), 30)) * tat(T(.25), 14)), (.2, quet(T(.25), 80 + 70 * tat(T(.25), 30)) * tat(T(.25), 14)), (.45, .6 * on(1.1, 5000, 16000) * tat(T(1.1), 4)))),
    "rut-day": ("Đĩa xước, khựng lại", "Hài", lambda: (.6 * on(.55, 500, 5000) + .5 * quet(T(.55), 700 + 600 * np.sin(2 * np.pi * 3.4 * T(.55)))) * np.abs(np.sin(2 * np.pi * 3.4 * T(.55))) * np.minimum(1, (.55 - T(.55)) / .05)),
    "chop-mat": ("Chớp mắt", "Hài", lambda: dat((0, chuong(1900, .12, 30)), (.13, chuong(2300, .16, 26)))),
    "chay-tron": ("Chạy cuống cuồng", "Hài", lambda: dat(*[(i * .075, quet(T(.06), 320 + 70 * (i % 2)) * tat(T(.06), 45)) for i in range(16)])),
    "sai-roi": ("Sai rồi", "Báo hiệu", lambda: np.tanh(2 * dat((0, ken(150, .22)), (.28, ken(112, .55))))),
    "dung-roi": ("Đúng rồi", "Báo hiệu", lambda: dat((0, chuong(988, .5, 7)), (.11, chuong(1319, 1.1, 5)))),
    "ding": ("Ding", "Báo hiệu", lambda: chuong(1568, 1.6, 3.2)),
    "tin-nhan": ("Tin nhắn tới", "Báo hiệu", lambda: dat((0, chuong(1175, .25, 14)), (.1, chuong(1760, .5, 10)))),
    "tien-xu": ("Nhặt xu", "Báo hiệu", lambda: dat((0, .5 * np.sign(quet(T(.07), 988))), (.07, .5 * np.sign(quet(T(.45), 1319)) * tat(T(.45), 8)))),
    "len-cap": ("Lên cấp", "Báo hiệu", lambda: dat(*[(i * .07, .5 * np.sign(quet(T(.16), f)) * tat(T(.16), 10)) for i, f in enumerate((523, 659, 784, 1047, 1319))])),
    "thua-cuoc": ("Thua cuộc", "Báo hiệu", lambda: dat(*[(i * .16, .5 * np.sign(quet(T(.2), f)) * tat(T(.2), 7)) for i, f in enumerate((523, 466, 392, 311, 233))])),
    "dem-nguoc": ("Bíp đếm ngược", "Báo hiệu", lambda: dat(*[(i, quet(T(.1), 880) * np.hanning(len(T(.1)))) for i in range(3)], (3, quet(T(.5), 1760) * np.minimum(1, (.5 - T(.5)) / .1)))),
    "bip-che": ("Bíp che lời", "Báo hiệu", lambda: .7 * quet(t1, 1000) * np.minimum(1, np.minimum(t1, 1 - t1) / .005)),
    "vut-nhanh": ("Vụt nhanh", "Chuyển cảnh", lambda: vut(.35, 500, 5000)),
    "vut-manh": ("Vụt mạnh", "Chuyển cảnh", lambda: vut(.6, 250, 3200, .7)),
    "vut-tram": ("Vụt trầm", "Chuyển cảnh", lambda: vut(.8, 120, 900, .55)),
    "vut-nguoc": ("Hút ngược", "Chuyển cảnh", lambda: vut(.9, 3500, 400, .92)),
    "len-cao": ("Dâng lên", "Chuyển cảnh", lambda: (.5 * on(2, 800, 9000) + .5 * quet(t2, 180 * 2 ** (t2 * 1.6))) * (t2 / 2) ** 2.2),
    "tua-nguoc": ("Tua ngược băng", "Chuyển cảnh", lambda: (.35 * on(1, 1500, 9000) + quet(t1, 900 + 700 * np.sin(2 * np.pi * 9 * t1) + 900 * t1) * .5) * np.minimum(1, (1 - t1) / .06)),
    "nhieu-song": ("Nhiễu sóng", "Chuyển cảnh", lambda: on(.5, 300, 12000) * np.repeat(g.random(25) > .35, R // 50) * np.repeat(g.random(25), R // 50)),
    "chup-anh": ("Chụp ảnh", "Thao tác", lambda: dat((0, on(.03, 1500, 9000) * tat(T(.03), 90)), (.07, .8 * on(.05, 900, 7000) * tat(T(.05), 70)))),
    "bam-nut": ("Bấm nút", "Thao tác", lambda: dat((0, on(.012, 1800, 8000)), (.07, .6 * on(.012, 1400, 6000)))),
    "go-phim": ("Gõ phím", "Thao tác", lambda: dat(*[(a, m * on(.02, 900, 7000) * tat(T(.02), 160)) for a, m in zip(np.cumsum(.06 + .09 * g.random(14)), .5 + .5 * g.random(14))])),
    "bop": ("Bóp, nổi chữ", "Thao tác", lambda: quet(T(.09), 420 + 900 * T(.09) / .09) * np.hanning(len(T(.09)))),
    "bong-bong": ("Bong bóng", "Thao tác", lambda: dat(*[(a, quet(T(.08), f + f * T(.08) / .08) * np.hanning(len(T(.08)))) for a, f in ((0, 420), (.1, 610), (.17, 520), (.27, 760))])),
    "lap-lanh": ("Lấp lánh", "Thao tác", lambda: vang(dat(*[(i * .05, .5 * chuong(f, .6, 8)) for i, f in enumerate((2093, 2637, 3136, 3951, 4186, 5274))]), 1, .2)),
    "tim-dap": ("Tim đập", "Căng thẳng", lambda: dat(*[(a + b, m * quet(T(.2), 45 + 40 * tat(T(.2), 30)) * tat(T(.2), 18)) for a in (0, .85, 1.7) for b, m in ((0, 1), (.24, .7))])),
    "giat-minh": ("Giật mình", "Căng thẳng", lambda: vang(sum(ken(f, .7) * tat(T(.7), 3) for f in (311, 330, 466, 494, 698, 740)), 1.5, .3)),
    "nen-cang": ("Nền căng", "Căng thẳng", lambda: (lambda t: (quet(t, 55) + quet(t, 55.7) + .4 * quet(t, 82.9) + .15 * on(4, 60, 500)) * np.minimum(1, np.minimum(t, 4 - t) / .8))(T(4))),
    "tich-tac": ("Tích tắc", "Căng thẳng", lambda: dat(*[(i * .5, (1 if i % 2 else .75) * on(.02, 2000 if i % 2 else 1300, 7000) * tat(T(.02), 180)) for i in range(8)])),
}


def main():
    RA.mkdir(parents=True, exist_ok=True)
    dai = {}
    for ma, (_, _, ham) in DS.items():
        x = np.asarray(ham(), dtype=np.float64)
        x = x - x.mean()
        x[:48] *= np.linspace(0, 1, 48)
        x[-480:] *= np.linspace(1, 0, 480)
        x = np.pad(x / np.abs(x).max() * .8, (0, 960))  # mọi tiếng cùng đỉnh -2 dB
        dai[ma] = round(len(x) / R, 1)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", "-map_metadata", "-1", str(RA / f"{ma}.ogg")], input=x.astype("<f4").tobytes(), check=True)
    (RA / "danh-sach.json").write_text(json.dumps({k: [*v[:2], dai[k]] for k, v in DS.items()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
