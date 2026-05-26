# Clipboard History Manager - Project TODO List

## Current Status: 🚧 In Progress

### 🛠️ Infrastructure & Setup
- [x] Add `__init__.py` to `clipboard_manager/` to fix package imports.
- [x] Verify existing tests for `database`, `clipboard_monitor`, `config`, `hotkey`, `notifications`, and `tray`.
- [x] Fix `PYTHONPATH` issues in test environment.

### 🎨 UI Implementation (Phase 5)
- [x] **Dashboard Window** (`clipboard_manager/ui/dashboard.py`)
    - [x] Basic layout with search bar and scrollable list.
    - [x] Grouping entries by date (Today, Yesterday, etc.).
    - [x] Favorite toggle functionality.
    - [x] Copy-on-click functionality.
- [x] **Popup Window** (`clipboard_manager/ui/popup.py`)
    - [x] Centered floating window with search focus.
    - [x] Keyboard navigation (Up/Down/Enter/Escape).
    - [x] Quick copy behavior.

### 🔗 Integration (Phase 7)
- [x] **Main Entry Point** (`clipboard_manager/main.py`)
    - [x] Initialize all modules (DB, Monitor, Hotkey, Tray, Notifier).
    - [x] Coordinate window visibility (deiconify/withdraw).
    - [x] Implement startup cleanup (30-day auto-delete).
    - [x] Handle auto-start configuration.

### 📦 Build & Packaging (Phase 8)
- [x] **Icon Creation**
    - [x] Ensure `clipboard_manager/icon.ico` is valid.
- [x] **PyInstaller Setup**
    - [x] Create `requirements.txt`.
    - [x] Create `build.bat` for easy compilation.

### ✅ Verification & Refinement
- [x] Ensure all 15+ tests pass.
- [x] Implement Day 29/30 warning logic.
- [x] Enhance UI date grouping (Today, Yesterday, This Week, Older).
- [ ] Manual verification of the 30-day warning logic.
- [ ] Verify global hotkey (Ctrl+Shift+V) works across applications.
- [x] Check system tray integration and context menu.
- [x] Final UI polish (Dark mode consistency, typography).
- [x] Valid icon generation.
