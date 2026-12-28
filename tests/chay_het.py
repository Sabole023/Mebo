"""Chạy mọi bộ test song song: python -X utf8 tests/chay_het.py"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
SCRIPTS = GOC / "quy-trinh/skills/dung-video/scripts"


def chay(viec):
    ten, folder = viec
    r = subprocess.run([sys.executable, "-X", "utf8", "-W", "error::ResourceWarning", "-m", "unittest", ten], cwd=folder,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return ten, r.returncode, r.stderr


viec = [(f"tests.{p.stem}", GOC) for p in sorted((GOC / "tests").glob("test_*.py"))] + \
       [(p.stem, SCRIPTS) for p in sorted(SCRIPTS.glob("test_*.py"))]
hong = 0
with ThreadPoolExecutor(6) as ex:
    for ten, ma, loi in ex.map(chay, viec):
        hong += ma != 0
        print("HỎNG" if ma else "đạt ", ten, next((x for x in loi.splitlines() if x.startswith("Ran")), ""))
        if ma:
            print(loi[-5000:])
            if os.environ.get("GITHUB_ACTIONS"):  # hiện ngay ở trang kiểm, không phải mở nhật ký
                print(f"::error title={ten}::" + loi[-1500:].replace("%", "%25").replace("\r", "").replace("\n", "%0A"))
sys.exit(hong)
