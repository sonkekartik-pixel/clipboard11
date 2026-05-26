@echo off
echo Building Clipboard History Manager...

REM Ensure dependencies are installed
pip install -r requirements.txt --quiet

REM Run PyInstaller
pyinstaller --clean ^
            --onefile ^
            --noconsole ^
            --name "ClipboardHistory" ^
            --icon "clipboard_manager/icon.ico" ^
            --add-data "clipboard_manager/icon.ico;clipboard_manager" ^
            clipboard_manager/main.py

echo Build complete! Check the 'dist' folder.
pause
