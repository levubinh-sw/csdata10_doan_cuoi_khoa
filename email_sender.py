"""
Module gửi email qua SMTP
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import logging
from typing import List, Dict, Any
from dotenv import load_dotenv
import json

load_dotenv()

logger = logging.getLogger(__name__)


class EmailSender:
    """Class gửi email qua SMTP"""
    
    def __init__(self, config_path: str = None):
        """
        Khởi tạo EmailSender
        
        Args:
            config_path: Đường dẫn đến file config.json (optional)
        """
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                email_config = config.get('email', {})
        else:
            # Sử dụng biến môi trường
            email_config = {
                'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
                'smtp_port': int(os.getenv('SMTP_PORT', 587)),
                'sender_email': os.getenv('SENDER_EMAIL', ''),
                'sender_password': os.getenv('SENDER_PASSWORD', ''),
                'manager_email': os.getenv('MANAGER_EMAIL', ''),
                'use_tls': os.getenv('USE_TLS', 'true').lower() == 'true'
            }
        
        self.smtp_server = email_config.get('smtp_server')
        self.smtp_port = email_config.get('smtp_port')
        self.sender_email = email_config.get('sender_email')
        self.sender_password = email_config.get('sender_password')
        self.manager_email = email_config.get('manager_email')
        self.use_tls = email_config.get('use_tls', True)
    
    def _create_message(self, to_email: str, subject: str, body: str, 
                       is_html: bool = False, attachment_path: str = None) -> MIMEMultipart:
        """
        Tạo email message
        
        Args:
            to_email: Email người nhận
            subject: Tiêu đề email
            body: Nội dung email
            is_html: True nếu body là HTML
            attachment_path: Đường dẫn file đính kèm (optional)
            
        Returns:
            MIMEMultipart message object
        """
        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Thêm nội dung
        msg.attach(MIMEText(body, 'html' if is_html else 'plain', 'utf-8'))
        
        # Thêm file đính kèm nếu có
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            filename = os.path.basename(attachment_path)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            msg.attach(part)
        
        return msg
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   is_html: bool = False, attachment_path: str = None) -> bool:
        """
        Gửi email
        
        Args:
            to_email: Email người nhận
            subject: Tiêu đề email
            body: Nội dung email
            is_html: True nếu body là HTML
            attachment_path: Đường dẫn file đính kèm (optional)
            
        Returns:
            True nếu gửi thành công, False nếu có lỗi
        """
        try:
            msg = self._create_message(to_email, subject, body, is_html, attachment_path)
            
            # Kết nối và gửi email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Đã gửi email thành công đến: {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Lỗi gửi email đến {to_email}: {str(e)}")
            return False
    
    def send_report_to_manager(self, report_path: str, summary: Dict[str, Any] = None) -> bool:
        """
        Gửi báo cáo Excel cho quản lý
        
        Args:
            report_path: Đường dẫn đến file báo cáo Excel
            summary: Dictionary chứa thống kê (optional)
            
        Returns:
            True nếu gửi thành công
        """
        from datetime import datetime
        
        current_date = datetime.now().strftime("%d/%m/%Y")
        
        # Tạo nội dung email
        body = f"""
        <html>
        <body>
            <h2>Báo cáo khối lượng công việc nhân viên - {current_date}</h2>
            <p>Kính gửi Quản lý,</p>
            <p>Đây là báo cáo khối lượng công việc hoàn thành của nhân viên từ đầu tháng đến hiện tại.</p>
        """
        
        if summary:
            body += f"""
            <h3>Tóm tắt:</h3>
            <ul>
                <li>Tổng số nhân viên: {summary.get('total_employees', 0)}</li>
                <li>Tổng khối lượng công việc: {summary.get('total_workload', 0):.2f}</li>
                <li>Khối lượng trung bình: {summary.get('avg_workload', 0):.2f}</li>
            """
            if 'achieved' in summary:
                body += f"""
                <li>Số nhân viên đạt: {summary.get('achieved', 0)}</li>
                <li>Số nhân viên chưa đạt: {summary.get('not_achieved', 0)}</li>
                """
            body += "</ul>"
        
        body += """
            <p>Chi tiết xem trong file đính kèm.</p>
            <p>Trân trọng,<br>Hệ thống tự động</p>
        </body>
        </html>
        """
        
        subject = f"Báo cáo khối lượng công việc nhân viên - {current_date}"
        return self.send_email(
            self.manager_email,
            subject,
            body,
            is_html=True,
            attachment_path=report_path
        )
    
    def send_warning_to_employee(self, employee_data: Dict[str, Any], 
                                 min_workload: float) -> bool:
        """
        Gửi email cảnh báo cho nhân viên chưa đạt khối lượng công việc tối thiểu
        
        Args:
            employee_data: Dictionary chứa thông tin nhân viên
            min_workload: Khối lượng công việc tối thiểu yêu cầu
            
        Returns:
            True nếu gửi thành công
        """
        from datetime import datetime
        
        employee_name = employee_data.get('EmployeeName', 'Nhân viên')
        employee_email = employee_data.get('Email', '')
        current_workload = employee_data.get('TotalWorkload', 0)
        required_workload = employee_data.get('MinRequiredWorkload', min_workload)
        percentage = (current_workload / required_workload * 100) if required_workload > 0 else 0
        
        if not employee_email:
            logger.warning(f"Không có email cho nhân viên: {employee_name}")
            return False
        
        current_date = datetime.now().strftime("%d/%m/%Y")
        
        body = f"""
        <html>
        <body>
            <h2>Cảnh báo khối lượng công việc</h2>
            <p>Kính gửi anh/chị {employee_name},</p>
            <p>Hệ thống thông báo rằng khối lượng công việc của anh/chị hiện tại chưa đạt mức tối thiểu yêu cầu.</p>
            <h3>Thông tin chi tiết:</h3>
            <ul>
                <li>Khối lượng công việc hiện tại: <strong>{current_workload:.2f}</strong></li>
                <li>Khối lượng công việc yêu cầu: <strong>{required_workload:.2f}</strong></li>
                <li>Tỷ lệ hoàn thành: <strong>{percentage:.2f}%</strong></li>
            </ul>
            <p>Vui lòng cố gắng hoàn thành đủ khối lượng công việc theo yêu cầu.</p>
            <p>Trân trọng,<br>Hệ thống tự động</p>
        </body>
        </html>
        """
        
        subject = f"Cảnh báo khối lượng công việc - {current_date}"
        return self.send_email(
            employee_email,
            subject,
            body,
            is_html=True
        )

