"""Gom một bản dựng thành folder để mở tiếp trong Premiere, DaVinci hoặc CapCut. Source chỉ được đọc, không gọi AI."""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import quote, unquote

from . import canh, luu

PHAN_MEM = ("Premiere", "DaVinci", "CapCut")
VEDIT = Path(__file__).resolve().parent.parent / "quy-trinh/skills/dung-video/scripts/vedit.py"
HINH, CHU, MAU, SAN, KEO = "01 Hình", "02 Chữ", "06 Màu", "07 Đã làm sẵn", "00 Kéo vào CapCut"
XML, XEM, BANG = "Mở file này.xml", "Xem thử.mp4", "Màu cho từng đoạn.csv"
AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class LoiXuat(Exception):
    pass


def ten_folder(phim: str, ban: str, phan_mem: str) -> str:
    def sach(x, n):
        return re.sub(r"\s+", " ", re.sub(r'[\\/:*?"<>|\x00-\x1f]', "", x))[:n].strip(" .")
    phim, ban = sach(phim, 40), sach(ban, 26 if len(ban) > 26 and phim not in ban else 60)
    return "_".join(x for x in ("" if phim and ban.startswith(phim) else phim, ban, phan_mem) if x)


def _loai(track: str, dong: dict) -> str:
    if track[0] == "V":
        chu = track != "V1" and ((dong.get("note") or "").startswith("CHU") or re.match(r"T\d+_", Path(dong["file"]).name))
        return CHU if chu else HINH
    return {"A1": "03 Tiếng thật", "A2": "04 Nhạc"}.get(track, "05 Hiệu ứng")


def _anh_mg(goc: Path, muc: str, thieu: list[str]) -> str:
    """Ảnh của đồ họa: đường dẫn trong kế hoạch tính từ Project/Docs, còn lúc xuất thì kế hoạch nằm ở folder tạm."""
    tep, thang, giay = muc.partition("#")
    p = (goc / unquote(tep)).resolve()
    if not p.is_file():
        thieu.append(p.name)
    return quote(p.as_posix(), safe="/:") + thang + giay


def _gom(du_an: Path, video: str) -> tuple[list[dict], dict[Path, str], list[str]]:
    """Các dòng kế hoạch với đường dẫn mới, {file nguồn: chỗ nằm trong folder}, tên các file không còn."""
    if not (plan := canh.plan_cua(du_an, video)):
        raise LoiXuat("Không rõ kế hoạch dựng của bản này nên chưa xuất được. Chọn bản mới nhất, hoặc nhờ AI dựng lại bản này")
    goc = du_an / canh.DOCS
    dong = [d for d in canh._doc(goc / plan) if d.get("track") and d.get("file")]
    if not any("V1" in d["track"].upper().split("+") for d in dong):
        raise LoiXuat("Kế hoạch dựng của bản này không đọc được")
    cho, co, thieu = {}, set(), []

    def dat(tep, folder):
        p = (goc / tep).resolve()
        if p in cho:
            return cho[p]
        if not p.is_file():
            thieu.append(p.name)
        ten, k = p.name, 2
        while ten.lower() in co:
            ten, k = f"{p.stem} ({k}){p.suffix}", k + 1
        co.add(ten.lower())
        cho[p] = f"{folder}/{ten}"
        return cho[p]
    for d in dong:  # chữ và lớp hiệu ứng không có file riêng; phụ đề đọc thẳng từ dự án, vì vào timeline nó đã thành hình
        if Path(d["file"]).name == Path(canh.TRONG).name and (d.get("chu") or d.get("fx")):
            d["file"] = d["moi"] = ""
            d["kieu"] = " ".join("anh:" + ",".join(_anh_mg(goc, a, thieu) for a in k[4:].split(",") if a) if k.startswith("anh:") else k for k in (d.get("kieu") or "").split(" "))
            if (d.get("chu") or "").startswith("@"):
                d["chu"] = "@" + str((goc / d["chu"][1:]).resolve())
                if not Path(d["chu"][1:]).is_file():
                    thieu.append(Path(d["chu"]).name)
    for loai in "VA":  # file có hình thì nằm ở folder hình, dù tiếng của nó cũng được dùng
        for d in dong:
            if d["file"] and (t := next((x for x in d["track"].upper().split("+") if x[0] == loai), None)):
                d.setdefault("moi", dat(d["file"], _loai(t, d)))
    for d in dong:
        if d.get("lut"):
            d["lut"] = dat(d["lut"], MAU)
    return [{**d, "file": d["moi"]} for d in dong], cho, list(dict.fromkeys(thieu))


