"""
Database models
"""
from sqlalchemy import Column, String, Text, DateTime, DECIMAL
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from database import Base


class IfinQuestions(Base):
    __tablename__ = "ifin_questions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question = Column(Text)
    answer = Column(Text)
    created_date = Column(DateTime, default=datetime.utcnow)


class IfinSimulars(Base):
    __tablename__ = "ifin_simulars"
    
    m_id = Column(UUID(as_uuid=True), primary_key=True)
    s_id = Column(UUID(as_uuid=True), nullable=False)
    similarity = Column(DECIMAL(5, 4))
    created_date = Column(DateTime, default=datetime.utcnow)

