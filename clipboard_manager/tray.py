import os
from pystray import Icon, Menu, MenuItem
from PIL import Image


class TrayManager:
    def __init__(self, on_open, on_quit, on_clear):
        self.on_open = on_open
        self.on_quit = on_quit
        self.on_clear = on_clear

        # Create a simple tray menu
        self.menu = Menu(
            MenuItem("Open Dashboard", lambda _: on_open()),
            MenuItem("Clear History", lambda _: on_clear()),
            Menu.SEPARATOR,
            MenuItem("Quit", lambda _: on_quit())
        )

        # Create icon from a simple image (we'll create a basic clipboard icon)
        icon_path = os.path.join(os.path.dirname(__file__), "icon.ico")
        if os.path.exists(icon_path):
            self.icon = Icon("clipboard_history", Image.open(icon_path), "Clipboard History", self.menu)
        else:
            # Create a simple 32x32 icon programmatically
            img = Image.new('RGB', (32, 32), color=(74, 158, 255))  # accent blue
            self.icon = Icon("clipboard_history", img, "Clipboard History", self.menu)

    def run(self):
        """Start the tray icon - non-blocking"""
        self.icon.run_detached()

    def stop(self):
        """Stop the tray icon"""
        self.icon.stop()