"""
Repository for IfinQuestions operations
"""
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from models import IfinQuestions
from schemas import QuestionClient


class QuestionRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self) -> List[QuestionClient]:
        """Get all questions"""
        questions = self.db.query(IfinQuestions).all()
        return [self._to_client(q) for q in questions]
    
    def find_by_id(self, question_id: UUID) -> Optional[QuestionClient]:
        """Find question by ID"""
        question = self.db.query(IfinQuestions).filter(IfinQuestions.id == question_id).first()
        return self._to_client(question) if question else None
    
    def create(self, question: QuestionClient) -> QuestionClient:
        """Create a new question"""
        db_question = IfinQuestions(
            id=question.id if question.id else UUID(),
            question=question.question,
            answer=question.answer,
            created_date=question.created_date if question.created_date else datetime.utcnow()
        )
        self.db.add(db_question)
        self.db.commit()
        self.db.refresh(db_question)
        return self._to_client(db_question)
    
    def update(self, question: QuestionClient) -> QuestionClient:
        """Update an existing question"""
        db_question = self.db.query(IfinQuestions).filter(IfinQuestions.id == question.id).first()
        if not db_question:
            raise ValueError(f"Question with ID {question.id} not found")
        
        if question.question is not None:
            db_question.question = question.question
        if question.answer is not None:
            db_question.answer = question.answer
        
        self.db.commit()
        self.db.refresh(db_question)
        return self._to_client(db_question)
    
    def delete(self, question_id: UUID) -> bool:
        """Delete a question"""
        db_question = self.db.query(IfinQuestions).filter(IfinQuestions.id == question_id).first()
        if not db_question:
            return False
        
        self.db.delete(db_question)
        self.db.commit()
        return True
    
    def find_page(self, page: int, size: int) -> List[QuestionClient]:
        """Get paginated questions"""
        safe_page = max(1, page)
        safe_size = min(max(1, size), 200)
        offset = (safe_page - 1) * safe_size
        
        questions = self.db.query(IfinQuestions)\
            .order_by(desc(IfinQuestions.created_date))\
            .offset(offset)\
            .limit(safe_size)\
            .all()
        
        return [self._to_client(q) for q in questions]
    
    def count_all(self) -> int:
        """Count all questions"""
        return self.db.query(IfinQuestions).count()
    
    def _to_client(self, model: IfinQuestions) -> QuestionClient:
        """Convert model to client"""
        return QuestionClient(
            id=model.id,
            question=model.question,
            answer=model.answer,
            created_date=model.created_date
        )

