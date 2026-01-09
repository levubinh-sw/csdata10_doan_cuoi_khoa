"""
Module lập lịch chạy workflow vào Chủ nhật hàng tuần lúc 01:00
Có thể chạy như một service hoặc sử dụng schedule library
"""
import schedule
import time
import logging
from main import WorkflowAutomation
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def run_scheduled_workflow():
    """Chạy workflow theo lịch"""
    config_path = None
    if os.path.exists('config.json'):
        config_path = 'config.json'
    
    workflow = WorkflowAutomation(config_path)
    workflow.run_workflow()


def start_scheduler(run_time: str = "01:00"):
    """
    Bắt đầu scheduler chạy workflow vào Chủ nhật hàng tuần
    
    Args:
        run_time: Thời gian chạy vào Chủ nhật (format: "HH:MM"), mặc định "01:00"
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info(f"Khởi động scheduler, chạy workflow vào Chủ nhật hàng tuần lúc {run_time}")
    
    # Lập lịch chạy vào Chủ nhật hàng tuần
    schedule.every().sunday.at(run_time).do(run_scheduled_workflow)
    
    # Chạy ngay lần đầu nếu muốn
    # run_scheduled_workflow()
    
    # Vòng lặp chạy scheduler
    while True:
        schedule.run_pending()
        time.sleep(60)  # Kiểm tra mỗi phút


if __name__ == "__main__":
    # Chạy vào Chủ nhật lúc 01:00
    run_time = os.getenv('SCHEDULE_TIME', '01:00')
    start_scheduler(run_time)

