# 🎓 AI-Powered Educational Question Generator

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116+-green.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-Core-orange.svg)](https://python.langchain.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A cutting-edge AI-powered question generation system that automatically creates educational assessments from uploaded documents. Built with FastAPI, LangChain Core, and advanced multi-model AI integration supporting both OpenAI and Anthropic models.

## 🌟 Features

### ✨ **Advanced AI Integration**
- **Multi-Model Support**: OpenAI GPT-4 and Anthropic Claude 3.5 Sonnet
- **LangChain Core**: Structured output with Pydantic v2 validation
- **Subject-Specific Generation**: Physics, Mathematics, Chemistry, Biology, and more
- **Educational Standards**: CBSE, ICSE, and State board curriculum alignment

### 🎯 **Question Types & Assessment**
- **Multiple Choice Questions (MCQ)** with detailed explanations
- **Short Answer Questions** with marking criteria
- **Long Answer Questions** with comprehensive rubrics
- **Numerical Problems** with step-by-step solutions
- **Fill-in-the-Blanks** with contextual hints
- **True/False** with reasoning explanations

### 📚 **Curriculum-Aligned Content**
- **Bloom's Taxonomy Integration**: Remember, Understand, Apply, Analyze, Evaluate, Create
- **Difficulty Levels**: Easy, Medium, Hard with adaptive scaling
- **Grade-Level Targeting**: Classes 1-12 with age-appropriate content
- **Chapter-Specific Mapping**: Precise curriculum alignment

### 🚀 **User-Friendly Interface**
- **Swagger UI**: Interactive API documentation with form-based inputs
- **Preset Configurations**: Quick Quiz, Practice Test, Comprehensive Assessment, Board Exam Prep
- **Real-Time Status**: Live document processing with progress indicators
- **Batch Operations**: Multiple document upload and processing

### 🏗️ **Enterprise Architecture**
- **Async Processing**: Background tasks with proper error handling
- **Database Integration**: SQLAlchemy with async SQLite/PostgreSQL support
- **Structured Logging**: JSON-formatted logs with performance metrics
- **Scalable Design**: Microservices-ready with dependency injection

## 🏃‍♂️ Quick Start

### Prerequisites

- **Python 3.12+** (recommended)
- **Git** for version control
- **Virtual Environment** (recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/Nisar-1234/new_quest.git
cd new_quest
```

### 2. Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv qgenai_venv

# Activate virtual environment
# On Windows:
qgenai_venv\Scripts\activate
# On macOS/Linux:
source qgenai_venv/bin/activate
```

### 3. Install Dependencies

```bash
cd qgenai
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the `qgenai/apps/src/` directory:

```env
# Database Configuration
DATABASE_URL=sqlite:///./question_generator.db
SQLITE_DB_PATH=./question_generator.db

# Redis Configuration (optional)
REDIS_URL=redis://localhost:6379

# API Keys (Get from respective providers)
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Model Settings
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
OPENAI_MODEL=gpt-4-turbo-preview
DEFAULT_EMBEDDING_MODEL=text-embedding-3-small

# Application Settings
MAX_SYNC_PAGES=20
CHUNK_TARGET_TOKENS=400
CHUNK_OVERLAP_TOKENS=80
DEFAULT_TOP_K=6
FILE_MAX_SIZE_BYTES=52428800  # 50MB

# Upload Settings
UPLOAD_DIR=./uploads
PROCESSED_DIR=./processed
ARTIFACTS_DIR=./artifacts

# Server Settings
HOST=0.0.0.0
PORT=8001
DEBUG=True

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### 5. Run the Application

```bash
cd apps/src
python main.py
```

The server will start at `http://localhost:8001`

## 📖 API Usage Guide

### 🌐 **Interactive Documentation**

Visit `http://localhost:8001/docs` for the complete Swagger UI interface with:
- Form-based file uploads
- Dropdown menus for all options
- Real-time API testing
- Comprehensive examples

### 🔗 **Key Endpoints**

#### 1. **Document Upload**
```bash
POST /api/v1/documents/upload
```
- Upload PDF, DOCX, or TXT files (max 50MB)
- Automatic content analysis and curriculum alignment
- Background processing with status tracking

#### 2. **Question Generation**
```bash
POST /api/v1/questions/generate
```
- Generate questions from analyzed documents
- Customizable parameters (count, types, difficulty, Bloom levels)
- Subject and grade-level targeting

#### 3. **Quick Quiz Generation**
```bash
POST /api/v1/questions/quick-quiz
```
- Simplified interface for rapid quiz creation
- Preset configurations (Quick, Comprehensive, Assessment)
- One-click question generation

#### 4. **Preset Configurations**
```bash
GET /api/v1/presets
```
Available presets:
- **Quick Quiz**: 5 MCQs for rapid assessment
- **Practice Test**: 10 mixed questions for review
- **Comprehensive Assessment**: 20 questions across all types
- **CBSE Board Prep**: Board exam focused questions

#### 5. **Document Status Tracking**
```bash
GET /api/v1/documents/{document_id}/status
GET /api/v1/documents/{document_id}/poll-status
```
- Real-time processing status
- Progress indicators and estimated completion time
- Automatic status polling

### 📝 **Example Usage**

#### Upload a Document
```bash
curl -X POST "http://localhost:8001/api/v1/documents/upload" \
     -F "file=@physics_chapter.pdf" \
     -F "grade=10" \
     -F "subject=physics" \
     -F "chapter=motion"
```

#### Generate Questions
```bash
curl -X POST "http://localhost:8001/api/v1/questions/generate" \
     -H "Content-Type: application/json" \
     -d '{
       "document_id": "doc_id_from_upload",
       "question_count": 10,
       "question_types": ["multiple_choice", "short_answer"],
       "difficulty_levels": ["medium", "hard"],
       "bloom_levels": ["understand", "apply"],
       "grade": 10,
       "subject": "physics"
     }'
```

## 🏛️ Architecture Overview

### 🎯 **Core Components**

```
qgenai/
├── apps/src/
│   ├── main.py                    # FastAPI application entry point
│   ├── schemas/                   # Pydantic models and validation
│   │   ├── api_schemas.py         # User-friendly API schemas
│   │   ├── physics_extract_schemas.py  # Physics-specific schemas
│   │   └── maths_extract_schemas.py    # Mathematics schemas
│   ├── services/                  # Business logic services
│   │   └── question_service/
│   │       ├── generate_question_service.py  # Core question generation
│   │       ├── text_extraction_service.py    # Document processing
│   │       └── image_extraction_service.py   # Image/diagram analysis
│   ├── utils/                     # Utility modules
│   │   ├── config_service.py      # Configuration management
│   │   ├── claude_connection.py   # Anthropic Claude integration
│   │   ├── open_ai_connection.py  # OpenAI GPT integration
│   │   └── prompts.py            # AI prompt templates
│   ├── database_connection/       # Database layer
│   │   └── database_connection.py # SQLAlchemy models and connections
│   └── app_logging/              # Logging system
│       └── logger_config.py      # Structured logging configuration
└── requirements.txt              # Python dependencies
```

### 🔄 **Processing Pipeline**

1. **Document Upload** → Content extraction and validation
2. **Background Analysis** → AI-powered content analysis and curriculum alignment
3. **Question Generation** → Multi-model AI generation with quality assessment
4. **Structured Output** → Pydantic-validated responses with detailed metadata
5. **Export Options** → Multiple format support (JSON, PDF, DOCX, Excel)

### 🧠 **AI Integration Architecture**

```python
# Multi-Model Manager with Fallback
OpenAI GPT-4 (Primary) ←→ Multi-Model Manager ←→ Anthropic Claude (Fallback)
                              ↓
                    LangChain Structured Output
                              ↓
                    Pydantic V2 Validation
                              ↓
                    Subject-Specific Processing
```

## 🎨 **Subject-Specific Features**

### ⚛️ **Physics**
- **Formula Recognition**: Automatic detection of physics equations
- **Numerical Problems**: Step-by-step solution generation
- **Conceptual Questions**: Theory-based assessments
- **Graph Analysis**: Chart and diagram interpretation
- **Lab Experiments**: Practical-based questions

### 🧮 **Mathematics**
- **Problem Solving**: Multi-step mathematical procedures
- **Theorem Applications**: Proof-based questions
- **Computational Skills**: Arithmetic and algebraic problems
- **Geometry**: Visual and spatial reasoning
- **Statistics**: Data analysis and interpretation

### 🧪 **Chemistry & Biology**
- **Reaction Mechanisms**: Chemical process analysis
- **Biological Systems**: Life process understanding
- **Classification**: Taxonomic and categorical questions
- **Experimental Design**: Lab-based assessments

## ⚙️ **Configuration Options**

### 🎯 **Question Generation Parameters**

| Parameter | Options | Description |
|-----------|---------|-------------|
| **Question Types** | `multiple_choice`, `short_answer`, `long_answer`, `fill_in_blank`, `true_false`, `numerical` | Types of questions to generate |
| **Difficulty Levels** | `easy`, `medium`, `hard` | Complexity levels |
| **Bloom Taxonomy** | `remember`, `understand`, `apply`, `analyze`, `evaluate`, `create` | Cognitive skill levels |
| **Grade Levels** | `1-12` | Educational grade targeting |
| **Subjects** | `physics`, `chemistry`, `mathematics`, `biology`, `english`, `science`, `social_studies`, `hindi` | Subject specialization |
| **Boards** | `CBSE`, `ICSE`, `State` | Curriculum standards |

### 🔧 **Advanced Settings**

```env
# Processing Configuration
MAX_SYNC_PAGES=20                 # Maximum pages for synchronous processing
CHUNK_TARGET_TOKENS=400          # Target tokens per content chunk
CHUNK_OVERLAP_TOKENS=80          # Overlap between chunks
DEFAULT_TOP_K=6                  # Vector similarity search results

# Performance Tuning
FILE_MAX_SIZE_BYTES=52428800     # Maximum file size (50MB)
EMBEDDING_CACHE_TTL_DAYS=365     # Embedding cache duration
```

## 🛠️ **Development Guide**

### 🏗️ **Setup Development Environment**

```bash
# Clone repository
git clone https://github.com/Nisar-1234/new_quest.git
cd new_quest

# Create virtual environment
python -m venv qgenai_venv
source qgenai_venv/bin/activate  # Linux/macOS
# or
qgenai_venv\Scripts\activate     # Windows

# Install dependencies
cd qgenai
pip install -r requirements.txt

# Install development dependencies
pip install pytest black flake8 mypy

# Set up pre-commit hooks
pip install pre-commit
pre-commit install
```

### 🧪 **Testing**

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps/src

# Run specific test modules
pytest tests/test_question_generation.py
pytest tests/test_document_processing.py
```

### 🔍 **Code Quality**

```bash
# Format code
black apps/src/

# Lint code
flake8 apps/src/

# Type checking
mypy apps/src/
```

### 🐛 **Debugging**

Enable debug mode in `.env`:
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

View structured logs:
```bash
tail -f logs/qgenai.log | jq '.'  # Pretty-print JSON logs
```

## 📊 **Performance & Monitoring**

### 📈 **Metrics Tracking**
- Request/response times
- AI model token usage
- Document processing statistics
- Question generation quality scores
- Error rates and recovery

### 🔍 **Logging Structure**
```json
{
  "timestamp": "2025-01-13T10:30:00Z",
  "level": "INFO",
  "component": "question_generation",
  "operation": "generate_physics_questions",
  "document_id": "doc_123",
  "duration_seconds": 5.2,
  "tokens_used": 1500,
  "questions_generated": 10,
  "quality_score": 0.92
}
```

## 🚀 **Deployment**

### 🐳 **Docker Deployment**

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY qgenai/requirements.txt .
RUN pip install -r requirements.txt

COPY qgenai/ .
EXPOSE 8001

CMD ["python", "apps/src/main.py"]
```

### ☁️ **Cloud Deployment**

**Recommended Platforms:**
- **AWS**: ECS, Lambda, or EC2 with RDS
- **Google Cloud**: Cloud Run with Cloud SQL
- **Azure**: Container Instances with Azure Database
- **Heroku**: Professional tier with PostgreSQL addon

### 🔧 **Production Configuration**

```env
# Production settings
DEBUG=False
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:pass@host:5432/qgenai
REDIS_URL=redis://redis-host:6379
HOST=0.0.0.0
PORT=8001
```

## 🔐 **Security Considerations**

### 🛡️ **API Security**
- Input validation with Pydantic
- File type and size restrictions
- Rate limiting (implementation recommended)
- CORS configuration
- API key management

### 🔒 **Data Protection**
- No permanent storage of API keys in database
- Secure file upload handling
- Content sanitization
- Error message sanitization

### 🗄️ **Database Security**
- Parameterized queries (SQLAlchemy ORM)
- Connection pooling
- Transaction management
- Backup strategies

## 🤝 **Contributing**

### 🎯 **How to Contribute**

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** and add tests
4. **Commit your changes**: `git commit -m 'Add amazing feature'`
5. **Push to the branch**: `git push origin feature/amazing-feature`
6. **Open a Pull Request**

### 📋 **Contribution Guidelines**

- Follow PEP 8 style guidelines
- Add comprehensive tests for new features
- Update documentation for API changes
- Use conventional commit messages
- Ensure all tests pass before submitting PR

### 🐛 **Reporting Issues**

When reporting bugs, please include:
- Python version and OS
- Complete error traceback
- Steps to reproduce
- Expected vs actual behavior
- Sample files (if applicable)

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- **LangChain Community** for the excellent framework
- **OpenAI** and **Anthropic** for powerful AI models
- **FastAPI** for the robust web framework
- **Pydantic** for data validation
- **SQLAlchemy** for database ORM
- **Educational Community** for feedback and requirements

## 📞 **Support & Contact**

- **GitHub Issues**: [Report bugs or request features](https://github.com/Nisar-1234/new_quest/issues)
- **Documentation**: [Complete API documentation](http://localhost:8001/docs)
- **Email**: [Contact maintainers](mailto:support@qgenai.com)

## 🔄 **Changelog**

### Version 2.0.0 (Latest)
- ✨ Added multi-model AI support (OpenAI + Anthropic)
- ✨ Implemented LangChain Core structured output
- ✨ Enhanced user-friendly Swagger UI
- ✨ Added preset configurations
- ✨ Real-time status polling
- ✨ Background processing improvements
- 🐛 Fixed async session handling
- 🐛 Resolved UNIQUE constraint errors
- 📈 Performance optimizations

### Version 1.0.0
- 🎉 Initial release
- ✨ Basic question generation
- ✨ Document upload functionality
- ✨ SQLite database integration

---

**Built with ❤️ for Education by the QGenAI Team**

*Making AI-powered assessment creation accessible to educators worldwide.*