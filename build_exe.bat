@echo off
chcp 65001 >nul
echo ====================================
echo Tạo Executable Files
echo ====================================
echo.

echo Đang kiểm tra PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller chưa được cài đặt. Đang cài đặt...
    pip install pyinstaller
)

echo.
echo Đang tạo executable cho main.py...
pyinstaller --onefile --name=WorkflowAutomation --clean main.py
if errorlevel 1 (
    echo LỖI: Không thể tạo executable cho main.py!
    pause
    exit /b 1
)

echo.
echo Đang tạo executable cho scheduler.py...
pyinstaller --onefile --name=WorkflowScheduler --clean scheduler.py
if errorlevel 1 (
    echo LỖI: Không thể tạo executable cho scheduler.py!
    pause
    exit /b 1
)

echo.
echo Đang tạo executable cho Windows Service...
pyinstaller --onefile --name=WorkflowService --clean windows_service.py
if errorlevel 1 (
    echo LỖI: Không thể tạo executable cho Windows Service!
    pause
    exit /b 1
)

echo.
echo ====================================
echo Hoàn tất!
echo ====================================
echo.
echo Các file .exe đã được tạo trong thư mục dist/
echo.
echo Lưu ý: Copy các file sau vào cùng thư mục với .exe:
echo - config.json hoặc .env
echo - Thư mục reports/ và logs/ (sẽ tự tạo khi chạy)
echo.
pause

