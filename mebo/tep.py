"""Ghi file không để lại bản dở khi máy tắt giữa chừng."""
import json
import os
import time
from pathlib import Path


def ghi_chu(p: Path, chu: str) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_name(p.name + ".tam")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(chu)
        f.flush()
        os.fsync(f.fileno())
    for lan in range(20):  # Windows từ chối khi có chỗ khác đang đọc file
        try:
            return os.replace(tam, p)
        except PermissionError:
            if lan == 19:
                raise
            time.sleep(0.02)


def ghi_json(p: Path, d) -> None:
    ghi_chu(p, json.dumps(d, ensure_ascii=False, indent=2))


def doc_json(p: Path, mac_dinh):
    for lan in range(20):  # đúng lúc file đang được thay bằng bản mới thì Windows từ chối
        try:
            return json.loads(Path(p).read_text(encoding="utf-8-sig"))
        except FileNotFoundError:
            return mac_dinh
        except PermissionError:
            if lan == 19:
                raise
            time.sleep(0.02)
