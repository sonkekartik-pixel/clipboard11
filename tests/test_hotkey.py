import pytest
from unittest.mock import MagicMock, patch
from clipboard_manager.hotkey import HotkeyManager

def test_register_unregister():
    """Can register and unregister a hotkey"""
    with patch('clipboard_manager.hotkey.keyboard') as mock_keyboard:
        manager = HotkeyManager()
        callback = MagicMock()
        manager.register("ctrl+shift+v", callback)
        assert "ctrl+shift+v" in manager._hotkeys
        manager.unregister_all()
        assert len(manager._hotkeys) == 0