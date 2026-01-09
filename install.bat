@echo off
chcp 65001 >nul
echo ====================================
echo Cài đặt Workflow Automation
echo ====================================
echo.

echo Đang kiểm tra Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo LỖI: Python chưa được cài đặt hoặc chưa có trong PATH!
    echo Vui lòng cài đặt Python từ https://www.python.org/downloads/
    pause
    exit /b 1
)

python --version
echo.

echo Đang cài đặt dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo LỖI: Không thể cài đặt dependencies!
    pause
    exit /b 1
)

echo.
echo Đang cài đặt pywin32...
python -m pip install pywin32
python -c "import sys; sys.path.append(sys.exec_prefix + '\\Scripts'); import pywin32_postinstall; pywin32_postinstall.install()" 2>nul
if errorlevel 1 (
    echo Cảnh báo: Không thể chạy pywin32_postinstall tự động.
    echo Vui lòng chạy thủ công: python Scripts\pywin32_postinstall.py -install
)

echo.
echo ====================================
echo Cài đặt hoàn tất!
echo ====================================
echo.
echo BƯỚC TIẾP THEO:
echo 1. Tạo file config.json hoặc .env với thông tin cấu hình
echo 2. Kiểm tra kết nối database và email
echo 3. Chạy thử: python main.py
echo.
pause

