"""
Windows Service wrapper để chạy workflow như một Windows Service
Sử dụng pywin32 để tạo Windows Service
"""
import win32serviceutil
import win32service
import servicemanager
import socket
import sys
import os
import logging
from scheduler import start_scheduler
from dotenv import load_dotenv

load_dotenv()


class WorkflowService(win32serviceutil.ServiceFramework):
    """Windows Service class cho workflow automation"""
    
    _svc_name_ = "WorkflowAutomationService"
    _svc_display_name_ = "Workflow Automation Service"
    _svc_description_ = "Dịch vụ tự động báo cáo khối lượng công việc nhân viên"
    
    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.stop_event = None
        self.hWaitStop = None
        socket.setdefaulttimeout(60)
        self.is_alive = True
        
        # Thiết lập logging
        log_path = os.getenv('LOG_PATH', './logs')
        os.makedirs(log_path, exist_ok=True)
        log_file = os.path.join(log_path, 'service.log')
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def SvcStop(self):
        """Dừng service"""
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        self.is_alive = False
        self.logger.info("Đang dừng service...")
    
    def SvcDoRun(self):
        """Chạy service"""
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        self.logger.info(f"Service {self._svc_name_} đã khởi động")
        
        try:
            # Lấy thời gian chạy từ biến môi trường
            run_time = os.getenv('SCHEDULE_TIME', '09:00')
            
            # Chạy scheduler trong thread riêng
            import threading
            scheduler_thread = threading.Thread(
                target=start_scheduler,
                args=(run_time,),
                daemon=True
            )
            scheduler_thread.start()
            
            # Giữ service chạy
            while self.is_alive:
                import time
                time.sleep(1)
                
        except Exception as e:
            self.logger.error(f"Lỗi trong service: {str(e)}", exc_info=True)
            servicemanager.LogErrorMsg(f"Lỗi: {str(e)}")
        
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STOPPED,
            (self._svc_name_, '')
        )
        self.logger.info(f"Service {self._svc_name_} đã dừng")


def main():
    """Main function để install/uninstall/start/stop service"""
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(WorkflowService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(WorkflowService)


if __name__ == '__main__':
    main()

