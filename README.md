# Clipboard History Manager

A lightweight, local-first clipboard history manager for Windows.

## Features
- **Silent Operation:** Runs in the system tray.
- **Persistence:** Text clips are saved to a local SQLite database.
- **Searchable History:** Access 30 days of history via the Dashboard or a floating Popup.
- **Global Hotkey:** `Ctrl+Shift+V` opens the quick-access popup.
- **Favorites:** Star important clips to keep them forever.
- **Smart Retention:** Automatically deletes clips older than 30 days (except favorites), with warnings on Day 29 and 30.

## Installation & Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application:**
   ```bash
   python -m clipboard_manager.main
   ```

## Building for Distribution

To create a standalone `.exe` file:
1. Run `build.bat`.
2. Find the executable in the `dist/` folder.

## Development

- **Run Tests:**
  ```bash
  $env:PYTHONPATH="."; pytest
  ```
- **Project Structure:**
  - `clipboard_manager/`: Main package.
  - `clipboard_manager/ui/`: UI components (CustomTkinter).
  - `tests/`: Automated test suite.
