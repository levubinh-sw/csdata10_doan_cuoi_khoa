# Workflow Automation - Báo cáo khối lượng công việc nhân viên

Dự án Python tự động hóa workflow báo cáo khối lượng công việc nhân viên hàng tuần.

## Tính năng

1. **Truy vấn Database**: Hàng tuần kết nối MS SQL Server và lấy dữ liệu khối lượng công việc hoàn thành của nhân viên từ đầu tháng đến hiện tại.

2. **Tạo báo cáo Excel**: Tự động tạo file Excel báo cáo với định dạng đẹp, có highlight cho nhân viên chưa đạt yêu cầu.

3. **Gửi email tự động**:
   - Gửi báo cáo Excel cho quản lý
   - Gửi email cảnh báo cho từng nhân viên chưa đạt khối lượng công việc tối thiểu

4. **Chạy như Windows Service**: Có thể cài đặt và chạy như một Windows Service, tự động chạy mỗi tuần.

## Cấu trúc dự án

```
doancuoikhoa/
├── database.py              # Module kết nối và truy vấn MS SQL Server
├── excel_report.py          # Module tạo báo cáo Excel
├── email_sender.py          # Module gửi email qua SMTP
├── main.py                 # Main script chạy workflow
├── scheduler.py            # Module lập lịch chạy hàng tuần
├── windows_service.py      # Windows Service wrapper
├── requirements.txt        # Python dependencies
├── config.json.example     # File cấu hình mẫu
├── .env.example           # Biến môi trường mẫu
├── install.bat            # Script cài đặt tự động
├── run_once.bat           # Script chạy workflow một lần
├── install_service.bat    # Script cài đặt Windows Service
├── uninstall_service.bat  # Script gỡ cài đặt Windows Service
├── build_exe.bat         # Script tạo executable files
├── README.md              # File hướng dẫn
└── DEPLOYMENT.md          # Hướng dẫn triển khai chi tiết
```

## Cài đặt

### Cài đặt nhanh (Windows)

Chạy script tự động:
```bash
install.bat
```

### Cài đặt thủ công

### 1. Cài đặt Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Cấu hình

#### Cách 1: Sử dụng file config.json

Sao chép `config.json.example` thành `config.json` và điền thông tin:

```json
{
  "database": {
    "server": "localhost",
    "database": "YourDatabase",
    "driver": "ODBC Driver 17 for SQL Server",
    "trusted_connection": true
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

#### Cách 2: Sử dụng biến môi trường (.env)

Sao chép `.env.example` thành `.env` và điền thông tin:

```env
DB_SERVER=localhost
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

### 3. Cài đặt ODBC Driver cho SQL Server

Tải và cài đặt [ODBC Driver 17 for SQL Server](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server) từ Microsoft.

### 4. Cấu hình email (Gmail)

Nếu sử dụng Gmail, cần:
1. Bật "2-Step Verification" trong tài khoản Google
2. Tạo "App Password" tại: https://myaccount.google.com/apppasswords
3. Sử dụng App Password thay vì mật khẩu thường

## Sử dụng

### Chạy thủ công một lần

```bash
python main.py
```

Hoặc sử dụng script:
```bash
run_once.bat
```

### Chạy với scheduler (chạy liên tục, tự động chạy vào Chủ nhật)

```bash
python scheduler.py
```

Scheduler sẽ chạy workflow vào **Chủ nhật hàng tuần lúc 01:00** (có thể thay đổi qua biến môi trường `SCHEDULE_TIME`).

### Cài đặt như Windows Service

**Cách 1: Sử dụng script (Khuyến nghị)**

Chạy với quyền Administrator:
```bash
install_service.bat
```

**Cách 2: Chạy thủ công**

1. **Cài đặt service** (chạy với quyền Administrator):

```bash
python windows_service.py install
```

2. **Khởi động service**:

```bash
python windows_service.py start
```

3. **Dừng service**:

```bash
python windows_service.py stop
```

4. **Gỡ cài đặt service**:

```bash
python windows_service.py remove
```

Hoặc sử dụng Services Manager của Windows:
- Mở `services.msc`
- Tìm "Workflow Automation Service"
- Click chuột phải để Start/Stop/Configure

## Biên dịch và Triển khai

Xem hướng dẫn chi tiết trong file **[DEPLOYMENT.md](DEPLOYMENT.md)** để biết:
- Cách cài đặt môi trường trên Windows
- Các phương thức triển khai (Service, Task Scheduler, etc.)
- Tạo executable files (.exe)
- Troubleshooting các vấn đề thường gặp

## Tùy chỉnh SQL Query

File `database.py` chứa query mẫu. Bạn cần điều chỉnh query trong method `get_employee_workload()` để phù hợp với cấu trúc database thực tế:

```python
def get_employee_workload(self) -> List[Dict[str, Any]]:
    query = """
    SELECT 
        e.EmployeeID,
        e.EmployeeName,
        e.Email,
        e.Department,
        ISNULL(SUM(w.Workload), 0) AS TotalWorkload,
        COUNT(w.WorkID) AS CompletedTasks,
        e.MinRequiredWorkload
    FROM Employees e
    LEFT JOIN WorkCompleted w ON e.EmployeeID = w.EmployeeID
        AND w.CompletionDate >= DATEADD(month, DATEDIFF(month, 0, GETDATE()), 0)
        AND w.CompletionDate <= GETDATE()
    GROUP BY e.EmployeeID, e.EmployeeName, e.Email, e.Department, e.MinRequiredWorkload
    ORDER BY e.Department, e.EmployeeName
    """
    return self.execute_query(query)
```

## Logging

Tất cả các log được lưu trong thư mục `./logs/`:
- `workflow_YYYYMMDD.log`: Log của workflow mỗi ngày
- `service.log`: Log của Windows Service (nếu chạy như service)

## Lưu ý

1. **Bảo mật**: Không commit file `config.json` hoặc `.env` vào git. File `.gitignore` đã được cấu hình để loại trừ các file này.

2. **Database Connection**: Đảm bảo máy chủ có thể kết nối đến SQL Server và có quyền truy cập database.

3. **Email SMTP**: Một số nhà cung cấp email yêu cầu cấu hình đặc biệt. Kiểm tra cài đặt SMTP của nhà cung cấp email.

4. **Windows Service**: Cần chạy với quyền Administrator để cài đặt/gỡ cài đặt service.

## Troubleshooting

### Lỗi kết nối database

- Kiểm tra SQL Server đang chạy
- Kiểm tra connection string trong config
- Kiểm tra firewall và network
- Đảm bảo ODBC Driver đã được cài đặt

### Lỗi gửi email

- Kiểm tra thông tin SMTP (server, port, credentials)
- Với Gmail: sử dụng App Password thay vì mật khẩu thường
- Kiểm tra firewall không chặn port SMTP

### Service không chạy

- Kiểm tra log trong `./logs/service.log`
- Đảm bảo chạy với quyền Administrator
- Kiểm tra service trong Services Manager

## Tác giả

Dự án được xây dựng theo yêu cầu của mentor.

## License

MIT License

