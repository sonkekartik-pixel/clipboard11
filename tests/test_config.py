import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import patch
from clipboard_manager.config import get_app_data_path

def test_get_app_data_path_creates_and_returns_path():
    """get_app_data_path creates dir if needed and returns path"""
    with patch.dict('os.environ', {'APPDATA': '/tmp/test_clipboard'}):
        path = get_app_data_path()
        # Normalize for cross-platform path comparison
        expected = os.path.normpath('/tmp/test_clipboard/ClipboardHistory')
        assert os.path.normpath(path) == expected
        assert os.path.exists(path)