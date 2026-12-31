"""Kiem tra kho-tang-ap-dung.md truoc moi cong duyet.
Dung:  python Project/Docs/kiem_kho_tang.py G3 Project/Docs/kho-tang-ap-dung.md "<folder skill>/kho-tang"
Script chi kiem duoc viec ghi chep: du file, muc co that, co noi ap dung. Khong kiem duoc ap dung co hay khong."""
import re, sys, unicodedata
from pathlib import Path

CAN = {"G0": (1, 5), "G1": (3, 4), "G2": (1, 4, 10), "G3": (1, 3, 4, 5, 6, 8, 10), "G4": (2, 4, 7), "G5": (3, 4)}
HAI = {"G2": (9,), "G3": (9,)}  # them khi the loai trong brief.md co Hai
RECAP = {"G2": (11,), "G3": (11,)}  # them khi the loai la recap, tong ket

def chuan(s):
    s = unicodedata.normalize("NFC", s).lower()
    return " ".join(re.sub(r"[^\w]+", " ", s).split())

def the_loai(docs, mau):
    try: x = unicodedata.normalize("NFC", (Path(docs) / "brief.md").read_text(encoding="utf-8-sig"))
    except OSError: return False
    return bool(re.search(r"(?im)^[-*\s]*(?:thể loại|kiểu video)\b.*\b(?:" + mau + r")\b", x))

def main():
    for st in (sys.stdout, sys.stderr): st.reconfigure(encoding="utf-8")
    if len(sys.argv) != 4 or sys.argv[1].upper() not in CAN: sys.exit(__doc__)
    cong, so, kho = sys.argv[1].upper(), Path(sys.argv[2]), Path(sys.argv[3])
    if not kho.is_dir(): sys.exit(f"FAIL: khong thay folder kho tang {kho}")
    if not so.is_file(): sys.exit(f"FAIL: chua co {so}")
    loi, co = [], set()
    muc = {}
    for f in kho.glob("[0-9]*-*.md"):
        muc[int(f.name.split("-")[0])] = [chuan(a or b) for a, b in re.findall(r"^#{1,4} +(.+)$|^(?:[-*] +|\d+\. +)?\*\*(.+?)\*\*", f.read_text(encoding="utf-8"), re.M)]  # tieu de, hoac cum in dam dau dong
    for n, dong in enumerate(so.read_text(encoding="utf-8-sig").splitlines(), 1):
        o = [x.strip() for x in dong.strip().strip("|").split("|")]
        if not dong.strip().startswith("|") or o[0].upper() != cong: continue
        if len(o) < 4: loi.append(f"dong {n}: can 4 cot Cong | File | Muc | Ap dung o dau"); continue
        m = re.match(r"`?(\d+)", o[1])
        if not m or int(m[1]) not in muc: loi.append(f"dong {n}: khong co file kho tang '{o[1]}'"); continue
        k, ten = int(m[1]), chuan(o[2])
        if len(ten) < 4 or not any(ten in h for h in muc[k]): loi.append(f"dong {n}: file {k} khong co muc '{o[2]}'"); continue
        if len(o[3]) < 15: loi.append(f"dong {n}: ghi ro shot, moc giay hoac viec da lam, hoac ly do khong dung"); continue
        co.add(k)
    can = [k for k in CAN[cong] + (HAI.get(cong, ()) if the_loai(so.parent, "hài") else ()) + (RECAP.get(cong, ()) if the_loai(so.parent, "recap|tổng kết|highlights?") else ()) if k <= 8 or k in muc]  # kho tang rieng co the chua co file 9 tro di
    loi += [f"thieu dong cho file {k} (bat buoc o {cong})" for k in can if k not in co]
    print("\n".join("FAIL: " + x for x in loi) if loi else f"DAT: {cong} da ghi du file {', '.join(map(str, can))}")
    sys.exit(bool(loi))

if __name__ == "__main__": main()
