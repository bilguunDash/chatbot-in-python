# Core Chatbot Starter - Python Version

Энэ нь Java Spring Boot төслөөс Python FastAPI руу хөрвүүлсэн Chatbot Starter төсөл юм.

## Онцлог

- **FastAPI** - Орчин үеийн, хурдан Python web framework
- **PostgreSQL** - Өгөгдлийн сан
- **SQLAlchemy** - ORM
- **OpenAI Integration** - GPT-4o-mini ашиглан AI хариулт
- **Similarity Search** - Jaro-Winkler, keyword matching, token similarity алгоритмууд
- **Excel Import/Export** - Excel файлаас асуулт-хариулт импорт/экспорт
- **Manual Document Import** - PDF/DOCX файлаас AI ашиглан Q&A гаргаж авах
- **Web UI** - Jinja2 template ашиглан HTML хуудас

## Суулгах

1. **Dependencies суулгах:**
```bash
pip install -r requirements.txt
```

2. **Environment variables тохируулах:**
```bash
cp .env.example .env
# .env файлыг засварлаж өөрийн тохиргоогоо оруулна уу
```

3. **Database migration (хэрэв шаардлагатай бол):**
```bash
# Alembic ашиглан migration хийх (хэрэв шаардлагатай бол)
alembic init alembic
# Migration файл үүсгэх, дараа нь migrate хийх
```

4. **Application ажиллуулах:**
```bash
python main.py
# эсвэл
uvicorn main:app --host 0.0.0.0 --port 8020 --reload
```

## API Endpoints

### Chat
- `POST /api/chat` - AI chat endpoint

### Questions
- `GET /api/questions/list` - Бүх асуултууд
- `GET /api/questions/list-page?page=1&size=20` - Хуудасласан асуултууд
- `GET /api/questions/get-question?id={uuid}` - Асуулт авах
- `POST /api/questions/create-question` - Шинэ асуулт үүсгэх
- `POST /api/questions/update-question` - Асуулт шинэчлэх
- `POST /api/questions/delete-question?id={uuid}` - Асуулт устгах
- `GET /api/questions/get-similar-questions?question_id={uuid}` - Ижил төстэй асуултууд
- `GET /api/questions/download-questions` - Excel файл татах
- `POST /api/questions/import-excel-upload` - Excel файл импорт хийх

### Similar Questions
- `POST /api/simulars` - Ижил төстэй асуултууд олох

### Manual Import
- `POST /api/manual-import/upload` - Баримт файл (PDF/DOCX) импорт хийх

### UI Pages
- `GET /questions/list` - Асуултуудын жагсаалт
- `GET /questions/create` - Шинэ асуулт үүсгэх хуудас
- `GET /questions/edit?id={uuid}` - Асуулт засварлах хуудас
- `GET /questions/ask` - Асуулт асуух хуудас
- `GET /questions/import` - Excel импорт хуудас
- `GET /questions/manual-import` - Баримт импорт хуудас

## Бүтэц

```
core-chatbot-starter-python/
├── main.py                 # FastAPI application
├── config.py               # Configuration settings
├── database.py             # Database connection
├── models.py               # SQLAlchemy models
├── schemas.py              # Pydantic schemas
├── requirements.txt        # Python dependencies
├── routers/                # API routes
│   ├── ai_router.py
│   ├── questions_router.py
│   ├── simulars_router.py
│   ├── manual_import_router.py
│   └── ui_router.py
├── services/               # Business logic
│   ├── question_service.py
│   ├── simular_service.py
│   └── ai_service.py
├── repositories/           # Data access layer
│   ├── question_repository.py
│   └── simular_repository.py
├── utils/                  # Utility functions
│   ├── similarity_utils.py
│   ├── excel_importer.py
│   ├── excel_downloader.py
│   └── manual_import_service.py
└── templates/              # HTML templates
    └── questions/
        ├── list.html
        ├── create.html
        ├── edit.html
        ├── ask.html
        ├── import.html
        └── manual-import.html
```

## Тохиргоо

`.env` файлд дараах тохиргоонууд байна:

- **Database**: PostgreSQL connection string
- **MongoDB**: MongoDB connection (хэрэв шаардлагатай бол)
- **Redis**: Redis connection (хэрэв шаардлагатай бол)
- **OpenAI**: API key болон model тохиргоо
- **Similarity**: Threshold, topK, margin параметрүүд

## Ялгаа (Java-аас)

1. **Framework**: Spring Boot → FastAPI
2. **ORM**: JPA/Hibernate → SQLAlchemy
3. **Templates**: Thymeleaf → Jinja2
4. **Excel**: Apache POI → openpyxl
5. **Document Parsing**: Apache Tika → PyPDF2 + python-docx
6. **Embeddings**: DJL → sentence-transformers (optional)

## Анхаарах зүйлс

- Database table-ууд аль хэдийн байгаа гэж үзнэ (Java төслөөс)
- MongoDB болон Redis нь одоогоор optional байна
- Embedding функц нь одоогоор идэвхгүй байна (EMBEDDING_ENABLED=false)

## Хөгжүүлэлт

```bash
# Development mode
uvicorn main:app --reload --host 0.0.0.0 --port 8020

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8020 --workers 4
```

## Тэмдэглэл

Энэ төсөл нь Java Spring Boot төслөөс Python FastAPI руу хөрвүүлсэн хувилбар юм. 
Гол функцүүд нь ижил байгаа боловч зарим implementation detail-ууд өөр байж болно.

