"""
Excel download utility
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from sqlalchemy.orm import Session
from repositories.question_repository import QuestionRepository
from io import BytesIO
import logging

logger = logging.getLogger(__name__)


class ExcelDownloader:
    def __init__(self, db: Session):
        self.db = db
        self.question_repo = QuestionRepository(db)
    
    def download_excel(self) -> BytesIO:
        """Generate Excel file with all questions"""
        data = self.question_repo.get_all()
        
        # Create workbook
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Questions"
        
        # Header style
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        # Header row
        headers = ["Question", "Answer"]
        for col_idx, header in enumerate(headers, start=1):
            cell = sheet.cell(row=1, column=col_idx, value=header)
            cell.fill = header_fill
            cell.font = header_font
        
        # Data rows
        for row_idx, question in enumerate(data, start=2):
            sheet.cell(row=row_idx, column=1, value=question.question or "")
            sheet.cell(row=row_idx, column=2, value=question.answer or "")
        
        # Auto-size columns
        for col in sheet.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            sheet.column_dimensions[column].width = adjusted_width
        
        # Save to BytesIO
        output = BytesIO()
        workbook.save(output)
        output.seek(0)
        
        return output

