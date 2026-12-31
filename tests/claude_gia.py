"""Chương trình giả thay Claude Code trong test. Dạng sự kiện chép từ lượt chạy thật ngày 27/12/2026."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
gia = os.environ.get("GIA", "ok")
nhan = sys.stdin.buffer.read().decode("utf-8")
a = sys.argv[1:]
ss = a[a.index("--resume") + 1] if "--resume" in a else "phien-1"
with open("nhan.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"nhan": nhan, "phien": ss, "resume": "--resume" in a, **{k: a[a.index("--" + k) + 1] for k in ("model", "effort") if "--" + k in a}}, ensure_ascii=False) + "\n")


def ra(**d):
    print(json.dumps({**d, "session_id": ss}, ensure_ascii=False), flush=True)


def ket(**d):
    ra(type="result", **{"subtype": "success", "is_error": False, "permission_denials": [], "result": "Xong", **d})


if gia == "mat_phien" and "--resume" in a:  # chép từ claude 2.1.358, ngày 27/12/2026
    print("No conversation found with session ID: " + ss, file=sys.stderr)
    ra(type="result", subtype="error_during_execution", is_error=True, num_turns=0, total_cost_usd=0,
       errors=["No conversation found with session ID: " + ss], startup_failure_reason="resume_target_not_found")
    sys.exit(1)
if gia == "chua_dang_nhap":
    ket(is_error=True, api_error="no_credential", result="Not logged in · Please run /login")
    sys.exit(1)
ra(type="system", subtype="init")
if gia == "ngu_sau_tin":
    ra(type="assistant", message={"id": "m0", "usage": {"cache_creation_input_tokens": 60952, "output_tokens": 9}, "content": []})
    time.sleep(60)
if gia == "doi_model":
    ra(type="assistant", message={"id": "m9", "model": "claude-haiku-5-5", "content": []})
if gia == "rac":
    print("dong nay khong phai json", flush=True)
if gia == "het_han_muc":
    ra(type="rate_limit_event", rate_limit_info={"status": "rejected", "unifiedWindows": {"five_hour": {"utilization": 1.0, "resetsAt": 1798351200}}})
    ket(is_error=True, result="limit")
    sys.exit(1)
if gia == "ngu":
    con = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    Path("pid_con.txt").write_text(str(con.pid))
    time.sleep(60)
if gia == "mo_coi":  # thoát mà bỏ lại tiến trình con còn giữ đường ống
    con = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(25)"], stdout=sys.stdout, stderr=sys.stderr)
    Path("pid_con.txt").write_text(str(con.pid))
    ket()
    os._exit(0)
if gia == "ngu_ngan":
    time.sleep(1)
if gia == "sua_source":
    Path(os.environ["GIA_SOURCE"]).write_bytes(b"bi sua")
ra(type="rate_limit_event", rate_limit_info={"status": "allowed", "unifiedWindows": {"five_hour": {"utilization": 0.41, "resetsAt": 1798351200}}})
DUNG = {"input_tokens": 2, "cache_creation_input_tokens": 100, "cache_read_input_tokens": 50, "output_tokens": 7}
for _ in range(2):  # một tin nhiều khối thì Claude Code gửi nhiều sự kiện cùng id
    ra(type="assistant", message={"id": "m1", "usage": DUNG, "content": [{"type": "tool_use", "name": "Read", "input": {"file_path": "C:/a/brief.md"}}]})
cp = Path("Project/Docs/app/canh-phim.json")
if gia == "doi_canh" and cp.exists():
    d = json.loads(cp.read_text("utf-8"))
    cp.write_text(json.dumps({"canh": d["canh"][::-1]}), encoding="utf-8")
if gia == "hong_canh":
    cp.write_text("{hong", encoding="utf-8")
if "cổng G2" in nhan and not cp.exists():
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps({"canh": [{"id": "SC01", "ten": "Cầu", "giay": 5, "clip": ["Cảnh 1.mp4"]}, {"id": "SC02", "ten": "Chợ", "giay": 4}, {"id": "SC03", "ten": "Bà cười", "giay": 3}]}), encoding="utf-8")
if nhan.startswith("ĐỌC NHANH"):
    tam = re.findall(r"^(\S+/tam-\d+\.jpg) ", nhan, re.M)
    if tam:
        ra(type="assistant", message={"id": "m2", "usage": DUNG, "content": [{"type": "tool_use", "name": "Read", "input": {"file_path": str(Path(t).resolve())}} for t in tam]})
    ket(usage=DUNG, total_cost_usd=0.01, result="Mình không chắc" if gia == "nhanh_sai" else json.dumps({
        "the_loai": "Vlog", "cam_xuc": "Hoài niệm", "noi_dang": "TikTok", "thoi_luong": "1 phút", "font": [],
        "nhan_xet": {"tom": "Kịch bản rõ, hơi dài so với 1 phút", "tot": ["Mở đầu có hình đẹp"], "can_sua": ["Cảnh Chợ chưa nói quay gì, thêm một hành động"]},
        "chuan_bi": {"ty_le": {"chon": "9:16", "ly_do": "đăng TikTok"}, "phu_de": {"chon": "khong", "ly_do": "không có lời"}, "khoang_lang": {"chon": "khong", "ly_do": "không có lời"},
                     "may_quay": {"chon": "thuong", "ly_do": "màu đã đủ tươi"}, "nhac": {"chon": "de_xuat", "ly_do": "piano chậm"}},
        "canh": [{"ten": "Cầu", "can": "du", "clip": [1], "ly_do": "rõ", "hinh": [1], "y_do": "toàn cảnh thấp, nắng xiên"}, {"ten": "Chợ", "can": "thieu", "clip": [], "ly_do": "không có"}],
        "nhom": [{"ten": "Phố", "clip": [1]}]}, ensure_ascii=False))
    sys.exit(0)
if nhan.startswith("SOÁT PHIM"):
    ket(usage=DUNG, total_cost_usd=0.02, result=os.environ.get("GIA_SOAT", '{"loi": []}'))
    sys.exit(0)
if os.environ.get("GIA_PHIM") and "TRẢ LỜI NHANH" not in nhan and "BƯỚC NHẠC" not in nhan and re.search(r"cổng G[34]", nhan):
    sua, pv = "Một AI khác đã soát" in nhan, Path("Export/Preview")
    pv.mkdir(parents=True, exist_ok=True)
    if not (sua and os.environ.get("GIA_SUA") == "tu_choi"):
        n = len(list(pv.glob("*.mp4"))) + 1
        (pv / f"Edit_{n:03}.mp4").write_bytes(b"x")
        Path(f"Project/Docs/plan_Edit_{n:03}.csv").write_text(f"track,file,in,out\nV1,c{n}.mp4,0,1\n", encoding="utf-8")
    if sua:
        x = {"tu_choi": {"sua": False, "ly_do": "cố ý"}}.get(os.environ.get("GIA_SUA"), {"sua": True})
        Path("Project/Docs/app/soat/da-sua.json").write_text(json.dumps([{"id": i, **x} for i in range(1, 9)], ensure_ascii=False), encoding="utf-8")
        if os.environ.get("GIA_SUA") == "hong":
            ket(is_error=True, result="lỗi mạng")
            sys.exit(1)
        if os.environ.get("GIA_SUA") == "ngu":
            time.sleep(60)
if gia not in ("khong_ket_qua",) and "TRẢ LỜI NHANH" not in nhan:
    cong = re.findall(r"cổng (G\d)", nhan)[-1]
    Path("Project/Docs/app").mkdir(parents=True, exist_ok=True)
    if buoc := re.findall(r"BƯỚC NHẠC: (\w+)", nhan):
        n = Path("Project/Docs/nhac")
        n.mkdir(exist_ok=True)
        viet = lambda ten, d: (n / ten).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        viet("cam-xuc.json", {"dai": 60, "dinh": 40, "chuong": [], "doan": [{"tu": 0, "den": 60, "ten": "Mở", "cam_giac": "vui", "muc": 2}]})
        if buoc[-1] == "goi_y":
            viet("goi-y.json", {"bai": [{"ten": f"Bài {i}", "nguoi": "A", "link": f"https://vi-du.example/{i}"} for i in range(5 if gia == "it_bai" else 20)]})
        else:
            viet("phuong-an.json", {"phuong_an": [{"id": i, "ten": f"Êm {i}", "dat": [{"file": "Sound/Music/x.mp3", "vao": 0, "ra": 5, "luc": 0}]} for i in "abc"]})
            Path("Export/Preview/nhac").mkdir(parents=True, exist_ok=True)
            for i in "abc":
                Path(f"Export/Preview/nhac/{i}.mp4").write_bytes(b"x")
    Path("Project/Docs/app/cho-duyet.json").write_text(json.dumps({
        "cong": cong, "trang_thai": {"xong": "xong", "bao_loi": "loi"}.get(gia, "cho_duyet"), "tom_tat": f"Xong {cong}", "xem": [],
        "cau_hoi": [] if gia == "khong_hoi" else [{"id": "q1", "hoi": "Chọn?", "lua_chon": ["A", "B"], "de_xuat": 0, "ly_do": "vì"}],
    }, ensure_ascii=False), encoding="utf-8")
ket(usage=DUNG, total_cost_usd=0.7 if "--resume" not in a else 1.48)
