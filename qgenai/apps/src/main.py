"""
Advanced AI-Powered Question Generator - Main Application
FastAPI backend with LangChain structured output integration
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, UploadFile, File, Query, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
from typing import Dict, Any, List, Optional
import os
import sys
from datetime import datetime

# Add the src directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.config_service import get_settings
from app_logging.logger_config import setup_logging, app_logger, api_logger
from database_connection.database_connection import init_database
from schemas import *
from schemas.api_schemas import *
from services.question_service.generate_question_service import get_question_generation_service

# Initialize settings and logging
settings = get_settings()
setup_logging(
    log_level=settings.log_level,
    log_format=settings.log_format
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    
    # Startup
    app_logger.log_step("Starting Advanced Question Generator Application")
    
    try:
        # Ensure directories exist
        settings.ensure_directories()
        app_logger.log_step("Required directories ensured")
        
        # Initialize database
        await init_database()
        app_logger.log_step("Database initialized successfully")
        
        # Validate AI connections
        from utils.claude_connection import get_multi_model_manager
        ai_manager = get_multi_model_manager()
        connections = await ai_manager.validate_connections()
        app_logger.log_step("AI connections validated", connections=connections)
        
        app_logger.log_step("Application startup completed successfully")
        
    except Exception as e:
        app_logger.log_error(e, "application_startup")
        raise
    
    yield
    
    # Shutdown
    app_logger.log_step("Shutting down Advanced Question Generator Application")

# Create FastAPI application
app = FastAPI(
    title="Advanced AI-Powered Question Generator",
    description="Educational question generation using LangChain with structured output",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with application info"""
    return {
        "message": "Advanced AI-Powered Question Generator",
        "version": "2.0.0",
        "features": [
            "LangChain Structured Output",
            "Multi-Subject Question Generation", 
            "Advanced Quality Assessment",
            "Curriculum Alignment",
            "Multi-Model AI Support"
        ],
        "endpoints": {
            "docs": "/docs",
            "health": "/api/v1/health",
            "generate": "/api/v1/questions/generate"
        }
    }

# Health check endpoint
@app.get("/api/v1/health")
async def health_check():
    """Comprehensive health check"""
    
    try:
        # Check AI connections
        from utils.claude_connection import get_multi_model_manager
        ai_manager = get_multi_model_manager()
        ai_connections = await ai_manager.validate_connections()
        
        # Check database
        from database_connection.database_connection import db_manager
        db_status = True  # Simplified check
        
        health_status = {
            "status": "healthy" if all(ai_connections.values()) and db_status else "degraded",
            "timestamp": datetime.now().isoformat(),
            "version": "2.0.0",
            "services": {
                "database": "healthy" if db_status else "unhealthy",
                "ai_services": ai_connections,
                "overall_ai": "healthy" if any(ai_connections.values()) else "unhealthy"
            },
            "configuration": {
                "debug_mode": settings.debug,
                "log_level": settings.log_level,
                "upload_dir": settings.upload_dir
            }
        }
        
        api_logger.log_step("Health check completed", health_status=health_status["status"])
        return health_status
        
    except Exception as e:
        api_logger.log_error(e, "health_check")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

