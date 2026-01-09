"""
Module tạo báo cáo Excel
"""
import pandas as pd
from datetime import datetime
import os
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class ExcelReportGenerator:
    """Class tạo báo cáo Excel từ dữ liệu nhân viên"""
    
    def __init__(self, output_path: str = "./reports"):
        """
        Khởi tạo ExcelReportGenerator
        
        Args:
            output_path: Thư mục lưu file báo cáo
        """
        self.output_path = output_path
        os.makedirs(output_path, exist_ok=True)
    
    def create_report(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Tạo file báo cáo Excel từ dữ liệu
        
        Args:
            data: List các dictionary chứa dữ liệu nhân viên
            filename: Tên file (nếu None sẽ tự động tạo)
            
        Returns:
            Đường dẫn đến file Excel đã tạo
        """
        try:
            # Chuyển đổi dữ liệu thành DataFrame
            df = pd.DataFrame(data)
            
            # Thêm cột đánh giá
            if 'TotalWorkload' in df.columns and 'MinRequiredWorkload' in df.columns:
                df['Status'] = df.apply(
                    lambda row: 'Đạt' if row['TotalWorkload'] >= row['MinRequiredWorkload'] 
                    else 'Chưa đạt', 
                    axis=1
                )
                df['Percentage'] = (df['TotalWorkload'] / df['MinRequiredWorkload'] * 100).round(2)
            
            # Sắp xếp theo Department và Status
            if 'Department' in df.columns:
                df = df.sort_values(['Department', 'Status', 'EmployeeName'])
            
            # Tạo tên file nếu chưa có
            if filename is None:
                current_date = datetime.now().strftime("%Y%m%d")
                filename = f"BaoCaoCongViec_{current_date}.xlsx"
            
            filepath = os.path.join(self.output_path, filename)
            
            # Tạo Excel writer với formatting
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Ghi dữ liệu vào sheet chính
                df.to_excel(writer, sheet_name='Báo cáo công việc', index=False)
                
                # Lấy worksheet để format
                worksheet = writer.sheets['Báo cáo công việc']
                
                # Điều chỉnh độ rộng cột
                for idx, col in enumerate(df.columns, 1):
                    max_length = max(
                        df[col].astype(str).map(len).max(),
                        len(str(col))
                    )
                    worksheet.column_dimensions[chr(64 + idx)].width = min(max_length + 2, 50)
                
                # Format header
                from openpyxl.styles import Font, PatternFill, Alignment
                header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                header_font = Font(bold=True, color="FFFFFF")
                
                for cell in worksheet[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                
                # Format các dòng chưa đạt
                if 'Status' in df.columns:
                    for idx, row in df.iterrows():
                        if row['Status'] == 'Chưa đạt':
                            for cell in worksheet[idx + 2]:
                                cell.fill = PatternFill(start_color="FFE6E6", end_color="FFE6E6", fill_type="solid")
            
            logger.info(f"Đã tạo báo cáo Excel: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Lỗi tạo báo cáo Excel: {str(e)}")
            raise
    
    def create_summary(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Tạo tóm tắt thống kê từ dữ liệu
        
        Args:
            data: List các dictionary chứa dữ liệu nhân viên
            
        Returns:
            Dictionary chứa các thống kê
        """
        df = pd.DataFrame(data)
        
        summary = {
            'total_employees': len(df),
            'total_workload': df['TotalWorkload'].sum() if 'TotalWorkload' in df.columns else 0,
            'avg_workload': df['TotalWorkload'].mean() if 'TotalWorkload' in df.columns else 0,
        }
        
        if 'Status' in df.columns:
            summary['achieved'] = len(df[df['Status'] == 'Đạt'])
            summary['not_achieved'] = len(df[df['Status'] == 'Chưa đạt'])
        
        if 'Department' in df.columns:
            summary['by_department'] = df.groupby('Department').size().to_dict()
        
        return summary

