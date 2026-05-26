# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A lightweight, local-first clipboard history manager for Windows. Runs silently in the system tray, captures text copies, retains 30-day history (favorites protected), and provides recall via dashboard or global hotkey popup (Ctrl+Shift+V).

## Commands

```powershell
# Run tests
python -m pytest

# Run a single test file
python -m pytest tests/test_database.py

# Run a specific test
python -m pytest tests/test_database.py::test_insert_entry -v
```

## Architecture

```
clipboard_manager/
├── main.py              # Entry point — app lifecycle, wires all components
├── database.py          # SQLite: insert, search, favorites, auto-cleanup (30-day)
├── clipboard_monitor.py # Background thread polling pyperclip every 500ms
├── tray.py              # pystray system tray icon with context menu
├── hotkey.py            # keyboard library global hotkey registration
├── notifications.py     # plyer toast notifications (copied, delete warnings)
├── config.py            # Windows registry auto-start + APPDATA path
└── ui/                  # CustomTkinter UI package (dashboard, popup pending)
```

### Startup Flow
1. `main.py` initializes SQLite DB → runs `cleanup_old_entries(30)`
2. Starts `ClipboardMonitor` background thread
3. Creates `TrayManager` system tray icon
4. Registers `HotkeyManager` for Ctrl+Shift+V
5. Minimizes to tray (no window shown until user interaction)

### Deduplication
When clipboard text already exists in DB, `insert_entry` updates `last_used_at`/`copied_at` rather than creating a duplicate. Same ID is returned.

### Dependencies
pyperclip (clipboard), keyboard (hotkeys), pystray (tray), plyer (notifications), CustomTkinter (UI), pyinstaller (exe packaging)

### File Locations
- Database: `%APPDATA%/ClipboardHistory/clipboard.db`
- App data: `%APPDATA%/ClipboardHistory/`
- Auto-start: `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run` (key: `ClipboardHistory`)