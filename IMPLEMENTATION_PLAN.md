# Implementation Plan: Completing Clipboard History Manager

## 1. Package Fixes & Test Verification
**Objective:** Ensure the environment is stable and existing code is working as expected.

1.  **Create `clipboard_manager/__init__.py`**:
    *   Empty file to mark the directory as a Python package.
2.  **Verify Tests**:
    *   Run `set PYTHONPATH=. ; pytest` to verify existing modules.
    *   Fix any regressions or mock issues in existing tests.

## 2. Phase 5: UI Layer (CustomTkinter)
**Objective:** Build the user-facing components using `customtkinter`.

1.  **Implement `clipboard_manager/ui/dashboard.py`**:
    *   Follow the design spec for dimensions (500x600).
    *   Implement `refresh()` method to rebuild the list from the database.
    *   Implement date grouping logic.
2.  **Implement `clipboard_manager/ui/popup.py`**:
    *   Implement a simplified, "topmost" window.
    *   Bind keyboard events for rapid navigation.
3.  **Update `tests/test_ui.py`**:
    *   Ensure UI components can be initialized without crashing in a headless environment (mocking as needed).

## 3. Phase 7: Application Lifecycle & Integration
**Objective:** Wire all components together in a robust system tray application.

1.  **Implement `clipboard_manager/main.py`**:
    *   Class-based architecture (`ClipboardApp`).
    *   Connect `ClipboardMonitor` callback to `Database.insert_entry`.
    *   Connect `TrayManager` actions to UI window methods.
    *   Implement `_perform_startup_cleanup` to enforce the 30-day retention policy.
2.  **Logic for Deletion Warnings**:
    *   Implement the logic to check for entries hitting the 30-day limit.
    *   Trigger `NotificationManager.show_delete_warning`.

## 4. Phase 8: Finalization & Build
**Objective:** Package the application for distribution.

1.  **Icon Verification**:
    *   Confirm `icon.ico` is present and usable.
2.  **PyInstaller Configuration**:
    *   Generate a `.spec` file that includes the icon asset.
    *   Configure `--noconsole` and `--onefile`.
3.  **Build Script**:
    *   Provide `build.bat` for one-click compilation.

## 5. Final Quality Assurance
1.  **Full Test Suite Run**: All unit tests must pass.
2.  **Integration Smoke Test**: Run the app, copy text, verify it appears in history, test the hotkey, and test the tray menu.
