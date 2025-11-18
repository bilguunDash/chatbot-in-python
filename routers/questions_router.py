"""
Questions API router
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from database import get_db
from repositories.question_repository import QuestionRepository
from repositories.simular_repository import SimularRepository
from services.simular_service import SimularService
from services.question_service import QuestionService
from utils.excel_importer import ExcelDataImporter
from utils.excel_downloader import ExcelDownloader
from schemas import QuestionDTO, QuestionClient, SimularClient
import tempfile
import os

router = APIRouter(prefix="/api/questions", tags=["questions"])


@router.post("/delete-question")
async def delete_question(
    id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    """Delete a question"""
    repo = QuestionRepository(db)
    success = repo.delete(id)
    if not success:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"status": "deleted"}


@router.post("/update-question", response_model=QuestionClient)
async def update_question(
    req: QuestionDTO,
    db: Session = Depends(get_db)
):
    """Update a question"""
    repo = QuestionRepository(db)
    if not req.id:
        raise HTTPException(status_code=400, detail="Question ID is required")
    
    client = QuestionClient(
        id=req.id,
        question=req.question,
        answer=req.answer
    )
    return repo.update(client)


@router.post("/create-question", response_model=QuestionClient)
async def create_question(
    req: QuestionDTO,
    db: Session = Depends(get_db)
):
    """Create a new question"""
    simular_service = SimularService(db)
    return simular_service.create(req)


@router.get("/get-question", response_model=QuestionClient)
async def get_question(
    id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    """Get a question by ID"""
    repo = QuestionRepository(db)
    question = repo.find_by_id(id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    return question


@router.get("/list", response_model=List[QuestionClient])
async def get_all_questions(db: Session = Depends(get_db)):
    """Get all questions"""
    repo = QuestionRepository(db)
    return repo.get_all()


@router.get("/list-page")
async def get_page(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """Get paginated questions"""
    repo = QuestionRepository(db)
    content = repo.find_page(page, size)
    total = repo.count_all()
    total_pages = (total + size - 1) // size if size > 0 else 0
    
    return {
        "content": content,
        "page": page,
        "size": size,
        "totalElements": total,
        "totalPages": total_pages
    }


@router.get("/count")
async def count_questions(db: Session = Depends(get_db)):
    """Count all questions"""
    repo = QuestionRepository(db)
    total = repo.count_all()
    return {"total": total}


@router.get("/get-similar-questions", response_model=List[SimularClient])
async def get_similar_questions(
    question_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    """Get similar questions for a question ID"""
    repo = SimularRepository(db)
    return repo.find_by_question_id(question_id)


@router.get("/download-questions")
async def download_questions(db: Session = Depends(get_db)):
    """Download questions as Excel file"""
    downloader = ExcelDownloader(db)
    excel_file = downloader.download_excel()
    
    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=questions.xlsx"}
    )


@router.post("/delete-similarity")
async def delete_similarity(
    main_question_id: UUID = Query(...),
    similar_question_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    """Delete similarity record"""
    repo = SimularRepository(db)
    success = repo.delete_similarity(main_question_id, similar_question_id)
    if not success:
        raise HTTPException(status_code=404, detail="Similarity record not found")
    return {"status": "deleted"}


@router.post("/import-excel-upload")
async def import_excel_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Import Excel data"""
    if not file.filename:
        return {"error": "file baihgui bna."}
    
    if not file.filename.lower().endswith('.xlsx'):
        return {"error": "Error: Please upload an Excel (.xlsx) file"}
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name
    
    try:
        importer = ExcelDataImporter(db)
        importer.import_chatbot_data(tmp_path)
        return {"message": f"Excel data imported successfully from uploaded file: {file.filename}"}
    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