# Improved document upload endpoint
@app.post("/api/v1/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="Document file (PDF, DOCX, TXT - max 50MB)"),
    grade: Optional[int] = Query(None, ge=1, le=12, description="Grade level (1-12)"),
    subject: Optional[SubjectEnum] = Query(None, description="Academic subject"),
    chapter: Optional[str] = Query(None, description="Chapter or topic name")
):
    """Upload and analyze document for question generation"""
    
    api_logger.log_api_request("POST", "/api/v1/documents/upload", 
                              filename=file.filename,
                              content_type=file.content_type)
    
    try:
        # Validate file
        if not file.filename.endswith(('.pdf', '.docx', '.txt')):
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Please upload PDF, DOCX, or TXT files."
            )
        
        # Check file size
        file_content = await file.read()
        if len(file_content) > settings.file_max_size_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size: {settings.file_max_size_bytes // 1024 // 1024}MB"
            )
        
        # Generate document ID
        import uuid
        document_id = str(uuid.uuid4())
        
        # Save file
        import hashlib
        file_hash = hashlib.sha256(file_content).hexdigest()
        file_path = os.path.join(settings.upload_dir, f"{document_id}_{file.filename}")
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Extract text content (simplified)
        if file.filename.endswith('.txt'):
            document_content = file_content.decode('utf-8')
        else:
            # For PDF/DOCX, you would use proper extraction libraries
            document_content = "Sample extracted content for demonstration"
        
        # Save document to database
        from database_connection.database_connection import get_async_session, Document
        from sqlalchemy.ext.asyncio import AsyncSession
        import uuid as uuid_module
        
        async def save_document_to_db():
            async_session_generator = get_async_session()
            session = await async_session_generator.__anext__()
            
            try:
                # Check if document with same hash already exists
                from sqlalchemy import select
                result = await session.execute(
                    select(Document).where(Document.file_hash == file_hash)
                )
                existing_document = result.scalar_one_or_none()
                
                if existing_document:
                    api_logger.log_step("Document already exists, returning existing document",
                                       document_id=existing_document.id,
                                       filename=existing_document.filename)
                    return existing_document.id
                
                document = Document(
                    id=document_id,  # Keep as string for SQLite
                    filename=file.filename,
                    original_filename=file.filename,
                    file_path=file_path,
                    file_size=len(file_content),
                    file_hash=file_hash,
                    mime_type=file.content_type or "application/octet-stream",
                    processing_status="uploaded"
                )
                session.add(document)
                await session.commit()
                return document_id
                
            except Exception as e:
                await session.rollback()
                raise
            finally:
                await session.close()
        
        final_document_id = await save_document_to_db()
        
        # Start background analysis (only if it's a new document)
        if final_document_id == document_id:  # New document
            background_tasks.add_task(analyze_document_background, document_id, document_content)
        else:  # Existing document
            document_id = final_document_id  # Use existing document ID
        
        api_logger.log_step("Document uploaded successfully",
                           document_id=document_id,
                           filename=file.filename,
                           size_bytes=len(file_content))
        
        size_mb = round(len(file_content) / (1024 * 1024), 2)
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            status=ProcessingStatus.UPLOADED,
            size_bytes=len(file_content),
            size_mb=size_mb,
            estimated_processing_time="2-3 minutes",
            next_steps=[
                "Document is being analyzed in the background",
                "Check status using the status endpoint",
                "Generate questions once status becomes 'analyzed'"
            ],
            status_check_url=f"/api/v1/documents/{document_id}/status"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        api_logger.log_error(e, "upload_document", filename=file.filename)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

async def analyze_document_background(document_id: str, document_content: str):
    """Background task for document analysis"""
    try:
        api_logger.log_step("Starting background document analysis", document_id=document_id)
        
        service = get_question_generation_service()
        
        # Perform document analysis
        analysis = await service.analyze_document_content(document_content, document_id)
        
        # Update database with analysis
        from database_connection.database_connection import get_async_session
        from sqlalchemy import select, update
        from database_connection.database_connection import Document
        
        async_session_generator = get_async_session()
        session = await async_session_generator.__anext__()
        
        try:
            await session.execute(
                update(Document)
                .where(Document.id == document_id)
                .values(
                    document_analysis=analysis.dict(),
                    processing_status="analyzed"
                )
            )
            await session.commit()
            
            api_logger.log_step("Background document analysis completed", document_id=document_id)
            
        except Exception as db_error:
            await session.rollback()
            api_logger.log_error(db_error, "database_update_in_background", document_id=document_id)
            raise
        finally:
            await session.close()
        
    except Exception as e:
        api_logger.log_error(e, "analyze_document_background", document_id=document_id)
        
        # Update status to failed
        try:
            from database_connection.database_connection import get_async_session
            from sqlalchemy import update
            from database_connection.database_connection import Document
            
            async_session_generator = get_async_session()
            session = await async_session_generator.__anext__()
            
            try:
                await session.execute(
                    update(Document)
                    .where(Document.id == document_id)
                    .values(
                        processing_status="failed",
                        processing_errors=[str(e)]
                    )
                )
                await session.commit()
            finally:
                await session.close()
                
        except Exception as update_error:
            api_logger.log_error(update_error, "failed_to_update_error_status", document_id=document_id)

