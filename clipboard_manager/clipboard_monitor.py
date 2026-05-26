# clipboard_manager/clipboard_monitor.py
import sys
import threading
import time
import pyperclip

if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

def get_active_window_info():
    """
    Returns (window_title, process_name) of the active window on Windows.
    Uses ctypes for zero external dependencies.
    """
    if sys.platform != "win32":
        return "Unknown", "Unknown"
    try:
        # Get handle to foreground window
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return "Unknown", "Unknown"
            
        # Get Window Title
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        buff = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
        window_title = buff.value or "Unknown"
        
        # Get Process ID
        pid = wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        
        # Get Process Executable Name
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        h_process = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        process_name = "Unknown"
        if h_process:
            size = wintypes.DWORD(260)
            buff_proc = ctypes.create_unicode_buffer(260)
            if ctypes.windll.kernel32.QueryFullProcessImageNameW(h_process, 0, buff_proc, ctypes.byref(size)):
                full_path = buff_proc.value
                process_name = full_path.replace("/", "\\").split("\\")[-1]
            ctypes.windll.kernel32.CloseHandle(h_process)
            
        return window_title, process_name
    except Exception:
        return "Unknown", "Unknown"

class ClipboardMonitor:
    def __init__(self, callback):
        self.callback = callback
        self._running = False
        self._thread = None
        self._last_text = ""

    def is_running(self):
        return self._running

    def start(self):
        if self._running:
            return
        self._running = True
        self._last_text = pyperclip.paste() or ""
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _monitor_loop(self):
        while self._running:
            try:
                current = pyperclip.paste() or ""
                if current and current != self._last_text:
                    self._last_text = current
                    title, app = get_active_window_info()
                    try:
                        self.callback(current, app, title)
                    except TypeError:
                        self.callback(current)
            except Exception:
                pass
            time.sleep(0.5)

    def _on_clipboard_change(self, text, source_app="Unknown", source_title="Unknown"):
        if text and text != self._last_text:
            self._last_text = text
            try:
                self.callback(text, source_app, source_title)
            except TypeError:
                self.callback(text)