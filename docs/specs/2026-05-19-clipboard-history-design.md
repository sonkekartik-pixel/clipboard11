# Clipboard History Manager — Design Spec
**Date:** 2026-05-19
**Status:** Approved

## 1. Concept & Vision

A lightweight, local-first clipboard history manager for Windows. Runs silently in the system tray from startup, captures every text copy, retains history for 30 days (with favorites protected), and lets you recall anything through a dashboard or global hotkey popup. No cloud, no accounts — just your clipboard, always persisted and searchable.

---

## 2. Design Language

- **Aesthetic:** Minimal, functional, dark-mode native. Clean sans-serif, high contrast for readability.
- **Colors:** Dark mode by default (matches Windows 11 dark theme). Background: #1a1a1a, Surface: #2a2a2a, Primary text: #e0e0e0, Muted text: #888888, Accent: #4a9eff.
- **Typography:** Segoe UI (Windows system font) — clear, readable at small sizes.
- **No external branding** — purely utilitarian.

---

## 3. Layout & Structure

### System Tray
- App lives in the Windows system tray at all times
- Left-click: opens the main Dashboard window
- Right-click: context menu (Open Dashboard, Clear History, Settings, Quit)
- Tray icon: simple clipboard icon

### Main Dashboard Window
- **Dimensions:** 500px wide × 600px tall (resizable)
- **Position:** Centered on screen on first open
- **Layout (top to bottom):**
  1. Title bar — "Clipboard History" with close button (minimize goes to tray)
  2. Search bar — full-width text input, placeholder "Search clipboard history..."
  3. Favorites section — starred items, always visible at top
  4. Entry list — scrollable, grouped by date

### Dashboard Entry List Structure
Groups appear in descending chronological order:

```
Favorites
  ★ [12:34 PM] "api_key_abc123..."
  ★ [11:02 AM] "https://example.com..."

Today
  • [03:45 PM] "Lorem ipsum dolor sit amet..."
  • [02:22 PM] "git commit -m 'fix: resolve..."
Yesterday
  • [09:15 PM] "SELECT * FROM users WHERE..."
This Week
  • [Mon 03:22 PM] "export const config = {..."
Older
  • [May 12 02:10 PM] "let x = 42; // comment..."
```

