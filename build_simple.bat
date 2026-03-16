@echo off
title Quick Build — Roblox Macro Tool
color 0A

echo.
echo  [*] Installing dependencies...
pip install pyinstaller pyautogui keyboard pynput requests

echo.
echo  [*] Building exe (one-file mode)...
echo.

pyinstaller --onefile --noconsole ^
    --name "RobloxMacroTool" ^
    --hidden-import "pynput.keyboard._win32" ^
    --hidden-import "pynput.mouse._win32" ^
    --hidden-import "pynput._util.win32" ^
    --hidden-import "pynput._util" ^
    roblox_macro_tool.py

echo.
if exist "dist\RobloxMacroTool.exe" (
    echo  [OK] Build berhasil! File ada di: dist\RobloxMacroTool.exe
    explorer dist
) else (
    echo  [ERROR] Build gagal. Cek output di atas.
)
pause
