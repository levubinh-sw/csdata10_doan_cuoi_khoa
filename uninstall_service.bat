@echo off
chcp 65001 >nul
echo ====================================
echo Gỡ cài đặt Windows Service
echo ====================================
echo.
echo CẦN QUYỀN ADMINISTRATOR!
echo.

:: Kiểm tra quyền Administrator
net session >nul 2>&1
if errorlevel 1 (
    echo LỖI: Script này cần quyền Administrator!
    echo Vui lòng chạy Command Prompt với quyền Administrator
    pause
    exit /b 1
)

echo Đang dừng service...
python windows_service.py stop

echo.
echo Đang gỡ cài đặt service...
python windows_service.py remove
if errorlevel 1 (
    echo LỖI: Không thể gỡ cài đặt service!
    pause
    exit /b 1
)

echo.
echo ====================================
echo Service đã được gỡ cài đặt!
echo ====================================
pause