- Each entry shows a timestamp + truncated text preview (~100 chars)
- Hover: subtle highlight
- Click: copies entry back to clipboard + moves entry to top (Today's group)
- Scroll: vertical scrollbar for long lists

### Quick Popup (Global Hotkey: Ctrl+Shift+V)
- **Hotkey:** `Ctrl+Shift+V`
- **Appearance:** Floating window (400px × 350px), centered on screen
- **Layout:** Search bar at top, entry list below (same as dashboard)
- **Behavior:**
  - Auto-focuses search bar on open
  - Escape key closes the window
  - Enter copies selected entry
  - Up/Down arrows navigate entries
  - Entry click or Enter copies and closes popup
- Works from anywhere — no dashboard open required

### Entry Item States
- **Default:** background transparent
- **Hover:** subtle background highlight (#333333)
- **Selected (in popup):** highlighted background (#3a3a3a)
- **Text:** truncated with ellipsis after ~100 chars
- **Favorited:** star icon (★) prefix, slightly brighter text

### Toast Notifications
- Entry copied to clipboard: brief "Copied!" toast (1.5s auto-dismiss)
- 2nd-to-last-day warning (Day 29): system notification — "X clipboard entries will be deleted tomorrow"
- Last-day warning (Day 30): same notification style
- Day 30 persistent popup: "X entries will be deleted today. Click to review." — clicking opens the dashboard. Stays until user dismisses.

---

## 4. Features & Interactions

### Clipboard Monitoring
- Background thread monitors Windows clipboard every 500ms
- Captures text only (ignores images, files)
- Deduplication: if copied text matches any existing entry, don't create a duplicate — just move that entry to top-of-today with updated timestamp
- Non-blocking: monitoring runs on a separate thread, never blocks the UI

### History Retention (30-Day Auto-Delete)
- Entries older than 30 days are auto-deleted on app startup
- Favorites are exempt — never auto-deleted
- On Day 29 (2nd-to-last day):
  - Notification 1: shows when system is on
  - Notification 2: ~5–6 hours after the first (or next system boot if within that window)
- On Day 30 (last day):
  - Notification 3 when system is on
  - Persistent popup/toast that stays until dismissed — "X entries will be deleted today. Click to review."
  - Clicking the popup opens the dashboard to the affected entries

### Re-copy Behavior
Clicking any entry:
1. Copies that text back to the clipboard
2. Updates the entry's timestamp to now
3. Moves entry to the top of the list (Today's group)
4. Shows brief "Copied!" toast notification

### Favorites
- Click the star icon on any entry to favorite/unfavorite
- Favorites appear in a dedicated "Favorites" section at the top (always visible, across all views)
- Favorites are immune to auto-delete
- Only manual unfavorite or manual delete removes them

### Search
- Real-time filtering as user types
- Searches entry text content (case-insensitive substring match)
- Results show favorites and matches grouped by date
- Empty search shows full history
- "No results" message if search yields nothing

### Auto-Start
- App starts automatically with Windows from first install
- Silent background operation — tray icon only, no window on boot
- Toggle available in settings

### Right-Click Tray Menu
- Open Dashboard
- Clear History (with confirmation)
- Settings (auto-start toggle)
- Quit

---

## 5. Component Inventory

### Tray Icon
- Simple clipboard icon
- Indicates app is running

### Search Bar
- Full-width, rounded corners, placeholder text ("Search clipboard history...")
- Clear button (×) appears when text is entered
- Auto-focuses when popup opens

### Entry Item
- Timestamp (muted) + truncated text preview
- Star icon for favorite toggle
- Hover: highlight
- Click: copy to clipboard

### Toast Notification
- Brief "Copied!" on entry copy
- "X entries will be deleted tomorrow" (Day 29)
- "X entries will be deleted today" (Day 30)

### Persistent Popup (Day 30)
- Stays visible until user dismisses
- Click opens dashboard

### Context Menu (Tray)
- Open Dashboard
- Clear History
- Settings
- Quit

---

## 6. Technical Approach

### Stack
- **Language:** Python 3.11+
- **GUI:** CustomTkinter (modern, dark-mode native look)
- **Database:** SQLite (single file at `%APPDATA%/ClipboardHistory/clipboard.db`)
- **Clipboard monitoring:** pyperclip or native Win32 API
- **Hotkey:** `keyboard` library
- **Notifications:** `plyer` or native Windows toast
- **Packaging:** PyInstaller → single `.exe`

### Database Schema
```sql
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL UNIQUE,
    copied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_used_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_favorite BOOLEAN DEFAULT 0
);

CREATE INDEX idx_copied_at ON entries(copied_at);
CREATE INDEX idx_last_used_at ON entries(last_used_at);
CREATE INDEX idx_is_favorite ON entries(is_favorite);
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
├── notifications.py     # Toast + persistent popup
└── config.py            # Settings, auto-start registry
```

### Startup Flow
1. App starts → initialize SQLite DB
2. Clean up entries older than 30 days (except favorites)
3. Check for Day 29/30 warnings — trigger notifications if needed
4. Start clipboard monitoring thread
5. Create system tray icon
6. Register global hotkey (Ctrl+Shift+V)
7. Minimize to tray (no window shown)

### Deduplication Logic
When new text is copied:
1. Check if text already exists in DB
2. If exists: update `last_used_at` to now, move to top of list (update `copied_at`)
3. If new: insert with current timestamp

### Settings Stored In
- Windows Registry: auto-start preference
- SQLite: retention days setting, last-warning-timestamp per entry batch
- No external config file needed

---

## 7. Out of Scope (V1)

- Image/file clipboard support
- Clipboard entry editing
- Export/backup
- Multi-device sync
- Custom hotkey binding (uses Ctrl+Shift+V fixed)
- Custom retention period (fixed at 30 days)
