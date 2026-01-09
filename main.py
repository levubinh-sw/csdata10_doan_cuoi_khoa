"""
Main script thực hiện workflow tự động:
1. Truy vấn database lấy dữ liệu khối lượng công việc
2. Tạo báo cáo Excel và gửi cho quản lý
3. Gửi cảnh báo cho nhân viên chưa đạt yêu cầu
"""
import logging
import os
import sys
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
import json

from database import DatabaseConnection
from excel_report import ExcelReportGenerator
from email_sender import EmailSender

load_dotenv()

# Cấu hình logging
def setup_logging(log_path: str = "./logs"):
    """Thiết lập logging"""
    os.makedirs(log_path, exist_ok=True)
    
    log_file = os.path.join(
        log_path, 
        f"workflow_{datetime.now().strftime('%Y%m%d')}.log"
    )
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )


class WorkflowAutomation:
    """Class quản lý workflow tự động"""
    
    def __init__(self, config_path: str = None):
        """
        Khởi tạo WorkflowAutomation
        
        Args:
            config_path: Đường dẫn đến file config.json (optional)
        """
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            # Sử dụng biến môi trường
            self.config = {
                'workflow': {
                    'min_workload': float(os.getenv('MIN_WORKLOAD', 80)),
                    'report_output_path': os.getenv('REPORT_OUTPUT_PATH', './reports'),
                    'log_path': os.getenv('LOG_PATH', './logs')
                }
            }
        
        # Khởi tạo các component
        self.db = DatabaseConnection(config_path)
        self.excel_gen = ExcelReportGenerator(
            self.config['workflow'].get('report_output_path', './reports')
        )
        self.email_sender = EmailSender(config_path)
        self.min_workload = self.config['workflow'].get('min_workload', 80)
        
        setup_logging(self.config['workflow'].get('log_path', './logs'))
        self.logger = logging.getLogger(__name__)
    
    def run_workflow(self) -> bool:
        """
        Chạy toàn bộ workflow
        
        Returns:
            True nếu thành công, False nếu có lỗi
        """
        try:
            self.logger.info("=" * 50)
            self.logger.info("Bắt đầu chạy workflow tự động")
            self.logger.info("=" * 50)
            
            # Bước 1: Lấy dữ liệu từ database
            self.logger.info("Bước 1: Truy vấn dữ liệu từ database...")
            employee_data = self.db.get_employee_workload()
            
            if not employee_data:
                self.logger.warning("Không có dữ liệu nhân viên")
                return False
            
            self.logger.info(f"Đã lấy được dữ liệu của {len(employee_data)} nhân viên")
            
            # Bước 2: Tạo báo cáo Excel
            self.logger.info("Bước 2: Tạo báo cáo Excel...")
            report_path = self.excel_gen.create_report(employee_data)
            self.logger.info(f"Đã tạo báo cáo: {report_path}")
            
            # Tạo summary
            summary = self.excel_gen.create_summary(employee_data)
            self.logger.info(f"Tóm tắt: {summary}")
            
            # Gửi báo cáo cho quản lý
            self.logger.info("Bước 2b: Gửi báo cáo cho quản lý...")
            if self.email_sender.send_report_to_manager(report_path, summary):
                self.logger.info("Đã gửi báo cáo cho quản lý thành công")
            else:
                self.logger.error("Lỗi gửi báo cáo cho quản lý")
            
            # Bước 3: Gửi cảnh báo cho nhân viên chưa đạt yêu cầu
            self.logger.info("Bước 3: Kiểm tra và gửi cảnh báo cho nhân viên...")
            warning_count = 0
            success_count = 0
            
            for employee in employee_data:
                current_workload = employee.get('TotalWorkload', 0)
                required_workload = employee.get('MinRequiredWorkload', self.min_workload)
                
                if current_workload < required_workload:
                    warning_count += 1
                    self.logger.info(
                        f"Gửi cảnh báo cho {employee.get('EmployeeName')} "
                        f"({current_workload:.2f}/{required_workload:.2f})"
                    )
                    if self.email_sender.send_warning_to_employee(employee, self.min_workload):
                        success_count += 1
            
            self.logger.info(
                f"Đã gửi {success_count}/{warning_count} email cảnh báo cho nhân viên"
            )
            
            self.logger.info("=" * 50)
            self.logger.info("Hoàn thành workflow tự động")
            self.logger.info("=" * 50)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Lỗi trong workflow: {str(e)}", exc_info=True)
            return False


def main():
    """Hàm main"""
    # Kiểm tra file config
    config_path = None
    if os.path.exists('config.json'):
        config_path = 'config.json'
    
    # Chạy workflow
    workflow = WorkflowAutomation(config_path)
    success = workflow.run_workflow()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

