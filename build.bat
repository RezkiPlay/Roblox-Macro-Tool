@echo off
title Roblox Macro Tool — Build Script
color 0B

echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║     ROBLOX MACRO TOOL v5.0 — BUILD SCRIPT       ║
echo  ║           by rezkiplay                           ║
echo  ╚══════════════════════════════════════════════════╝
echo.

:: ── Check Python ──────────────────────────────────────
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  [ERROR] Python tidak ditemukan!
    echo  Download Python di: https://www.python.org/downloads/
    echo  Pastikan centang "Add Python to PATH" saat install.
    pause
    exit /b 1
)
echo  [OK] Python ditemukan
python --version

:: ── Install / upgrade dependencies ───────────────────
echo.
echo  [*] Menginstall dependencies...
echo.

pip install --upgrade pyinstaller pyautogui keyboard pynput requests
if %errorlevel% neq 0 (
    echo  [ERROR] Gagal install dependencies!
    pause
    exit /b 1
)
echo.
echo  [OK] Semua dependencies terinstall

:: ── Bersihkan build lama ──────────────────────────────
echo.
echo  [*] Membersihkan build lama...
if exist "build" rmdir /s /q "build"
if exist "dist"  rmdir /s /q "dist"
echo  [OK] Folder build lama dihapus

:: ── Build dengan PyInstaller ──────────────────────────
echo.
echo  [*] Membangun executable... (ini bisa 1-3 menit)
echo.

pyinstaller roblox_macro_tool.spec --clean --noconfirm

if %errorlevel% neq 0 (
    echo.
    echo  [ERROR] Build gagal! Coba jalankan manual:
    echo  pyinstaller --onefile --noconsole --name RobloxMacroTool roblox_macro_tool.py
    pause
    exit /b 1
)

:: ── Salin file pendukung ke dist ──────────────────────
echo.
echo  [*] Menyalin file ke folder dist...
if exist "macro_settings.json"  copy "macro_settings.json"  "dist\macro_settings.json"  >nul
if exist "macro.json"           copy "macro.json"           "dist\macro.json"           >nul

:: ── Selesai ───────────────────────────────────────────
echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║               BUILD BERHASIL!                    ║
echo  ╠══════════════════════════════════════════════════╣
echo  ║  File: dist\RobloxMacroTool.exe                  ║
echo  ║                                                  ║
echo  ║  CATATAN:                                        ║
echo  ║  - Jalankan RobloxMacroTool.exe sebagai admin    ║
echo  ║  - macro_settings.json dan macro.json tersimpan  ║
echo  ║    di folder yang sama dengan .exe               ║
echo  ╚══════════════════════════════════════════════════╝
echo.

explorer dist
pause
