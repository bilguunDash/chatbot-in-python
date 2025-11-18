"""
Excel data importer utility
"""
from openpyxl import load_workbook
from sqlalchemy.orm import Session
from repositories.question_repository import QuestionRepository
from schemas import QuestionClient
from datetime import datetime
from uuid import UUID
import logging

logger = logging.getLogger(__name__)


class ExcelDataImporter:
    def __init__(self, db: Session):
        self.db = db
        self.question_repo = QuestionRepository(db)
    
    def import_chatbot_data(self, file_path: str):
        """Import data from Excel file"""
        try:
            workbook = load_workbook(file_path)
            sheet = workbook.active
            
            logger.info(f"Sheet name: {sheet.title}")
            logger.info(f"Total rows in sheet: {sheet.max_row}")
            
            row_count = 0
            imported_count = 0
            skipped_count = 0
            
            for row in sheet.iter_rows(min_row=2, values_only=True):  # Skip header
                row_count += 1
                
                try:
                    question = self._get_cell_value(row[0] if len(row) > 0 else None)
                    answer = self._get_cell_value(row[1] if len(row) > 1 else None)
                    
                    logger.info(f"Row {row_count} - Question: '{question}', Answer: '{answer}'")
                    
                    # Skip rows with null or empty data
                    if self._is_null_or_empty(question) or self._is_null_or_empty(answer):
                        skipped_count += 1
                        continue
                    
                    # Create question client
                    client = QuestionClient(
                        id=UUID(),
                        question=question.strip(),
                        answer=answer.strip(),
                        created_date=datetime.utcnow()
                    )
                    
                    logger.info(f"Attempting to insert row {row_count} with ID: {client.id}")
                    
                    # Insert into database
                    self.question_repo.create(client)
                    imported_count += 1
                    
                    logger.info(
                        f"Successfully imported row {row_count}: "
                        f"Question='{question}', Answer='{answer}', ID={client.id}"
                    )
                except Exception as e:
                    logger.error(f"Error importing row {row_count}: {e}", exc_info=True)
            
            workbook.close()
            
            logger.info(
                f"Import completed. Total rows processed: {row_count}, "
                f"Successfully imported: {imported_count}, Skipped: {skipped_count}"
            )
        except Exception as e:
            logger.error(f"Error reading Excel file: {e}", exc_info=True)
            raise
    
    def _get_cell_value(self, value):
        """Get cell value as string"""
        if value is None:
            return None
        return str(value).strip() if value else None
    
    def _is_null_or_empty(self, value: str) -> bool:
        """Check if value is null or empty"""
        if value is None:
            return True
        trimmed = str(value).strip()
        return not trimmed or trimmed.lower() == "null" or len(trimmed) == 0

