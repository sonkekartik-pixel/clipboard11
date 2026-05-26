import pytest
import sys
from unittest.mock import MagicMock

# Mock customtkinter before importing dashboard
mock_ctk = MagicMock()
sys.modules["customtkinter"] = mock_ctk

def test_entry_to_dict():
    """Entry formatting for display"""
    from clipboard_manager.ui.dashboard import format_entry
    result = format_entry({
        'text': 'hello world',
        'copied_at': '2024-01-01 12:00:00',
        'last_used_at': '2024-01-01 12:00:00',
        'is_favorite': True
    })
    assert 'hello world' in result
    assert '★' in result