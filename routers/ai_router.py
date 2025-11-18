"""
AI Chat router
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.ai_service import AiService
from services.question_service import QuestionService
from schemas import SimularsDTO, ChatResponse

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    user_input: SimularsDTO,
    db: Session = Depends(get_db)
):
    """Chat endpoint"""
    question_service = QuestionService(db)
    ai_service = AiService(question_service)
    return ai_service.chat(user_input)

