import pytest
from clipboard_manager.clipboard_monitor import ClipboardMonitor

def test_monitor_starts_stopped():
    """Monitor is not running initially"""
    monitor = ClipboardMonitor(lambda text: None)
    assert monitor.is_running() == False

def test_start_sets_running_flag():
    """start() sets running to True"""
    monitor = ClipboardMonitor(lambda text: None)
    monitor.start()
    assert monitor.is_running() == True
    monitor.stop()

def test_callback_called_on_new_text():
    """Callback is invoked when new text is detected"""
    captured = []
    monitor = ClipboardMonitor(lambda text: captured.append(text))
    monitor.start()
    monitor._on_clipboard_change("hello world")
    assert "hello world" in captured
    monitor.stop()

def test_same_text_does_not_trigger_callback():
    """Identical consecutive text does not trigger callback"""
    captured = []
    monitor = ClipboardMonitor(lambda text: captured.append(text))
    monitor._on_clipboard_change("same text")
    monitor._on_clipboard_change("same text")  # Same - no trigger
    assert len(captured) == 1