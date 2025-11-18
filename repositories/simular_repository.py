"""
Repository for IfinSimulars operations
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from models import IfinSimulars
from schemas import SimularClient


class SimularRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def find_by_question_id(self, question_id: UUID) -> List[SimularClient]:
        """Find similar questions by main question ID"""
        simulars = self.db.query(IfinSimulars).filter(IfinSimulars.m_id == question_id).all()
        return [self._to_client(s) for s in simulars]
    
    def create(self, main_question_id: UUID, similar_question_id: UUID, similarity: float) -> SimularClient:
        """Create a similarity record"""
        # Check if record already exists
        existing = self.db.query(IfinSimulars).filter(
            IfinSimulars.m_id == main_question_id,
            IfinSimulars.s_id == similar_question_id
        ).first()
        
        if existing:
            return self._to_client(existing)
        
        simular = IfinSimulars(
            m_id=main_question_id,
            s_id=similar_question_id,
            similarity=float(similarity),
            created_date=datetime.utcnow()
        )
        self.db.add(simular)
        self.db.commit()
        self.db.refresh(simular)
        return self._to_client(simular)
    
    def delete_similarity(self, main_question_id: UUID, similar_question_id: UUID) -> bool:
        """Delete a similarity record"""
        simular = self.db.query(IfinSimulars).filter(
            IfinSimulars.m_id == main_question_id,
            IfinSimulars.s_id == similar_question_id
        ).first()
        
        if not simular:
            return False
        
        self.db.delete(simular)
        self.db.commit()
        return True
    
    def _to_client(self, model: IfinSimulars) -> SimularClient:
        """Convert model to client"""
        return SimularClient(
            id=model.m_id,
            s_id=model.s_id,
            similarity=float(model.similarity) if model.similarity else None,
            created_date=model.created_date
        )

