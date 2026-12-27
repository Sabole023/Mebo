"""Nhóm tiến trình của Windows: app tắt kiểu gì thì Claude chạy ngầm cũng tắt theo."""
import ctypes
from ctypes import wintypes as w

_k = ctypes.WinDLL("kernel32", use_last_error=True)
_k.CreateJobObjectW.restype = w.HANDLE
_k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
_k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
_k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
_k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
_k.CloseHandle.argtypes = [w.HANDLE]


class _CoBan(ctypes.Structure):
    _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", w.DWORD), ("c", ctypes.c_size_t),
                ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]


class _MoRong(ctypes.Structure):
    _fields_ = [("co_ban", _CoBan), ("io", ctypes.c_uint64 * 6), ("i", ctypes.c_size_t), ("j", ctypes.c_size_t),
                ("k", ctypes.c_size_t), ("l", ctypes.c_size_t)]


def _tao():
    h = _k.CreateJobObjectW(None, None)
    i = _MoRong()
    i.co_ban.LimitFlags = 0x2000  # KILL_ON_JOB_CLOSE
    if not h or not _k.SetInformationJobObject(h, 9, ctypes.byref(i), ctypes.sizeof(i)):
        raise ctypes.WinError(ctypes.get_last_error())
    return h


def ganh(p) -> int:
    """Cho tiến trình và mọi con cháu của nó vào một nhóm riêng. Windows tự tắt nhóm khi app tắt."""
    h = _tao()
    if not _k.AssignProcessToJobObject(h, int(p._handle)) and p.poll() is None:
        loi = ctypes.WinError(ctypes.get_last_error())
        _k.CloseHandle(h)
        raise loi
    return h


def tat(h: int) -> None:
    _k.TerminateJobObject(h, 1)


def dong(h: int) -> None:
    _k.CloseHandle(h)  # còn tiến trình nào sót lại thì cũng tắt theo
