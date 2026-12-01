"""Antigravity Quick Quota (F9 Hotkey Macro).

Registers F9 via Win32 RegisterHotKey.
When Antigravity.exe is the active foreground window, sends:
Ctrl+/ -> Up -> Up -> Right to open the model quota popup.
Runs silently via pythonw.exe with zero external dependencies and no network/file I/O.
"""

import ctypes
from ctypes import wintypes
import os
import time

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WM_HOTKEY = 0x0312
MOD_NOREPEAT = 0x4000

VK_CONTROL = 0x11
VK_MENU = 0x12
VK_UP = 0x26
VK_RIGHT = 0x27
VK_F9 = 0x78
VK_OEM_2 = 0xBF  # '/' key

INPUT_KEYBOARD = 1
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002

PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
ERROR_ALREADY_EXISTS = 183

ULONG_PTR = ctypes.c_uint64 if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_uint32


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("_input",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("_input", _INPUT_UNION),
    ]


user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.GetMessageW.argtypes = [
    ctypes.POINTER(wintypes.MSG),
    wintypes.HWND,
    wintypes.UINT,
    wintypes.UINT,
]
user32.GetMessageW.restype = wintypes.BOOL
user32.RegisterHotKey.argtypes = [
    wintypes.HWND,
    ctypes.c_int,
    wintypes.UINT,
    wintypes.UINT,
]
user32.RegisterHotKey.restype = wintypes.BOOL
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.UnregisterHotKey.restype = wintypes.BOOL

kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD),
]
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL


def get_foreground_exe() -> str:
    """Return lowercase executable name of the foreground window, or ''."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return ""
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not pid.value:
        return ""
    hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not hproc:
        return ""
    try:
        buf_len = wintypes.DWORD(512)
        buf = ctypes.create_unicode_buffer(buf_len.value)
        if kernel32.QueryFullProcessImageNameW(hproc, 0, buf, ctypes.byref(buf_len)):
            return os.path.basename(buf.value).lower()
    finally:
        kernel32.CloseHandle(hproc)
    return ""


def _send_key_event(vk: int, flags: int = 0) -> None:
    scan = user32.MapVirtualKeyW(vk, 0)
    inp = INPUT(
        type=INPUT_KEYBOARD,
        ki=KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0),
    )
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def tap_key(vk: int, extended: bool = False) -> None:
    base_flag = KEYEVENTF_EXTENDEDKEY if extended else 0
    _send_key_event(vk, base_flag)
    time.sleep(0.03)
    _send_key_event(vk, base_flag | KEYEVENTF_KEYUP)


def send_combo(mod_vk: int, key_vk: int) -> None:
    _send_key_event(mod_vk, 0)
    time.sleep(0.03)
    _send_key_event(key_vk, 0)
    time.sleep(0.03)
    _send_key_event(key_vk, KEYEVENTF_KEYUP)
    time.sleep(0.03)
    _send_key_event(mod_vk, KEYEVENTF_KEYUP)


def send_quota_sequence() -> None:
    """Release modifiers, then send Ctrl+/ -> Up -> Up -> Right."""
    _send_key_event(VK_MENU, KEYEVENTF_KEYUP)
    _send_key_event(VK_CONTROL, KEYEVENTF_KEYUP)
    time.sleep(0.08)
    send_combo(VK_CONTROL, VK_OEM_2)
    time.sleep(0.25)
    tap_key(VK_UP, extended=True)
    time.sleep(0.08)
    tap_key(VK_UP, extended=True)
    time.sleep(0.08)
    tap_key(VK_RIGHT, extended=True)


def main() -> None:
    mutex = kernel32.CreateMutexW(None, False, "Local\\AGYQuickQuotaF9Mutex")
    if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        return

    ok_f9 = user32.RegisterHotKey(None, 1, MOD_NOREPEAT, VK_F9)
    if not ok_f9:
        return

    msg = wintypes.MSG()
    try:
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                if get_foreground_exe() == "antigravity.exe":
                    send_quota_sequence()
    finally:
        user32.UnregisterHotKey(None, 1)
        if mutex:
            kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    main()
