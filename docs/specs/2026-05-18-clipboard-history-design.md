# Clipboard History Manager — Design Spec
**Date:** 2026-05-18
**Status:** Draft

## 1. Concept & Vision

A lightweight, local-first clipboard history manager for Windows. Runs silently in the system tray, captures every text copy, retains 30 days of history, and lets you recall anything with a quick search or dashboard. No cloud, no accounts — just your clipboard, always available.

## 2. Design Language

- **Aesthetic:** Minimal, functional, dark-mode friendly. Clean sans-serif, high contrast for readability.
- **Colors:** System native where possible. Dark mode by default (matches Windows 11 dark theme).
- **Typography:** Segoe UI (Windows system font) — clear, readable at small sizes.
- **No external branding** — purely utilitarian.

## 3. Layout & Structure

### System Tray
- App lives in the Windows system tray at all times
- Left-click: opens the main Dashboard window
- Right-click: context menu with options (Open Dashboard, Clear History, Settings, Quit)
- Tray icon indicates app is running (simple clipboard icon)

### Main Dashboard Window
- **Dimensions:** 500px wide × 600px tall (resizable)
- **Position:** Centered on screen on first open
- **Layout (top to bottom):**
  1. **Title bar** — "Clipboard History" with minimize/close buttons
  2. **Search bar** — full-width text input, placeholder "Search clipboard history..."
  3. **Entry list** — scrollable, grouped by date

### Dashboard Entry List Structure
Groups appear in descending chronological order:

```
Today
  • [12:34 PM] "Lorem ipsum dolor sit amet consec..."
  • [11:02 AM] "https://example.com/some/long/url..."
Yesterday
  • [09:15 PM] "git commit -m 'fix: resolve bug in..."
This Week
  • [Mon 03:22 PM] "SELECT * FROM users WHERE..."
Older
  • [May 12 02:10 PM] "export const config = {..."
```

- **Each entry** shows a timestamp + truncated text preview (~100 chars)
- **Hover:** subtle highlight
- **Click:** copies entry text back to clipboard, moves entry to top of Today's group
- **Scroll:** vertical scrollbar for long lists

### Quick Popup (Global Hotkey)
- **Hotkey:** `Ctrl+Shift+V`
- **Appearance:** Small floating window (400px × 350px), centered on screen
- **Behavior:**
  - Auto-focuses search bar on open
  - Escape key closes the window
  - Enter copies selected entry
  - Up/Down arrows navigate entries
  - Entry click or Enter copies and closes popup
- **No dashboard open required** — works from anywhere

## 4. Features & Interactions

### Clipboard Monitoring
- Background thread monitors Windows clipboard every 500ms
- Captures text only (ignores images, files)
- Deduplication: if copied text matches the most recent entry, don't create a duplicate
- Non-blocking: monitoring runs on a separate thread, never blocks the UI

### History Retention
- Entries older than 30 days are auto-deleted on app startup
- Retention period configurable (default: 30 days)
- Manual clear: right-click tray → "Clear History" deletes all entries

### Re-copy Behavior
- Clicking any entry:
  1. Copies that text back to the clipboard
  2. Updates `last_used_at` to now
  3. Moves entry to the top of the list (Today's group)
  4. Shows a brief toast notification: "Copied to clipboard"

### Auto-start
- On first launch, app prompts: "Start with Windows?"
- If yes, registers a Windows Registry entry at `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
- Toggle available in settings

### Search
- Real-time filtering as user types
- Searches entry text content (case-insensitive substring match)
- Results update instantly (no submit button needed)
- Empty search shows full history grouped by date
- "No results" message if search yields nothing

## 5. Component Inventory

### Tray Icon
- Simple clipboard icon
- States: running (normal), monitoring (slightly animated on new copy — optional)

### Search Bar
- Full-width, rounded corners, placeholder text
- Clear button (×) appears when text is entered
- Auto-focus when popup opens

### Entry Item
- **Default:** background transparent, text white/gray
- **Hover:** subtle background highlight (#2a2a2a)
- **Active/Selected (in popup):** highlighted background (#3a3a3a)
- Text truncated with ellipsis after ~100 chars
- Timestamp in muted color, text in primary color

### Context Menu (Tray Right-Click)
- Open Dashboard
- Settings → submenu or dialog
- Clear History
- Quit

## 6. Technical Approach

### Stack
- **Language:** Python 3.11+
- **GUI:** CustomTkinter (modern, dark-mode native look)
- **Database:** SQLite (single file at `%APPDATA%/ClipboardHistory/clipboard.db`)
- **Clipboard monitoring:** `pyperclip` or native Win32 API
- **Hotkey:** `keyboard` library
- **Packaging:** PyInstaller → single `.exe`

### Database Schema
```sql
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    copied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_used_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_copied_at ON entries(copied_at);
CREATE INDEX idx_last_used_at ON entries(last_used_at);
```

### File Structure
```
clipboard_manager/
├── main.py              # Entry point, app lifecycle
├── clipboard_monitor.py  # Background monitoring thread
├── database.py          # SQLite operations
├── ui/
│   ├── __init__.py
│   ├── dashboard.py     # Main dashboard window
│   └── popup.py         # Global hotkey popup window
├── tray.py              # System tray management
├── hotkey.py            # Global hotkey registration
└── config.py            # Settings, auto-start registry
```

### Startup Flow
1. App starts → initialize SQLite DB
2. Clean up entries older than 30 days
3. Start clipboard monitoring thread
4. Create system tray icon
5. Register global hotkey
6. Show dashboard window

### Settings Stored In
- Registry: auto-start preference
- SQLite: retention days setting (config table)
- No external config file needed
