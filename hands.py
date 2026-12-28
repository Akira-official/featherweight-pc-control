"""Mouse, keyboard and frames. Windows for real use, X11 for testing."""
from __future__ import annotations

import os
import sys
import time

import numpy as np


class WindowsHands:
    system = "Windows 11"
    VK = {"enter": 13, "tab": 9, "esc": 27, "space": 32, "backspace": 8, "up": 38, "down": 40, "left": 37, "right": 39, "home": 36, "end": 35,
          "pageup": 33, "pagedown": 34, "win": 0x5B, "ctrl": 17, "shift": 16, "alt": 18, "f5": 0x74, "f6": 0x75, "/": 0xBF}
    EXTENDED = {33, 34, 35, 36, 37, 38, 39, 40, 0x5B}

    def __init__(self):
        import ctypes
        from ctypes import wintypes as w
        self.c, self.w = ctypes, w
        self.u, self.k = ctypes.WinDLL("user32"), ctypes.WinDLL("kernel32")
        ulong_ptr = ctypes.c_size_t

        class MOUSE(ctypes.Structure):
            _fields_ = [("dx", w.LONG), ("dy", w.LONG), ("data", w.DWORD), ("flags", w.DWORD), ("time", w.DWORD), ("extra", ulong_ptr)]

        class KEY(ctypes.Structure):
            _fields_ = [("vk", w.WORD), ("scan", w.WORD), ("flags", w.DWORD), ("time", w.DWORD), ("extra", ulong_ptr)]

        class U(ctypes.Union):
            _fields_ = [("mi", MOUSE), ("ki", KEY)]

        class INPUT(ctypes.Structure):
            _fields_ = [("type", w.DWORD), ("u", U)]
        self.MOUSE, self.KEY, self.U, self.INPUT = MOUSE, KEY, U, INPUT
        self.u.GetForegroundWindow.restype = w.HWND
        self.u.WindowFromPoint.argtypes, self.u.WindowFromPoint.restype = [w.POINT], w.HWND
        self.u.GetWindowTextW.argtypes = [w.HWND, w.LPWSTR, ctypes.c_int]
        self.u.GetWindowThreadProcessId.argtypes = [w.HWND, ctypes.POINTER(w.DWORD)]
        self.u.SendInput.argtypes = [w.UINT, ctypes.c_void_p, ctypes.c_int]
        self.k.OpenProcess.restype = w.HANDLE
        self.k.QueryFullProcessImageNameW.argtypes = [w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD)]
        self.k.CloseHandle.argtypes = [w.HANDLE]

    def _send(self, *items) -> None:
        arr = (self.INPUT * len(items))(*items)
        if self.u.SendInput(len(items), arr, self.c.sizeof(self.INPUT)) != len(items):
            raise OSError("Windows blocked the input")

    def _key(self, vk=0, scan=0, flags=0):
        return self.INPUT(1, self.U(ki=self.KEY(vk, scan, flags | (1 if vk in self.EXTENDED else 0), 0, 0)))

    def click(self, x: int, y: int) -> None:
        self.u.SetCursorPos(int(x), int(y))
        time.sleep(0.04)
        self._send(self.INPUT(0, self.U(mi=self.MOUSE(0, 0, 0, 2, 0, 0))))
        time.sleep(0.03)
        self._send(self.INPUT(0, self.U(mi=self.MOUSE(0, 0, 0, 4, 0, 0))))

    def scroll(self, by: int) -> None:
        self._send(self.INPUT(0, self.U(mi=self.MOUSE(0, 0, (by * 120) & 0xFFFFFFFF, 0x800, 0, 0))))

    def type(self, text: str) -> None:
        raw = text.replace("\n", " ").encode("utf-16-le")
        for i in range(0, len(raw), 2):
            code = int.from_bytes(raw[i:i + 2], "little")
            self._send(self._key(scan=code, flags=4), self._key(scan=code, flags=6))
            time.sleep(0.008)

    def press(self, keys: str) -> None:
        vks = [self.VK.get(k) or ord(k.upper()) for k in keys.split("+")]
        for v in vks:
            self._send(self._key(v))
        time.sleep(0.03)
        for v in reversed(vks):
            self._send(self._key(v, flags=2))

    def title(self) -> str:
        b = self.c.create_unicode_buffer(300)
        self.u.GetWindowTextW(self.u.GetForegroundWindow(), b, 300)
        return b.value

    def front_app(self) -> str:
        return self._app(self.u.GetForegroundWindow())

    def app_at(self, x: int, y: int) -> str:
        """The program whose window is under this pixel: it gets the click, whatever is in front."""
        return self._app(self.u.WindowFromPoint(self.w.POINT(int(x), int(y))))

    def _app(self, window) -> str:
        pid, size, b = self.w.DWORD(), self.w.DWORD(500), self.c.create_unicode_buffer(500)
        self.u.GetWindowThreadProcessId(window, self.c.byref(pid))
        h = self.k.OpenProcess(0x1000, False, pid.value)
        if not h:
            return ""
        ok = self.k.QueryFullProcessImageNameW(h, 0, b, self.c.byref(size))
        self.k.CloseHandle(h)
        return os.path.basename(b.value).lower() if ok else ""

    def stop_wanted(self) -> bool:
        p = self.w.POINT()
        self.u.GetCursorPos(self.c.byref(p))
        return bool(self.u.GetAsyncKeyState(27) & 0x8000) or (p.x <= 2 and p.y <= 2)


class X11Hands:
    system = "Linux"

    def __init__(self):
        from Xlib import X, XK, display
        from Xlib.ext import xtest
        self.X, self.XK, self.t, self.d = X, XK, xtest, display.Display()
        self.names = {"enter": "Return", "esc": "Escape", "backspace": "BackSpace", "tab": "Tab", "ctrl": "Control_L", "shift": "Shift_L",
                      "alt": "Alt_L", "space": "space", "/": "slash", "f5": "F5"}

    def click(self, x, y):
        self.t.fake_input(self.d, self.X.MotionNotify, x=int(x), y=int(y))
        for e in (self.X.ButtonPress, self.X.ButtonRelease):
            self.t.fake_input(self.d, e, 1)
        self.d.sync()

    def scroll(self, by):
        for _ in range(abs(by)):
            for e in (self.X.ButtonPress, self.X.ButtonRelease):
                self.t.fake_input(self.d, e, 4 if by > 0 else 5)
        self.d.sync()

    def press(self, keys):
        codes = [self.d.keysym_to_keycode(self.XK.string_to_keysym(self.names.get(k, k))) for k in keys.split("+")]
        for c in codes:
            self.t.fake_input(self.d, self.X.KeyPress, c)
        for c in reversed(codes):
            self.t.fake_input(self.d, self.X.KeyRelease, c)
        self.d.sync()

    def type(self, text):
        for ch in text:
            self.press("space" if ch == " " else ("shift+" + ch.lower()) if ch.isupper() else {".": "period", ":": "shift+semicolon"}.get(ch, ch))
            time.sleep(0.01)

    def title(self): return "practice browser"
    def front_app(self): return "chrome.exe"
    def app_at(self, x, y): return "chrome.exe"
    def stop_wanted(self): return False


def make():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)      # so that screen pixels and mouse pixels are the same
        import dxcam
        cam = dxcam.create(output_color="BGRA")
        return WindowsHands(), cam.grab
    import mss
    m = mss.mss()

    def grab():
        s = m.grab(m.monitors[0])
        return np.frombuffer(bytearray(s.bgra), np.uint8).reshape(s.height, s.width, 4)
    return X11Hands(), grab