def _noi(du_an: Path, dich: str | None) -> Path:
    if not dich:
        return du_an / "Export/Project"
    d = Path(dich)
    if not d.is_dir():
        raise LoiXuat(f"Không thấy folder {d}")
    d = d.resolve()
    if d.is_relative_to(du_an) and not d.is_relative_to(du_an / "Export"):
        raise LoiXuat("Không lưu vào giữa source của dự án được. Chọn folder khác")
    return d


def do(du_an: Path, video: str, dich: str | None = None) -> dict:
    du_an = Path(du_an).resolve()
    dong, cho, thieu = _gom(du_an, video)
    noi = _noi(du_an, dich)
    tong = sum(p.stat().st_size for p in [*cho, du_an / video] if p.is_file())
    trong = shutil.disk_usage(du_an if not dich else noi).free
    return {"so_file": len(cho) + 1, "dung_luong": tong, "trong": trong, "du_cho": tong * 1.1 < trong, "dich": str(noi),
            "thieu": thieu, "co_mau": any(d.get("lut") for d in dong)}


def _thong_so(phim: Path, dau: Path) -> tuple[str, str]:
    """fps của bản xem thử; khung hình theo clip đầu, trừ khi clip đầu khác tỷ lệ với phim."""
    def soi(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "default=nw=1", str(p)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=AN)
        d = dict(x.split("=", 1) for x in r.stdout.split() if "=" in x)
        try:
            w, h = int(d["width"]), int(d["height"])
            return (h, w, d["r_frame_rate"]) if int(d.get("rotation") or 0) % 180 else (w, h, d["r_frame_rate"])
        except (KeyError, ValueError):
            raise LoiXuat(f"Không đọc được {Path(p).name}") from None
    w, h, fps = soi(phim)
    a, b, _ = soi(dau)
    if abs(a / b - w / h) > .02:
        k = max(1, 1080 / min(w, h))
        a, b = round(w * k), round(h * k)
    return fps, f"{a // 2 * 2}x{b // 2 * 2}"


def _lenh(*a) -> list[str]:
    return [sys.executable, "-X", "utf8", str(VEDIT), *map(str, a)]


def _chay(lenh: list[str], huy, noi: Path | None = None) -> None:
    with tempfile.TemporaryFile() as ra:
        p = subprocess.Popen(lenh, cwd=noi, stdin=subprocess.DEVNULL, stdout=ra, stderr=subprocess.STDOUT, creationflags=AN)
        while p.poll() is None:
            if huy():  # tắt cả FFmpeg do lệnh này mở, nếu không file dở còn bị giữ
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=AN)
                p.wait()
                raise LoiXuat("Đã hủy, chưa tạo folder nào")
            time.sleep(.1)
        if p.returncode:
            ra.seek(0)
            cuoi = [x for x in ra.read().decode("utf-8", "replace").splitlines() if x.strip()][-3:]
            raise LoiXuat("Không dựng được timeline: " + " ".join(cuoi)[-400:])


