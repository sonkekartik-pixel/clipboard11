# clipboard_manager/clipboard_monitor.py
import threading
import time
import pyperclip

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
                    self.callback(current)
            except Exception:
                pass
            time.sleep(0.5)

    def _on_clipboard_change(self, text):
        if text and text != self._last_text:
            self._last_text = text
            self.callback(text)