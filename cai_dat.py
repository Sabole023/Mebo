"""Cài Mebo cho máy này: python cai_dat.py"""
import os
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent
LOI_TAT = """
$s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Mebo.lnk'))
$s.TargetPath = $env:MEBO_PY; $s.Arguments = '"' + $env:MEBO_APP + '"'; $s.WorkingDirectory = $env:MEBO_GOC
$s.IconLocation = Join-Path $env:MEBO_GOC 'ui\mebo.ico'; $s.Save()
"""


def main() -> None:
    if os.name != "nt" or sys.version_info < (3, 11):
        sys.exit("Mebo cần Windows và Python 3.11 trở lên")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "--target", str(GOC / "thu-vien"), "-r", str(GOC / "requirements.txt")], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "opentimelineio", "otio-fcp-adapter", "pillow", "numpy"], check=True)
    if "--khong-loi-tat" in sys.argv:
        return
    subprocess.run(["powershell", "-NoProfile", "-Command", LOI_TAT], check=True, env={
        **os.environ, "MEBO_PY": str(Path(sys.executable).with_name("pythonw.exe")), "MEBO_APP": str(GOC / "mebo.pyw"), "MEBO_GOC": str(GOC)})
    print("Xong. Mở Mebo bằng biểu tượng trên màn hình, rồi vào Cài đặt để kiểm tra máy.")


if __name__ == "__main__":
    main()
