@echo off
chcp 65001 >nul
echo ====================================
echo Cài đặt Windows Service
echo ====================================
echo.
echo CẦN QUYỀN ADMINISTRATOR!
echo.

:: Kiểm tra quyền Administrator
net session >nul 2>&1
if errorlevel 1 (
    echo LỖI: Script này cần quyền Administrator!
    echo Vui lòng chạy Command Prompt với quyền Administrator
    echo (Right-click -^> Run as administrator)
    pause
    exit /b 1
)

echo Đang cài đặt service...
python windows_service.py install
if errorlevel 1 (
    echo LỖI: Không thể cài đặt service!
    pause
    exit /b 1
)

echo.
echo Đang khởi động service...
python windows_service.py start
if errorlevel 1 (
    echo Cảnh báo: Không thể khởi động service tự động.
    echo Vui lòng khởi động thủ công từ Services Manager (services.msc)
)

echo.
echo ====================================
echo Service đã được cài đặt!
echo ====================================
echo.
echo Để quản lý service:
echo - Dừng: python windows_service.py stop
echo - Khởi động: python windows_service.py start
echo - Gỡ cài đặt: python windows_service.py remove
echo - Hoặc sử dụng Services Manager (services.msc)
echo.
pause

