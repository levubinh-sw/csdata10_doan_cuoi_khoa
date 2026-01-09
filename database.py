"""
Module kết nối và truy vấn MS SQL Server
"""
import pyodbc
import logging
from typing import List, Dict, Any
import os
from dotenv import load_dotenv
import json

load_dotenv()

logger = logging.getLogger(__name__)


class DatabaseConnection:
    def __init__(self, config_path: str = None):
        """
        Khởi tạo kết nối database
        
        Args:
            config_path: Đường dẫn đến file config.json (optional)
        """
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                db_config = config.get('database', {})
        else:
            # Sử dụng biến môi trường
            db_config = {
                'server': os.getenv('DB_SERVER', 'localhost'),
                'database': os.getenv('DB_NAME', ''),
                'driver': os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server'),
                'username': os.getenv('DB_USERNAME', ''),
                'password': os.getenv('DB_PASSWORD', ''),
                'trusted_connection': os.getenv('DB_TRUSTED_CONNECTION', 'true').lower() == 'true'
            }
        
        self.server = db_config.get('server')
        self.database = db_config.get('database')
        self.driver = db_config.get('driver')
        self.username = db_config.get('username')
        self.password = db_config.get('password')
        self.trusted_connection = db_config.get('trusted_connection', True)
        
    def get_connection_string(self) -> str:
        """Tạo connection string cho SQL Server"""
        if self.trusted_connection:
            conn_str = (
                f"DRIVER={{{self.driver}}};"
                f"SERVER={self.server};"
                f"DATABASE={self.database};"
                f"Trusted_Connection=yes;"
            )
        else:
            conn_str = (
                f"DRIVER={{{self.driver}}};"
                f"SERVER={self.server};"
                f"DATABASE={self.database};"
                f"UID={self.username};"
                f"PWD={self.password};"
            )
        return conn_str
    
    def get_connection(self):
        """Tạo và trả về connection object"""
        try:
            conn_str = self.get_connection_string()
            conn = pyodbc.connect(conn_str)
            logger.info(f"Kết nối thành công đến database: {self.database}")
            return conn
        except Exception as e:
            logger.error(f"Lỗi kết nối database: {str(e)}")
            raise
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """
        Thực thi truy vấn SQL và trả về kết quả dưới dạng list of dicts
        
        Args:
            query: Câu lệnh SQL
            params: Tham số cho câu lệnh SQL (optional)
            
        Returns:
            List các dictionary chứa kết quả
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Lấy tên các cột
            columns = [column[0] for column in cursor.description]
            
            # Chuyển đổi kết quả thành list of dicts
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            logger.info(f"Truy vấn thành công, trả về {len(results)} dòng dữ liệu")
            return results
            
        except Exception as e:
            logger.error(f"Lỗi thực thi truy vấn: {str(e)}")
            raise
        finally:
            if conn:
                conn.close()
    
    def get_employee_workload(self) -> List[Dict[str, Any]]:
        """
        Lấy dữ liệu khối lượng công việc hoàn thành của nhân viên từ đầu tháng đến hiện tại
        
        Returns:
            List các dictionary chứa thông tin nhân viên và khối lượng công việc
        """
        query = """
declare @date_from smalldatetime, @date_to smalldatetime, @now datetime = getdate()
exec nc_bcthsycht @date_from, @date_to, '', '', 'FTS', '1', '2'
        """
        
        logger.info("Đang truy vấn dữ liệu khối lượng công việc nhân viên...")
        return self.execute_query(query)

