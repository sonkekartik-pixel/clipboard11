import pytest
from unittest.mock import MagicMock, patch
import sys

# We'll mock pystray entirely since it has native dependencies
with patch.dict('sys.modules', {'pystray': MagicMock(), 'PIL': MagicMock()}):
    from clipboard_manager.tray import TrayManager

def test_tray_creates_menu():
    """Tray initializes with context menu"""
    tm = TrayManager(on_open=lambda: None, on_quit=lambda: None, on_clear=lambda: None)
    assert tm.menu is not None