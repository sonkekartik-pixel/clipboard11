import pytest
from unittest.mock import MagicMock, patch
from clipboard_manager.notifications import NotificationManager

@patch('clipboard_manager.notifications.notification.notify')
def test_show_toast(mock_notify):
    """Shows brief toast with message"""
    nm = NotificationManager()
    nm.show_toast("Copied!")
    mock_notify.assert_called_once()
    call_kwargs = mock_notify.call_args[1]
    assert "Copied" in call_kwargs.get('message', '')

@patch('clipboard_manager.notifications.notification.notify')
def test_show_delete_warning(mock_notify):
    """Shows warning about impending deletion"""
    nm = NotificationManager()
    nm.show_delete_warning(5)
    mock_notify.assert_called()

@patch('clipboard_manager.notifications.notification.notify')
def test_show_delete_warning_final(mock_notify):
    """Shows final day warning with different message"""
    nm = NotificationManager()
    nm.show_delete_warning(3, final=True)
    mock_notify.assert_called()
    # final=True should include "today" in message
    args, kwargs = mock_notify.call_args
    # The Notification class is instantiated, check via .notify() call