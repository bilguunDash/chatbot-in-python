"""
Manual import router
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from services.question_service import QuestionService
from utils.manual_import_service import ManualQAImportService
from schemas import QuestionClient

router = APIRouter(prefix="/api/manual-import", tags=["manual-import"])


@router.post("/upload", response_model=dict)
async def upload_manual(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload and import manual document"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Хоосон файл байна.")
    
    content = await file.read()
    
    try:
        import_service = ManualQAImportService(db)
        saved = import_service.import_from_manual(content, file.filename)
        return {
            "status": "ok",
            "imported": len(saved)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

