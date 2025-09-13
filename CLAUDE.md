# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **AI-Powered Educational Question Generator** built with FastAPI that automatically generates curriculum-aligned questions from uploaded documents (PDF, DOCX). The application supports NCERT curriculum mapping and exports questions in multiple formats.

## Common Commands

```bash
# Start the application
cd E:/genai_questions/quest
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

# Access application
http://localhost:8001

# Environment setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Database initialization
python -c "from app.core.database import create_tables; create_tables()"
python add_more_curriculum.py

# Start Redis server (required for background jobs)
redis-server
```

## Technology Stack

- **Backend**: FastAPI, SQLAlchemy (SQLite), Redis + RQ
- **AI Integration**: OpenAI API, Anthropic Claude API
- **Document Processing**: PyMuPDF, pdfplumber, mammoth
- **Export**: ReportLab (PDF), python-docx (DOCX), openpyxl (Excel)
- **Frontend**: Vanilla JavaScript, Tailwind CSS

## Architecture Overview

### Core Application Structure
```
qgenai/apps/src/
├── controllers/           # API endpoint controllers
│   ├── health_controller.py
│   ├── download_questions_controller.py
│   ├── generate_question_controller.py
│   ├── my_questions_controller.py
│   ├── text_extraction_controller.py
│   └── image_extraction_controller.py
├── services/             # Business logic layer
│   └── common_service/
│       ├── file_service.py
│       ├── upload_service.py
│       ├── text_extraction_service.py
│       ├── generate_question_service.py
│       └── my_questions_service.py
├── schemas/              # Pydantic data models
│   ├── physics_extract_schemas.py
│   ├── chemistry_extract_schemas.py
│   ├── maths_extract_schemas.py
│   └── biology_extract_schemas.py
├── utils/                # Utility functions
│   ├── config_service.py
│   ├── open_ai_connection.py
│   ├── claude_connection.py
│   ├── custom_logging.py
│   └── prompts.py
└── main.py              # FastAPI application entry point
```

### Document Processing Pipeline
```
Upload → Validation → Storage → Queue → Text Extraction → AI Analysis → Question Generation → Export
```

### Artifact Management
```
artifacts/{document_id}/
├── 1_original/          # Original uploaded file
├── 2_extracted/         # Extracted text content
├── 3_processed/         # Processed and cleaned text
├── 4_questions/         # Generated questions
└── 5_exports/          # Exported files (PDF, DOCX, Excel)
```

## Key Features

1. **Document Upload**: PDF/DOCX support with validation (max 10MB)
2. **Curriculum Mapping**: NCERT-aligned grade/subject/chapter tagging
3. **AI Question Generation**: Multiple types (MCQ, LAQ, SAQ, Fill-in-blanks, True/False)
4. **Bloom's Taxonomy Integration**: Educational objective alignment
5. **Multi-format Export**: PDF, DOCX, Excel export capabilities
6. **Background Processing**: Asynchronous document processing with Redis/RQ

## API Endpoints

### Core Functionality
- `GET /api/v1/health` - Application health check
- `POST /api/v1/simple-upload` - Document upload
- `POST /api/v1/documents/{id}/tag` - Tag document with curriculum
- `POST /api/v1/enhanced-generate` - Generate questions

### Curriculum Management
- `GET /api/v1/curriculum/grades` - Available grades (1-12)
- `GET /api/v1/curriculum/subjects` - Subjects by grade
- `GET /api/v1/curriculum/books` - Books by subject
- `GET /api/v1/curriculum/chapters` - Chapters by book

### Export & Processing
- `GET /api/v1/export/{format}` - Export questions
- `GET /api/v1/job/{job_id}/status` - Processing status

## Database Schema

Core models include:
- **Curriculum**: `grades`, `subjects`, `books`, `chapters`
- **Documents**: `documents`, `questions`
- **Processing**: Job tracking and status management

## Development Guidelines

### File Organization
- Controllers handle HTTP requests and responses
- Services contain business logic and AI integration
- Schemas define data validation models
- Utils provide shared functionality and connections

### AI Integration
- Primary: OpenAI GPT models
- Fallback: Anthropic Claude
- Mock adapter for development/testing

### Error Handling
- Comprehensive file validation
- Graceful AI API failure handling
- Structured logging with custom_logging.py
- User-friendly error messages

## Environment Configuration

Required environment variables:
```bash
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
DATABASE_URL=sqlite:///./question_generator.db
REDIS_URL=redis://localhost:6379/0
UPLOAD_DIR=./uploads
ARTIFACTS_DIR=./artifacts
```

## Curriculum Structure

The application supports:
- **12 Grades**: Complete K-12 educational levels
- **Multiple Subjects**: Science (Physics, Chemistry, Biology), Mathematics, English
- **NCERT Integration**: Aligned with Indian educational curriculum
- **Chapter-level Mapping**: Detailed topic organization stored in upload/cbse/ and upload/icse/