def _bang_mau(tam: Path, dong: list[dict], da_nap: dict | None = None) -> None:
    """da_nap: chỉ có khi xuất cho DaVinci. Mỗi LUT: màu đã nằm trong timeline (kèm số Saturation phải gõ thêm), hoặc phải áp LUT bằng tay."""
    def viec(lut):
        if da_nap is None:
            return []
        no = (da_nap.get(lut) or {}).get("no")
        if no is None:
            return ["", "Áp LUT này bằng tay ở trang Color"]
        return [no, "Đã có màu trong timeline" + ("" if abs(no - 50) <= 1 else f". Gõ Saturation {no} ở trang Color")]
    with open(tam / MAU / BANG, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Track", "Đoạn", "File", "LUT", "Ghi chú", *([] if da_nap is None else ["Saturation", "Việc cần làm trong DaVinci"])])
        dem = {}
        for d in dong:
            for t in d["track"].upper().split("+"):
                dem[t] = dem.get(t, 0) + 1
                if t[0] == "V" and d.get("lut"):
                    w.writerow([t, dem[t], Path(d["file"]).name, Path(d["lut"]).name, d.get("note") or "", *viec(Path(d["lut"]).name)])


def xuat(du_an: Path, video: str, phan_mem: str, dich: str | None = None, ten: str = "", bao=lambda phan, viec: None, huy=lambda: False) -> Path:
    """Làm hết trong folder tạm, xong mới đặt tên thật. Trả về folder đã xuất."""
    if phan_mem not in PHAN_MEM:
        raise LoiXuat("Phần mềm này chưa được hỗ trợ")
    du_an = Path(du_an).resolve()
    dong, cho, thieu = _gom(du_an, video)
    if thieu:
        raise LoiXuat("Không còn thấy các file này: " + ", ".join(thieu[:8]) + ("..." if len(thieu) > 8 else ""))
    d = do(du_an, video, dich)
    if not d["du_cho"]:
        raise LoiXuat(f"Ổ đích không đủ chỗ: cần {d['dung_luong'] * 1.1 / 1e9:.1f} GB, còn {d['trong'] / 1e9:.1f} GB")
    fps, khung = _thong_so(du_an / video, next(p for p, c in cho.items() if c == next(x["file"] for x in dong if "V1" in x["track"].upper().split("+"))))
    noi = Path(d["dich"])
    noi.mkdir(parents=True, exist_ok=True)
    goc = ten_folder(ten or du_an.name, Path(video).stem, phan_mem)
    tam, xong, tong = noi / f"dang-xuat-{int(time.time() * 1000)}", 0, d["dung_luong"]

    def theo(n):
        nonlocal xong
        xong += n
        if huy():
            raise LoiXuat("Đã hủy, chưa tạo folder nào")
        bao(min(1, xong / (2 * tong or 1)), "chep")
    tam.mkdir()
    try:
        for p, c in [*cho.items(), (du_an / video, XEM)]:
            (tam / c).parent.mkdir(exist_ok=True)
            if luu._chep_file(p, tam / c, theo) != luu._bam(tam / c, theo):
                raise LoiXuat(f"Bản chép không khớp với bản gốc: {p.name}. Đã bỏ bản chép, bản gốc còn nguyên")
        plan = tam / "plan.csv"
        with open(plan, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, [k for k in dong[0] if k != "moi"], extrasaction="ignore")
            w.writeheader()
            w.writerows(dong)
        bao(1, "xuat")
        moi, k = noi / goc, 2
        while moi.exists():
            moi, k = noi / f"{goc} ({k})", k + 1
        if phan_mem == "CapCut":
            _chay(_lenh("layers", plan, tam / KEO, "--fps", fps, "--size", khung), huy, du_an / canh.DOCS)
        else:
            _chay(_lenh("build", plan, tam / XML, "--fps", fps, "--size", khung, "--name", goc, "--root", moi, "--home", tam, "--cho", phan_mem.lower(), "--tieng", tam / SAN), huy, du_an / canh.DOCS)  # chạy trong dự án để thấy phông chữ của nó
            for x in (".otio", ".bang.csv", *([".xml"] if phan_mem == "DaVinci" else [])):  # DaVinci đọc XML thì tiếng thành mono, nên có file .fcpxml riêng
                (tam / XML).with_suffix(x).unlink(missing_ok=True)
        mau, da_nap = (tam / XML).with_suffix(".mau.json"), None
        if mau.exists():
            da_nap = json.loads(mau.read_text("utf-8"))
            mau.unlink()
        if d["co_mau"]:
            _bang_mau(tam, dong, da_nap)
        plan.unlink()
        for x in (tam / SAN).glob("Anh_*.png"):  # ảnh đã nằm trong clip đồ họa
            x.unlink()
        shutil.rmtree(tam / "anh", ignore_errors=True)  # ảnh trong suốt vedit.py tự đặt cho chữ và lớp hiệu ứng
        for lan in range(20):  # phần mềm diệt virus có thể đang giữ file vừa chép
            try:
                tam.rename(moi)
                break
            except PermissionError:
                if lan == 19:
                    raise
                time.sleep(.25)
    except BaseException:
        for _ in range(8):  # FFmpeg vừa bị tắt có thể còn giữ file một lát
            shutil.rmtree(tam, ignore_errors=True)
            if not tam.exists():
                break
            time.sleep(.25)
        raise
    return moi
