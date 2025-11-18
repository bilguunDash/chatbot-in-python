"""
Similar questions router
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.question_service import QuestionService
from schemas import SimularsDTO, SimularResponseDTO

router = APIRouter(prefix="/api", tags=["simulars"])


@router.post("/simulars", response_model=SimularResponseDTO)
async def get_similar_questions(
    req: SimularsDTO,
    db: Session = Depends(get_db)
):
    """Get similar questions using similarity algorithm"""
    question_service = QuestionService(db)
    return question_service.get_all_similar_questions(req)

