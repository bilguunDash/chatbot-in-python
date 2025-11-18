# Core Chatbot Starter - Python Version

## Төслийн тойм

Энэ төсөл нь Java Spring Boot дээр бичигдсэн `core-chatbot-starter` төслийг Python FastAPI руу хөрвүүлсэн хувилбар юм.

## Хөрвүүлсэн компонентууд

### 1. Framework & Infrastructure
- ✅ Spring Boot → FastAPI
- ✅ JPA/Hibernate → SQLAlchemy
- ✅ Thymeleaf → Jinja2
- ✅ Maven → pip/requirements.txt

### 2. Database
- ✅ PostgreSQL (ижил)
- ✅ Database models (IfinQuestions, IfinSimulars)
- ✅ Repository pattern

### 3. API Endpoints
- ✅ `/api/chat` - AI chat endpoint
- ✅ `/api/questions/*` - Questions CRUD operations
- ✅ `/api/simulars` - Similar questions search
- ✅ `/api/manual-import/*` - Manual document import

### 4. Services
- ✅ `QuestionService` - Similarity search logic
- ✅ `SimularService` - Similar questions management
- ✅ `AiService` - OpenAI integration
- ✅ `ManualQAImportService` - Document parsing & Q&A extraction

### 5. Utilities
- ✅ `SimilarityUtils` - Jaro-Winkler, keyword matching, token similarity
- ✅ `ExcelDataImporter` - Excel file import
- ✅ `ExcelDownloader` - Excel file export
- ✅ Document parsing (PDF/DOCX)

### 6. UI Templates
- ✅ All HTML templates copied from Java project
- ✅ JavaScript functionality preserved
- ✅ Bootstrap styling maintained

## Ялгаа ба тэмдэглэл

### Ялгаатай зүйлс:

1. **Template Engine**: Thymeleaf → Jinja2
   - HTML template-ууд нь ихэнхдээ static JavaScript ашигладаг тул их өөрчлөлтгүй
   - Thymeleaf syntax-ууд нь одоогоор байгаа боловч ажиллахгүй (хэрэв шаардлагатай бол засах)

2. **Dependency Management**:
   - Java: Maven + custom BOM
   - Python: pip + requirements.txt

3. **Configuration**:
   - Java: application.properties
   - Python: .env file + pydantic-settings

4. **Embedding Support**:
   - Java: DJL (Deep Java Library) with ONNX Runtime
   - Python: sentence-transformers (optional, одоогоор идэвхгүй)

5. **Document Parsing**:
   - Java: Apache Tika
   - Python: PyPDF2 + python-docx

### Хэрэглэгдээгүй зүйлс:

1. **MongoDB**: Одоогоор configuration-д байгаа боловч ашиглаагүй
2. **Redis**: Одоогоор configuration-д байгаа боловч ашиглаагүй
3. **Embedding**: EMBEDDING_ENABLED=false тул идэвхгүй

## Суулгах заавар

1. **Dependencies суулгах:**
```bash
cd /Users/apollon/java/erp/core-chatbot-starter-python
pip install -r requirements.txt
```

2. **Environment variables тохируулах:**
```bash
cp .env.example .env
# .env файлыг засварлаж өөрийн тохиргоогоо оруулна уу
```

3. **Database connection шалгах:**
- PostgreSQL database аль хэдийн байгаа гэж үзнэ (Java төслөөс)
- Table-ууд аль хэдийн үүссэн байх ёстой

4. **Application ажиллуулах:**
```bash
python main.py
# эсвэл
uvicorn main:app --host 0.0.0.0 --port 8020 --reload
```

## Файлын бүтэц

```
core-chatbot-starter-python/
├── main.py                      # FastAPI application entry point
├── config.py                    # Configuration settings
├── database.py                  # Database connection & session
├── models.py                    # SQLAlchemy models
├── schemas.py                   # Pydantic schemas (DTOs)
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── README.md                    # Project documentation
├── routers/                     # API routes
│   ├── ai_router.py            # AI chat endpoints
│   ├── questions_router.py     # Questions CRUD endpoints
│   ├── simulars_router.py      # Similar questions endpoints
│   ├── manual_import_router.py # Manual import endpoints
│   └── ui_router.py            # UI page routes
├── services/                    # Business logic
│   ├── question_service.py     # Question similarity service
│   ├── simular_service.py      # Similar questions service
│   └── ai_service.py           # OpenAI integration service
├── repositories/                # Data access layer
│   ├── question_repository.py  # Questions repository
│   └── simular_repository.py   # Similar questions repository
├── utils/                       # Utility functions
│   ├── similarity_utils.py     # Text similarity algorithms
│   ├── excel_importer.py       # Excel import utility
│   ├── excel_downloader.py     # Excel export utility
│   └── manual_import_service.py # Document parsing service
└── templates/                   # HTML templates
    └── questions/
        ├── list.html
        ├── create.html
        ├── edit.html
        ├── ask.html
        ├── import.html
        └── manual-import.html
```

## API Endpoints

### Chat
- `POST /api/chat` - AI chat with OpenAI enhancement

### Questions
- `GET /api/questions/list` - Get all questions
- `GET /api/questions/list-page?page=1&size=20` - Paginated questions
- `GET /api/questions/get-question?id={uuid}` - Get question by ID
- `POST /api/questions/create-question` - Create new question
- `POST /api/questions/update-question` - Update question
- `POST /api/questions/delete-question?id={uuid}` - Delete question
- `GET /api/questions/get-similar-questions?question_id={uuid}` - Get similar questions
- `GET /api/questions/download-questions` - Download Excel file
- `POST /api/questions/import-excel-upload` - Import Excel file

### Similar Questions
- `POST /api/simulars` - Find similar questions using similarity algorithm

### Manual Import
- `POST /api/manual-import/upload` - Upload and import document (PDF/DOCX)

### UI Pages
- `GET /questions/list` - Questions list page
- `GET /questions/create` - Create question page
- `GET /questions/edit?id={uuid}` - Edit question page
- `GET /questions/ask` - Ask question page (chat interface)
- `GET /questions/import` - Excel import page
- `GET /questions/manual-import` - Manual document import page

## Анхаарах зүйлс

1. **Database**: PostgreSQL database-д table-ууд аль хэдийн байгаа гэж үзнэ
2. **OpenAI API Key**: `.env` файлд зөв тохируулсан байх ёстой
3. **Port**: Default port нь 8020 (Java төсөлтэй ижил)
4. **Templates**: HTML template-ууд нь Thymeleaf syntax агуулж байгаа боловч JavaScript-ээр ажиллана

## Дараагийн алхамууд (хэрэв шаардлагатай бол)

1. Thymeleaf syntax-уудыг Jinja2 руу хөрвүүлэх (хэрэв server-side rendering хэрэгтэй бол)
2. MongoDB integration (хэрэв шаардлагатай бол)
3. Redis integration (хэрэв шаардлагатай бол)
4. Embedding support идэвхжүүлэх (sentence-transformers)
5. Unit tests нэмэх
6. Docker containerization
7. CI/CD pipeline

## Холбоо

- Original Java project: `/Users/apollon/java/erp/core-chatbot-starter`
- Python version: `/Users/apollon/java/erp/core-chatbot-starter-python`

