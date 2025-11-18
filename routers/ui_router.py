"""
UI router for serving HTML pages
"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os

router = APIRouter(tags=["ui"])

# Templates directory - get absolute path
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates_dir = os.path.join(base_dir, "templates")
templates = Jinja2Templates(directory=templates_dir)


@router.get("/questions/list", response_class=HTMLResponse)
async def list_page(request: Request):
    """Questions list page"""
    return templates.TemplateResponse("questions/list.html", {"request": request})


@router.get("/questions/create", response_class=HTMLResponse)
async def create_page(request: Request):
    """Create question page"""
    return templates.TemplateResponse("questions/create.html", {"request": request})


@router.get("/questions/edit", response_class=HTMLResponse)
async def edit_page(request: Request, id: str):
    """Edit question page"""
    return templates.TemplateResponse("questions/edit.html", {"request": request, "questionId": id})


@router.get("/questions/download-excell", response_class=HTMLResponse)
async def download_page(request: Request):
    """Download Excel page"""
    return templates.TemplateResponse("questions/download-excell.html", {"request": request})


@router.get("/questions/search", response_class=HTMLResponse)
async def search_page(request: Request):
    """Search page"""
    return templates.TemplateResponse("questions/search.html", {"request": request})


@router.get("/questions/ask", response_class=HTMLResponse)
async def ask_page(request: Request):
    """Ask question page"""
    return templates.TemplateResponse("questions/ask.html", {"request": request})


@router.get("/questions/import", response_class=HTMLResponse)
async def import_page(request: Request):
    """Import page"""
    return templates.TemplateResponse("questions/import.html", {"request": request})


@router.get("/questions/manual-import", response_class=HTMLResponse)
async def manual_import_page(request: Request):
    """Manual import page"""
    return templates.TemplateResponse("questions/manual-import.html", {"request": request})

