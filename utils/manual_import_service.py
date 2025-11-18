"""
Manual document import service using OpenAI
"""
from openai import OpenAI
from sqlalchemy.orm import Session
from repositories.question_repository import QuestionRepository
from schemas import QuestionClient
from config import settings
from datetime import datetime
from uuid import UUID
import json
import logging
from typing import List, Dict, Any

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

try:
    from docx import Document
except ImportError:
    Document = None

logger = logging.getLogger(__name__)


class ManualQAImportService:
    def __init__(self, db: Session):
        self.db = db
        self.question_repo = QuestionRepository(db)
        self.client = OpenAI(api_key=settings.openai_api_key)
    
    def import_from_manual(self, file_content: bytes, filename: str) -> List[QuestionClient]:
        """Import Q&A from manual document"""
        if not file_content:
            raise ValueError("Хоосон файл байна.")
        
        # Extract text from file
        text = self._extract_text(file_content, filename)
        if not text or not text.strip():
            raise ValueError("Баримтаас текст илэрсэнгүй.")
        
        # Clean text
        text = ' '.join(text.split())
        
        # Create prompt
        instruction = (
            "Заавал монгол хэл дээр ажиллана.\n\n"
            "Зорилго:\n"
            "- Дараах баримтад (PDF/DOCX-оос гаргасан текст) агуулагдсан мэдээлэлд ТУЛГУУРЛАН, "
            "Q&A (Асуулт–Хариулт) болж болох хэсгүүдийг ялгаж, JSON массив хэлбэрээр буцаа.\n\n"
            "ЧАНАРЫН ШААРДЛАГА:\n"
            "- ЗӨВХӨН баримтын агуулгаас үндэслэ (таамаг, нэмэлт мэдээлэл, ерөнхий мэдлэг нэмж БОЛОХГҮЙ).\n"
            "- Хариултын утгыг БҮРЭН хадгал; товчилсон ч гол утга, нөхцөл, тоо, хугацаа алдагдах ёсгүй.\n"
            "- Тайлбарын өнгө аяс: төв, албан, ойлгомжтой, товч.\n"
            "- Хэрэв баримтад хангалттай мэдээлэлгүй бол тухайн Q&A-г бүү үүсгэ.\n\n"
            "ФОРМАТ (ЗӨВХӨН JSON МАССИВ БУЦАА):\n"
            "[\n"
            "  {\n"
            '    "question": "Асуултыг товч тодорхой, хэрэглэгчийн хэв маягаар бич.",\n'
            '    "answer": "Хариултыг баримтын хэллэгийг аль болох хадгалж, ойлгомжтой өг.",\n'
            '    "evidence": "Баримтаас иш татсан 1-2 гол өгүүлбэр (хэрэв боломжтой бол).",\n'
            '    "section": "Хамаарах гарчиг/дэд гарчиг (байвал).",\n'
            '    "confidence": 0.0–1.0 (баримтад тулгуурласан итгэлцлийн үнэлгээ)\n'
            "  }\n"
            "]\n\n"
            "ГАРАЛТЫН ДҮРЭМ:\n"
            "- Зөвхөн ДЭЭРХ JSON массивыг буцаа, өөр тайлбар/урьдчилсан/дараах текст нэмэхгүй.\n"
            "- 10–50 Q&A хүргэхийг зорь (баримтын хэмжээнээс хамааруул).\n"
            "- \"evidence\" талбарт хэт урт эшлэл бүү оруул; гол утгатай өгүүлбэрүүдийг л ав.\n"
            "- \"confidence\" нь дараах шалгуураар тооцоологдоно:\n"
            "  - 0.9–1.0: Шулуун, нэг утгатай, бүрэн тайлбарлагдсан.\n"
            "  - 0.6–0.8: Ихэнх нь тодорхой ч зарим нөхцөл/нарийн ялгаа дутуу.\n"
            "  - 0.3–0.5: Ерөнхий тайлбар, ишлэл сул.\n"
            "  - <0.3: Найдвартай Q&A бүрдүүлэхэд хангалтгүй (ийм тохиолдолд тухайн Q&A-гаа бүү оруул).\n\n"
            "ХЯЗГААР:\n"
            "- Хэрэв баримтаас баталгаатай Q&A үүсгэх боломжгүй бол ХООСОН массив [] буцаа.\n"
            "- ТУСЛАХ МЭДЭЭЛЭЛ, ТААМАГ, ӨӨРИЙН МЭДЛЭГ, ГАДААД ЭХ СУРВАЛЖ БҮҮ АШИГЛА.\n\n"
            "[БАРИМТ]:"
        )
        
        prompt = instruction + text[:12000]  # Limit text length
        
        try:
            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=settings.openai_temperature
            )
            model_json = response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error calling OpenAI: {e}", exc_info=True)
            raise ValueError(f"OpenAI API алдаа: {e}")
        
        # Parse JSON
        pairs = self._parse_json_array(model_json)
        saved = []
        
        if pairs:
            for p in pairs:
                q = p.get("question")
                a = p.get("answer")
                if not q or not a:
                    continue
                
                qs = str(q).strip()
                as_str = str(a).strip()
                if not qs or not as_str:
                    continue
                
                client = QuestionClient(
                    id=UUID(),
                    question=qs,
                    answer=as_str,
                    created_date=datetime.utcnow()
                )
                saved.append(self.question_repo.create(client))
        
        return saved
    
    def _extract_text(self, file_content: bytes, filename: str) -> str:
        """Extract text from file"""
        filename_lower = filename.lower()
        
        if filename_lower.endswith('.pdf'):
            if PdfReader is None:
                raise ValueError("PyPDF2 суулгаагүй байна. pip install PyPDF2")
            try:
                from io import BytesIO
                pdf_file = BytesIO(file_content)
                reader = PdfReader(pdf_file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
            except Exception as e:
                raise ValueError(f"PDF файл уншихад алдаа: {e}")
        
        elif filename_lower.endswith(('.docx', '.doc')):
            if Document is None:
                raise ValueError("python-docx суулгаагүй байна. pip install python-docx")
            try:
                from io import BytesIO
                doc_file = BytesIO(file_content)
                doc = Document(doc_file)
                text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                return text
            except Exception as e:
                raise ValueError(f"DOCX файл уншихад алдаа: {e}")
        
        else:
            # Try to decode as plain text
            try:
                return file_content.decode('utf-8')
            except:
                raise ValueError(f"Дэмжигдээгүй файлын төрөл: {filename}")
    
    def _parse_json_array(self, json_str: str) -> List[Dict[str, Any]]:
        """Parse JSON array from string"""
        if not json_str or not json_str.strip():
            return []
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # Try to find JSON block within text
            start = json_str.find('[')
            end = json_str.rfind(']')
            if start >= 0 and end > start:
                sub = json_str[start:end + 1]
                try:
                    return json.loads(sub)
                except json.JSONDecodeError:
                    pass
            return []

