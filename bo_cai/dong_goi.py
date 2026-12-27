"""Gom app và một bản Python riêng thành folder sẵn sàng đóng gói: python bo_cai/dong_goi.py <folder ra>"""
import base64
import hashlib
import io
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
from cong_cu.kiem_repo import se_dua_len  # noqa: E402

PY = "3.13.17"
PY_SHA512 = "DmZ5KLtPGVc8bNiPZRM7LgeyQ6XHFvM1tWqma7nsb4IyglbSLDop4joCdqxcam14YhH+q1JIkK0eVmKRlsaynA=="
KHONG_KEM = (".github/", "tests/", "cong_cu/", "bo_cai/", ".git", "cai_dat.py")


def chon(ds: list[str]) -> list[str]:
    return [x for x in ds if not x.startswith(KHONG_KEM) and not Path(x).name.startswith("test_")]


def lay_python(ra: Path) -> None:
    with urllib.request.urlopen(f"https://api.nuget.org/v3-flatcontainer/python/{PY}/python.{PY}.nupkg", timeout=120) as r:
        goi = r.read()
    if base64.b64encode(hashlib.sha512(goi).digest()).decode() != PY_SHA512:
        sys.exit("Gói Python tải về không khớp mã kiểm tra")
    with zipfile.ZipFile(io.BytesIO(goi)) as z:
        for ten in z.namelist():
            if ten.startswith("tools/") and not ten.endswith("/") and not ten.startswith("tools/Lib/test/"):
                dich = ra / ten.removeprefix("tools/")
                dich.parent.mkdir(parents=True, exist_ok=True)
                dich.write_bytes(z.read(ten))


def main(ra: Path) -> None:
    if ra.exists():
        sys.exit(f"{ra} đã có, chọn folder khác")
    for ten in chon(se_dua_len(GOC)):
        (ra / ten).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(GOC / ten, ra / ten)
    lay_python(ra / "python")
    py = str(ra / "python/python.exe")
    subprocess.run([py, "-m", "ensurepip"], check=True)
    subprocess.run([py, "-m", "pip", "install", "--no-warn-script-location", "--only-binary", ":all:", "--no-binary", "proxy_tools",  # gói này chỉ có mã nguồn
                    "-r", str(GOC / "requirements.txt"),
                    "-r", str(GOC / "bo_cai/thu-vien.txt")], check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())