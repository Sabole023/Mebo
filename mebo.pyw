"""Mở app Mebo."""
import ctypes
import sys
import threading
import time
from pathlib import Path

GOC = Path(__file__).resolve().parent
sys.path[:0] = [str(GOC), str(GOC / "thu-vien")]


def main() -> None:
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateMutexW.restype, k.CloseHandle.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
    cho = 40 if "--mo-lai" in sys.argv else 0  # vừa cập nhật xong: chờ cửa sổ cũ đóng hẳn
    while True:
        khoa = k.CreateMutexW(None, False, "BanDung-mot-cua-so")  # giữ tới khi app tắt
        if not (trung := ctypes.get_last_error() == 183) or not cho:
            break
        k.CloseHandle(khoa)
        cho -= 1
        time.sleep(.5)
    if trung:
        ctypes.windll.user32.MessageBoxW(None, "Mebo đang mở rồi.", "Mebo", 0x40)
        return

    import webview
    from webview.dom import DOMEventHandler

    from mebo import caidat, mayphat
    from mebo.api import Api

    caidat.them_duong(GOC)
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Sabole.Mebo")  # thanh tác vụ hiện biểu tượng Mebo, không phải Python
    api = Api(GOC / "caidat.json")
    url, dong = mayphat.mo(api, GOC / "ui")
    api.cua_so = w = webview.create_window("Mebo", url, width=1240, height=820, min_size=(820, 600), text_select=True, background_color="#0b0b0b")

    def tha(e):
        ds = [f.get("pywebviewFullPath") for f in e["dataTransfer"]["files"]]
        if ds := [x for x in ds if x]:
            api.bao("tha_file", ds)

    def san_sang():
        w.dom.document.events.drop += DOMEventHandler(tha, True, True)

    def dang_dong():
        if (api.dp.dang_chay or api.dang_chep or api.hang.ban()) and not api.dang_thoat:
            threading.Thread(target=api.bao, args=("hoi_dong",), daemon=True).start()
            return False

    w.events.loaded += san_sang
    w.events.closing += dang_dong
    webview.start(icon=str(GOC / "ui/mebo.ico"))
    dong()
    del khoa


main()
