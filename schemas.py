"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class QuestionDTO(BaseModel):
    id: Optional[UUID] = None
    question: str
    answer: Optional[str] = None
    
    class Config:
        from_attributes = True


class SimularsDTO(BaseModel):
    id: Optional[UUID] = None
    question: str
    simular_question: Optional[str] = None
    simular_percent: Optional[float] = None
    answer: Optional[str] = None
    top_k: Optional[int] = None
    margin: Optional[float] = None


class SimilarQuestionItem(BaseModel):
    id: UUID
    question: str
    answer: str
    similarity: float


class SimularResponseDTO(BaseModel):
    input_question: str
    total_matches: int
    similar_questions: List[SimilarQuestionItem]


class ChatResponse(BaseModel):
    prompt: str
    answer: dict


class QuestionClient(BaseModel):
    id: UUID
    question: str
    answer: Optional[str] = None
    created_date: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SimularClient(BaseModel):
    id: UUID
    s_id: UUID
    similarity: Optional[float] = None
    created_date: Optional[datetime] = None
    
    class Config:
        from_attributes = True