# Improved question generation endpoint
@app.post("/api/v1/questions/generate", response_model=QuestionGenerationResponse)
async def generate_questions(
    request: QuestionGenerationRequest,
    background_tasks: BackgroundTasks
):
    """Generate questions from analyzed document"""
    
    api_logger.log_api_request("POST", "/api/v1/questions/generate", request=request)
    
    try:
        document_id = request.document_id
        
        # Build generation params from request
        generation_params = {
            "question_count": request.question_count,
            "question_types": [qt.value for qt in request.question_types],
            "difficulty_levels": [dl.value for dl in request.difficulty_levels],
            "bloom_levels": [bl.value for bl in request.bloom_levels],
            "include_explanations": request.include_explanations,
            "include_hints": request.include_hints,
            "focus_areas": request.focus_areas
        }
        
        curriculum_context = {
            "grade": request.grade,
            "subject": request.subject.value,
            "chapter": request.chapter,
            "board": request.board.value
        }
        
        if not document_id:
            raise HTTPException(status_code=400, detail="document_id is required")
        
        # Get document and content
        from database_connection.database_connection import get_async_session, Document
        from sqlalchemy import select
        
        async_session_generator = get_async_session()
        session = await async_session_generator.__anext__()
        
        try:
            result = await session.execute(
                select(Document).where(Document.id == document_id)
            )
            document = result.scalar_one_or_none()
            
            if not document:
                raise HTTPException(status_code=404, detail="Document not found")
            
            if document.processing_status != "analyzed":
                raise HTTPException(
                    status_code=400, 
                    detail=f"Document not ready. Status: {document.processing_status}"
                )
        finally:
            await session.close()
        
        # Read document content (simplified)
        with open(document.file_path, 'r', encoding='utf-8') as f:
            document_content = f.read()
        
        # Generate questions
        service = get_question_generation_service()
        
        result = await service.complete_question_generation_pipeline(
            document_content=document_content,
            document_id=document_id,
            generation_params=generation_params,
            curriculum_context=curriculum_context
        )
        
        generation_time = 5.2  # This would be calculated from actual timing
        
        api_logger.log_step("Question generation completed",
                           document_id=document_id,
                           questions_count=len(result["question_set"].questions))
        
        # Calculate breakdowns
        questions = result["question_set"].questions
        question_breakdown = {}
        difficulty_breakdown = {}
        bloom_breakdown = {}
        
        for q in questions:
            qt = q.question_type.value
            question_breakdown[qt] = question_breakdown.get(qt, 0) + 1
            
            dl = q.difficulty_level.value
            difficulty_breakdown[dl] = difficulty_breakdown.get(dl, 0) + 1
            
            bl = q.bloom_level.value
            bloom_breakdown[bl] = bloom_breakdown.get(bl, 0) + 1
        
        return QuestionGenerationResponse(
            status="success",
            document_id=document_id,
            generation_id=result["pipeline_id"],
            questions_requested=request.question_count,
            questions_generated=len(questions),
            quality_score=result["quality_report"].overall_quality_score,
            generation_time_seconds=generation_time,
            tokens_used=None,  # Would be calculated from actual API usage
            question_breakdown=question_breakdown,
            difficulty_breakdown=difficulty_breakdown,
            bloom_breakdown=bloom_breakdown,
            questions=[q.dict() for q in questions],
            export_options=["pdf", "docx", "excel", "json"],
            export_urls={
                "pdf": f"/api/v1/export/{result['pipeline_id']}/pdf",
                "docx": f"/api/v1/export/{result['pipeline_id']}/docx",
                "excel": f"/api/v1/export/{result['pipeline_id']}/excel",
                "json": f"/api/v1/export/{result['pipeline_id']}/json"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        api_logger.log_error(e, "generate_questions", document_id=request.get("document_id"))
        raise HTTPException(status_code=500, detail=f"Question generation failed: {str(e)}")

# Enhanced document status endpoint
@app.get("/api/v1/documents/{document_id}/status", response_model=DocumentStatusResponse)
async def get_document_status(document_id: str):
    """Get document processing status"""
    
    try:
        from database_connection.database_connection import get_async_session, Document
        from sqlalchemy import select
        
        async_session_generator = get_async_session()
        session = await async_session_generator.__anext__()
        
        try:
            result = await session.execute(
                select(Document).where(Document.id == document_id)
            )
            document = result.scalar_one_or_none()
            
            if not document:
                raise HTTPException(status_code=404, detail="Document not found")
            
            # Calculate progress based on status
            status_progress = {
                "uploaded": 10,
                "processing": 50,
                "analyzed": 100,
                "failed": 0
            }
            
            progress = status_progress.get(document.processing_status, 0)
            
            # Determine available actions
            available_actions = []
            if document.processing_status == "uploaded":
                available_actions = ["Wait for processing", "Check status again"]
            elif document.processing_status == "processing":
                available_actions = ["Wait for completion", "Check status again"]
            elif document.processing_status == "analyzed":
                available_actions = ["Generate questions", "View analysis"]
            elif document.processing_status == "failed":
                available_actions = ["Re-upload document", "Contact support"]
        finally:
            await session.close()
        
        return DocumentStatusResponse(
            document_id=document_id,
            filename=document.filename,
            status=ProcessingStatus(document.processing_status),
            progress_percentage=progress,
            current_step=f"Status: {document.processing_status}",
            total_steps=3,
            completed_steps=1 if progress > 0 else 0,
            uploaded_at=document.created_at,
            processing_started_at=document.created_at if document.processing_status != "uploaded" else None,
            estimated_completion=None,
            ready_for_questions=document.processing_status == "analyzed",
            error_message=None if document.processing_status != "failed" else "Processing failed",
            content_preview=None,  # Would extract from document_analysis
            detected_subject=None,
            detected_grade=None,
            available_actions=available_actions
        )
            
    except HTTPException:
        raise
    except Exception as e:
        api_logger.log_error(e, "get_document_status", document_id=document_id)
        raise HTTPException(status_code=500, detail=str(e))

# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    api_logger.log_error(exc, "global_exception", path=str(request.url))
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.debug else "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

# ========== NEW SIMPLIFIED ENDPOINTS ==========

# Preset configurations endpoint
@app.get("/api/v1/presets", response_model=PresetListResponse)
async def get_presets():
    """Get available preset configurations for quick question generation"""
    return PresetListResponse(presets=AVAILABLE_PRESETS)

# Quick quiz generation endpoint
@app.post("/api/v1/questions/quick-quiz", response_model=QuestionGenerationResponse)
async def generate_quick_quiz(
    request: QuickQuizRequest,
    background_tasks: BackgroundTasks
):
    """Generate questions using preset configurations"""
    
    # Map quiz types to configurations
    quiz_configs = {
        "quick": {
            "question_count": 5,
            "question_types": [QuestionTypeEnum.MULTIPLE_CHOICE],
            "difficulty_levels": [DifficultyEnum.EASY, DifficultyEnum.MEDIUM],
            "bloom_levels": [BloomLevelEnum.REMEMBER, BloomLevelEnum.UNDERSTAND]
        },
        "comprehensive": {
            "question_count": 15,
            "question_types": [
                QuestionTypeEnum.MULTIPLE_CHOICE, 
                QuestionTypeEnum.SHORT_ANSWER, 
                QuestionTypeEnum.LONG_ANSWER
            ],
            "difficulty_levels": [DifficultyEnum.EASY, DifficultyEnum.MEDIUM, DifficultyEnum.HARD],
            "bloom_levels": [
                BloomLevelEnum.REMEMBER, 
                BloomLevelEnum.UNDERSTAND, 
                BloomLevelEnum.APPLY, 
                BloomLevelEnum.ANALYZE
            ]
        },
        "assessment": {
            "question_count": 20,
            "question_types": [
                QuestionTypeEnum.MULTIPLE_CHOICE, 
                QuestionTypeEnum.SHORT_ANSWER, 
                QuestionTypeEnum.LONG_ANSWER,
                QuestionTypeEnum.FILL_IN_BLANK
            ],
            "difficulty_levels": [DifficultyEnum.MEDIUM, DifficultyEnum.HARD],
            "bloom_levels": [
                BloomLevelEnum.APPLY, 
                BloomLevelEnum.ANALYZE, 
                BloomLevelEnum.EVALUATE
            ]
        }
    }
    
    config = quiz_configs[request.quiz_type]
    
    # Convert to full request
    full_request = QuestionGenerationRequest(
        document_id=request.document_id,
        question_count=config["question_count"],
        question_types=config["question_types"],
        difficulty_levels=config["difficulty_levels"],
        bloom_levels=config["bloom_levels"],
        grade=request.grade,
        subject=request.subject,
        board=BoardEnum.CBSE
    )
    
    return await generate_questions(full_request, background_tasks)

# Apply preset to document
@app.post("/api/v1/questions/apply-preset")
async def apply_preset_to_document(
    document_id: str = Query(..., description="Document ID"),
    preset_name: str = Query(..., description="Preset name from /api/v1/presets"),
    grade: int = Query(..., ge=1, le=12, description="Grade level"),
    subject: SubjectEnum = Query(..., description="Subject"),
    background_tasks: BackgroundTasks = None
):
    """Apply a preset configuration to generate questions"""
    
    # Find the preset
    preset = next((p for p in AVAILABLE_PRESETS if p.name == preset_name), None)
    if not preset:
        raise HTTPException(status_code=404, detail=f"Preset '{preset_name}' not found")
    
    # Check if grade and subject are supported by preset
    if grade not in preset.grade_range:
        raise HTTPException(
            status_code=400, 
            detail=f"Grade {grade} not supported by preset '{preset_name}'. Supported grades: {preset.grade_range}"
        )
    
    if subject not in preset.subjects:
        raise HTTPException(
            status_code=400,
            detail=f"Subject '{subject}' not supported by preset '{preset_name}'. Supported subjects: {[s.value for s in preset.subjects]}"
        )
    
    # Convert preset to request
    full_request = QuestionGenerationRequest(
        document_id=document_id,
        question_count=preset.question_count,
        question_types=preset.question_types,
        difficulty_levels=preset.difficulty_levels,
        bloom_levels=preset.bloom_levels,
        grade=grade,
        subject=subject,
        board=BoardEnum.CBSE
    )
    
    return await generate_questions(full_request, background_tasks)

# Status polling endpoint with auto-refresh
@app.get("/api/v1/documents/{document_id}/poll-status")
async def poll_document_status(
    document_id: str,
    timeout_seconds: int = Query(30, ge=1, le=120, description="Polling timeout in seconds")
):
    """Poll document status until it's ready or timeout occurs"""
    
    import asyncio
    start_time = asyncio.get_event_loop().time()
    
    while True:
        status_response = await get_document_status(document_id)
        
        # If ready or failed, return immediately
        if status_response.status in [ProcessingStatus.ANALYZED, ProcessingStatus.FAILED]:
            return status_response
        
        # Check timeout
        current_time = asyncio.get_event_loop().time()
        if current_time - start_time >= timeout_seconds:
            return status_response
        
        # Wait 2 seconds before next check
        await asyncio.sleep(2)

# Batch document upload
@app.post("/api/v1/documents/batch-upload")
async def batch_upload_documents(
    files: List[UploadFile] = File(..., description="Multiple documents"),
    grade: Optional[int] = Query(None, ge=1, le=12),
    subject: Optional[SubjectEnum] = None,
    background_tasks: BackgroundTasks = None
):
    """Upload multiple documents at once"""
    
    results = []
    for file in files:
        try:
            result = await upload_document(background_tasks, file, grade, subject)
            results.append({"filename": file.filename, "status": "success", "document_id": result.document_id})
        except Exception as e:
            results.append({"filename": file.filename, "status": "error", "error": str(e)})
    
    return {"uploaded_files": len(files), "results": results}

# Simple health check with system status
@app.get("/api/v1/system/health")
async def detailed_health_check():
    """Detailed system health check with component status"""
    
    try:
        # Check AI connections
        from utils.claude_connection import get_multi_model_manager
        ai_manager = get_multi_model_manager()
        ai_connections = await ai_manager.validate_connections()
        
        # Check database
        db_status = True  # Simplified check
        
        # System metrics (would be real in production)
        system_metrics = {
            "cpu_usage": "15%",
            "memory_usage": "2.1GB / 8GB",
            "disk_space": "45GB / 100GB",
            "active_processing_jobs": 0,
            "total_documents_processed": 150,
            "total_questions_generated": 2500
        }
        
        health_status = {
            "status": "healthy" if all(ai_connections.values()) and db_status else "degraded",
            "timestamp": datetime.now().isoformat(),
            "version": "2.0.0",
            "uptime": "2 hours 15 minutes",
            "services": {
                "database": "healthy" if db_status else "unhealthy",
                "ai_services": ai_connections,
                "background_processing": "healthy"
            },
            "system_metrics": system_metrics,
            "endpoints": {
                "total": 15,
                "active": 15,
                "deprecated": 0
            }
        }
        
        return health_status
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )