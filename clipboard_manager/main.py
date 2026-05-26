import os
import sys
import tkinter as tk
from clipboard_manager.database import Database
from clipboard_manager.clipboard_monitor import ClipboardMonitor
from clipboard_manager.tray import TrayManager
from clipboard_manager.hotkey import HotkeyManager
from clipboard_manager.notifications import NotificationManager
from clipboard_manager.ui.dashboard import DashboardWindow
from clipboard_manager.ui.popup import PopupWindow
from clipboard_manager import config
import pyperclip

def get_friendly_app_name(exe_name: str, window_title: str) -> str:
    if not exe_name or exe_name == "Unknown":
        return "Unknown"
    
    exe_lower = exe_name.lower()
    
    # Check for our own app first
    if "python" in exe_lower or "clipvault" in exe_lower or "main" in exe_lower:
        return "ClipVault"
        
    if "chrome" in exe_lower:
        return "Google Chrome"
    elif "code" in exe_lower:
        return "VS Code"
    elif "firefox" in exe_lower:
        return "Firefox"
    elif "msedge" in exe_lower:
        return "Microsoft Edge"
    elif "notepad" in exe_lower:
        return "Notepad"
    elif "explorer" in exe_lower:
        return "Windows Explorer"
    elif "word" in exe_lower:
        return "Microsoft Word"
    elif "excel" in exe_lower:
        return "Microsoft Excel"
    elif "powershell" in exe_lower:
        return "PowerShell"
    elif "cmd" in exe_lower:
        return "Command Prompt"
    elif "slack" in exe_lower:
        return "Slack"
    elif "notion" in exe_lower:
        return "Notion"
    elif "discord" in exe_lower:
        return "Discord"
    
    # Capitalize the exe name cleanly
    if exe_lower.endswith(".exe"):
        return exe_name[:-4].capitalize()
    return exe_name.capitalize()

class ClipboardApp:
    def __init__(self):
        self.app_data_dir = config.get_app_data_path()
        self.db_path = os.path.join(self.app_data_dir, "clipboard.db")
        self.db = Database(self.db_path)
        self.notifier = NotificationManager()
        
        # Setup UI
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.dashboard = DashboardWindow(self.db, self._on_copy)
        self.popup = PopupWindow(self.db, self._on_copy)
        
        # Setup Modules
        self.tray = TrayManager(on_open=self._show_dashboard, 
                                on_quit=self._on_quit, 
                                on_clear=self._on_clear)
        
        self.hotkey_manager = HotkeyManager()
        self.hotkey_manager.register("ctrl+shift+v", self._show_popup)
        
        self.monitor = ClipboardMonitor(self._on_clipboard_change)
        
        self._setup_autostart()
        self._perform_startup_cleanup()

    def _setup_autostart(self):
        # In a real build, we'd point to the .exe path
        if getattr(sys, 'frozen', False):
            exe_path = sys.executable
            if not config.is_autostart_enabled():
                config.enable_autostart(exe_path)

    def _on_clipboard_change(self, text, source_app="Unknown", source_title="Unknown"):
        friendly_app = get_friendly_app_name(source_app, source_title)
        self.db.insert_entry(text, friendly_app, source_title)

    def _on_copy(self, text):
        pyperclip.copy(text)
        self.notifier.show_toast("Copied!")

    def _show_dashboard(self):
        self.root.after(0, self._actual_show_dashboard)

    def _actual_show_dashboard(self):
        self.dashboard.refresh()
        self.dashboard.deiconify()
        self.dashboard.focus_force()

    def _show_popup(self):
        # We need to run this in a thread-safe way if called from hotkey
        self.root.after(0, self._actual_show_popup)

    def _actual_show_popup(self):
        self.popup.refresh()
        self.popup.deiconify()
        self.popup.focus_force()

    def _on_clear(self):
        self.root.after(0, self._actual_on_clear)

    def _actual_on_clear(self):
        self.db.cleanup_old_entries(0)
        self.dashboard.refresh()

    def _on_quit(self):
        self.monitor.stop()
        self.tray.stop()
        self.hotkey_manager.unregister_all()
        self.root.quit()
        sys.exit(0)

    def _perform_startup_cleanup(self):
        # 1. Permanent cleanup for > 30 days
        self.db.cleanup_old_entries(30)
        
        # 2. Check for entries hitting limits (Day 29 and Day 30)
        # Day 30 warning (29 days old)
        day30_count = self.db.count_expiring_entries(29)
        if day30_count > 0:
            self.notifier.show_delete_warning(day30_count, final=True)
        else:
            # Day 29 warning (28 days old)
            day29_count = self.db.count_expiring_entries(28)
            if day29_count > 0:
                self.notifier.show_delete_warning(day29_count, final=False)

    def run(self):
        self.monitor.start()
        self.tray.run()
        self.root.mainloop()

if __name__ == "__main__":
    if sys.platform != "win32":
        print("This application is designed for Windows.")
        sys.exit(1)
    
    app = ClipboardApp()
    app.run()
