# Hướng dẫn Biên dịch và Triển khai trên Windows

Hướng dẫn chi tiết để biên dịch và triển khai dự án Workflow Automation trên Windows.

## Mục lục

1. [Yêu cầu hệ thống](#yêu-cầu-hệ-thống)
2. [Cài đặt môi trường](#cài-đặt-môi-trường)
3. [Cấu hình dự án](#cấu-hình-dự-án)
4. [Các phương thức triển khai](#các-phương-thức-triển-khai)
5. [Tạo Executable (Tùy chọn)](#tạo-executable-tùy-chọn)
6. [Troubleshooting](#troubleshooting)

## Yêu cầu hệ thống

- **Windows 7/8/10/11** hoặc **Windows Server**
- **Python 3.8+** (khuyến nghị Python 3.10 hoặc 3.11)
- **Microsoft ODBC Driver 17 for SQL Server** hoặc phiên bản mới hơn
- **Quyền Administrator** (nếu muốn cài đặt Windows Service)

## Cài đặt môi trường

### Bước 1: Cài đặt Python

1. Tải Python từ [python.org](https://www.python.org/downloads/)
2. Chạy installer, **quan trọng**: tick vào "Add Python to PATH"
3. Kiểm tra cài đặt:
   ```cmd
   python --version
   pip --version
   ```

### Bước 2: Cài đặt ODBC Driver cho SQL Server

1. Tải từ: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
2. Chọn phiên bản phù hợp (x64 cho Windows 64-bit)
3. Cài đặt driver
4. Kiểm tra driver đã cài đặt:
   ```cmd
   odbcinst -q -d
   ```
   Sẽ hiển thị danh sách driver, tìm "ODBC Driver 17 for SQL Server"

### Bước 3: Cài đặt Python Dependencies

Mở Command Prompt hoặc PowerShell tại thư mục dự án:

```cmd
cd E:\Master\Documents\CS_Data_10\doancuoikhoa
pip install -r requirements.txt
```

Nếu gặp lỗi với `pywin32`, thử:
```cmd
pip install pywin32
python Scripts/pywin32_postinstall.py -install
```

## Cấu hình dự án

### Tạo file cấu hình

**Cách 1: Sử dụng file config.json** (Khuyến nghị)

Tạo file `config.json` trong thư mục gốc:

```json
{
  "database": {
    "server": "localhost\\SQLEXPRESS",
    "database": "YourDatabase",
    "driver": "ODBC Driver 17 for SQL Server",
    "trusted_connection": true,
    "username": "",
    "password": ""
  },
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your_email@gmail.com",
    "sender_password": "your_app_password",
    "manager_email": "manager@company.com",
    "use_tls": true
  },
  "workflow": {
    "min_workload": 80,
    "report_output_path": "./reports",
    "log_path": "./logs"
  }
}
```

**Cách 2: Sử dụng file .env**

Tạo file `.env` trong thư mục gốc:

```env
DB_SERVER=localhost\SQLEXPRESS
DB_NAME=YourDatabase
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED_CONNECTION=true

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
MANAGER_EMAIL=manager@company.com
USE_TLS=true

MIN_WORKLOAD=80
REPORT_OUTPUT_PATH=./reports
LOG_PATH=./logs
SCHEDULE_TIME=01:00
```

### Tùy chỉnh SQL Query

Mở file `database.py` và sửa method `get_employee_workload()` để phù hợp với cấu trúc database của bạn.

## Các phương thức triển khai

### Phương thức 1: Chạy thủ công một lần

Sử dụng khi muốn test hoặc chạy thủ công:

```cmd
python main.py
```

### Phương thức 2: Chạy với Scheduler (Background Process)

Chạy script scheduler, nó sẽ chạy liên tục và tự động thực thi workflow vào Chủ nhật lúc 01:00:

```cmd
python scheduler.py
```

**Lưu ý**: Cần giữ cửa sổ Command Prompt mở. Nếu đóng cửa sổ, scheduler sẽ dừng.

### Phương thức 3: Windows Service (Khuyến nghị cho Production)

Cài đặt như Windows Service để chạy tự động khi Windows khởi động:

#### 3.1. Cài đặt Service (Chạy với quyền Administrator)

Mở Command Prompt hoặc PowerShell **với quyền Administrator**:

```cmd
cd E:\Master\Documents\CS_Data_10\doancuoikhoa
python windows_service.py install
```

#### 3.2. Khởi động Service

```cmd
python windows_service.py start
```

Hoặc sử dụng Services Manager:
- Nhấn `Win + R`, gõ `services.msc`
- Tìm "Workflow Automation Service"
- Click chuột phải → Start

#### 3.3. Kiểm tra Service

```cmd
python windows_service.py debug
```

Hoặc kiểm tra trong Services Manager.

#### 3.4. Dừng Service

```cmd
python windows_service.py stop
```

#### 3.5. Gỡ cài đặt Service

```cmd
python windows_service.py remove
```

### Phương thức 4: Windows Task Scheduler

Sử dụng Windows Task Scheduler để chạy vào Chủ nhật lúc 01:00:

1. Mở **Task Scheduler** (`Win + R` → `taskschd.msc`)
2. Click **Create Basic Task**
3. Đặt tên: "Workflow Automation"
4. Trigger: **Weekly** → Chọn **Sunday** → Thời gian: **01:00**
5. Action: **Start a program**
   - Program: `python.exe`
   - Arguments: `E:\Master\Documents\CS_Data_10\doancuoikhoa\main.py`
   - Start in: `E:\Master\Documents\CS_Data_10\doancuoikhoa`
6. Hoàn tất

## Tạo Executable (Tùy chọn)

Nếu muốn tạo file `.exe` để chạy không cần Python:

### Bước 1: Cài đặt PyInstaller

```cmd
pip install pyinstaller
```

### Bước 2: Tạo Executable

**Tạo exe cho main.py (chạy một lần):**

```cmd
pyinstaller --onefile --name=WorkflowAutomation --icon=NONE main.py
```

**Tạo exe cho scheduler.py (chạy liên tục):**

```cmd
pyinstaller --onefile --name=WorkflowScheduler --icon=NONE scheduler.py
```

**Tạo exe cho Windows Service:**

```cmd
pyinstaller --onefile --name=WorkflowService --icon=NONE windows_service.py
```

### Bước 3: File exe sẽ được tạo trong thư mục `dist/`

Copy các file sau vào cùng thư mục với file `.exe`:
- `config.json` hoặc `.env`
- Thư mục `reports/` và `logs/` (sẽ tự tạo khi chạy)

### Bước 4: Chạy exe

```cmd
cd dist
WorkflowAutomation.exe
```

## Script hỗ trợ triển khai

### install.bat - Script cài đặt tự động

```batch
@echo off
echo ====================================
echo Cai dat Workflow Automation
echo ====================================
echo.

echo Dang kiem tra Python...
python --version
if errorlevel 1 (
    echo LOI: Python chua duoc cai dat hoac chua co trong PATH!
    pause
    exit /b 1
)

echo.
echo Dang cai dat dependencies...
pip install -r requirements.txt

echo.
echo Dang cai dat pywin32...
python Scripts\pywin32_postinstall.py -install

echo.
echo ====================================
echo Cai dat hoan tat!
echo ====================================
echo.
echo Vui long tao file config.json hoac .env truoc khi chay.
echo.
pause
```

### run_once.bat - Chạy workflow một lần

```batch
@echo off
echo Dang chay workflow...
python main.py
pause
```

### install_service.bat - Cài đặt Windows Service

```batch
@echo off
echo ====================================
echo Cai dat Windows Service
echo ====================================
echo.
echo CAN QUYEN ADMINISTRATOR!
echo.

python windows_service.py install
if errorlevel 1 (
    echo LOI: Khong the cai dat service. Vui long chay voi quyen Administrator!
    pause
    exit /b 1
)

echo.
echo Dang khoi dong service...
python windows_service.py start

echo.
echo ====================================
echo Service da duoc cai dat va khoi dong!
echo ====================================
pause
```

## Troubleshooting

### Lỗi: "pyodbc.InterfaceError: [Microsoft][ODBC Driver Manager] Data source name not found"

**Nguyên nhân**: ODBC Driver chưa được cài đặt hoặc tên driver không đúng.

**Giải pháp**:
1. Kiểm tra driver đã cài: `odbcinst -q -d`
2. Sửa tên driver trong `config.json` cho đúng với tên hiển thị

### Lỗi: "ModuleNotFoundError: No module named 'xxx'"

**Nguyên nhân**: Package chưa được cài đặt.

**Giải pháp**:
```cmd
pip install -r requirements.txt
```

### Lỗi: "Access is denied" khi cài đặt Service

**Nguyên nhân**: Không có quyền Administrator.

**Giải pháp**: Chạy Command Prompt với quyền Administrator (Right-click → Run as administrator)

### Lỗi: "Service không chạy được"

**Nguyên nhân**: Có thể do lỗi trong code hoặc thiếu file cấu hình.

**Giải pháp**:
1. Kiểm tra log trong `./logs/service.log`
2. Chạy thử `python main.py` để kiểm tra lỗi
3. Đảm bảo file `config.json` hoặc `.env` đã được tạo

### Lỗi: "SMTP Authentication failed"

**Nguyên nhân**: Thông tin đăng nhập email không đúng.

**Giải pháp**:
- Với Gmail: Sử dụng App Password thay vì mật khẩu thường
- Kiểm tra SMTP server và port
- Kiểm tra firewall không chặn port SMTP

### Service chạy nhưng không gửi email/báo cáo

**Nguyên nhân**: Có thể do lỗi trong quá trình xử lý.

**Giải pháp**:
1. Kiểm tra log: `./logs/workflow_YYYYMMDD.log`
2. Kiểm tra kết nối database
3. Kiểm tra cấu hình email

## Kiểm tra sau khi triển khai

1. **Test kết nối database**:
   ```python
   python -c "from database import DatabaseConnection; db = DatabaseConnection(); print('OK' if db.get_connection() else 'FAIL')"
   ```

2. **Test gửi email**:
   ```python
   python -c "from email_sender import EmailSender; es = EmailSender(); es.send_email('test@example.com', 'Test', 'Test message')"
   ```

3. **Chạy workflow thủ công**:
   ```cmd
   python main.py
   ```

4. **Kiểm tra log**:
   - Xem file trong `./logs/` để kiểm tra lỗi

## Bảo mật

1. **Không commit file cấu hình**:
   - Đảm bảo `config.json` và `.env` đã có trong `.gitignore`
   - Không chia sẻ file chứa mật khẩu

2. **Quyền truy cập file**:
   - Đặt quyền phù hợp cho thư mục `reports/` và `logs/`

3. **Mật khẩu database và email**:
   - Sử dụng Windows Authentication khi có thể
   - Sử dụng App Password cho email thay vì mật khẩu chính

## Hỗ trợ

Nếu gặp vấn đề, kiểm tra:
1. Log files trong `./logs/`
2. Windows Event Viewer (nếu chạy như Service)
3. Đảm bảo tất cả dependencies đã được cài đặt

