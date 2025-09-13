"""
Advanced Database Connection and Models
SQLAlchemy with async support and structured data handling
"""

from sqlalchemy import (
    Column, String, Text, Integer, Float, DateTime, JSON, Boolean, 
    ForeignKey, Index, create_engine, event
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.sql import func
import uuid
from datetime import datetime
from typing import Optional, Dict, Any, List
import json
from pydantic import BaseModel

from utils.config_service import get_settings
from app_logging.logger_config import database_logger

Base = declarative_base()

class TimestampMixin:
    """Mixin for timestamp fields"""
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow, 
        nullable=False
    )

class UUIDMixin:
    """Mixin for UUID primary key"""
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

# Curriculum Models
class Grade(Base, UUIDMixin, TimestampMixin):
    """Educational grade levels"""
    __tablename__ = "grades"
    
    name = Column(String(50), nullable=False)  # "Grade 9", "Grade 10", etc.
    grade_level = Column(Integer, nullable=False, unique=True)  # 9, 10, 11, 12
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    subjects = relationship("Subject", back_populates="grade", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_grade_level', 'grade_level'),
        Index('idx_grade_active', 'is_active'),
    )

class Subject(Base, UUIDMixin, TimestampMixin):
    """Academic subjects"""
    __tablename__ = "subjects"
    
    grade_id = Column(String(36), ForeignKey("grades.id"), nullable=False)
    name = Column(String(100), nullable=False)  # "Science", "Mathematics", etc.
    subject_code = Column(String(20), nullable=False)  # "SCI", "MATH", etc.
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    grade = relationship("Grade", back_populates="subjects")
    books = relationship("Book", back_populates="subject", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_subject_grade', 'grade_id'),
        Index('idx_subject_code', 'subject_code'),
    )

class Book(Base, UUIDMixin, TimestampMixin):
    """Textbooks within subjects"""
    __tablename__ = "books"
    
    subject_id = Column(String(36), ForeignKey("subjects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    book_code = Column(String(50), nullable=False)
    publisher = Column(String(100))
    isbn = Column(String(20))
    publication_year = Column(Integer)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    subject = relationship("Subject", back_populates="books")
    chapters = relationship("Chapter", back_populates="book", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_book_subject', 'subject_id'),
        Index('idx_book_code', 'book_code'),
    )

class Chapter(Base, UUIDMixin, TimestampMixin):
    """Book chapters"""
    __tablename__ = "chapters"
    
    book_id = Column(UUID(as_uuid=True), ForeignKey("books.id"), nullable=False)
    title = Column(String(200), nullable=False)
    chapter_number = Column(Integer, nullable=False)
    description = Column(Text)
    learning_objectives = Column(JSON)  # List of learning objectives
    key_concepts = Column(JSON)  # List of key concepts
    is_active = Column(Boolean, default=True)
    
    # Relationships
    book = relationship("Book", back_populates="chapters")
    
    __table_args__ = (
        Index('idx_chapter_book', 'book_id'),
        Index('idx_chapter_number', 'chapter_number'),
    )

# Document Models
class Document(Base, UUIDMixin, TimestampMixin):
    """Uploaded documents for question generation"""
    __tablename__ = "documents"
    
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    file_hash = Column(String(64), nullable=False, unique=True)  # SHA-256 hash
    mime_type = Column(String(100), nullable=False)
    
    # Processing status
    processing_status = Column(
        String(50), 
        default="uploaded", 
        nullable=False
    )  # uploaded, processing, completed, failed
    
    # Structured analysis results (JSON fields)
    document_analysis = Column(JSON)  # DocumentAnalysis schema
    curriculum_alignment = Column(JSON)  # CurriculumAlignment schema
    content_metadata = Column(JSON)  # Additional metadata
    
    # Error tracking
    processing_errors = Column(JSON)  # List of processing errors
    retry_count = Column(Integer, default=0)
    
    # Curriculum associations
    aligned_grade_id = Column(UUID(as_uuid=True), ForeignKey("grades.id"))
    aligned_subject_id = Column(UUID(as_uuid=True), ForeignKey("subjects.id"))
    aligned_chapter_id = Column(UUID(as_uuid=True), ForeignKey("chapters.id"))
    
    # Relationships
    aligned_grade = relationship("Grade")
    aligned_subject = relationship("Subject")
    aligned_chapter = relationship("Chapter")
    question_sets = relationship("QuestionSet", back_populates="document", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_document_status', 'processing_status'),
        Index('idx_document_hash', 'file_hash'),
        Index('idx_document_curriculum', 'aligned_grade_id', 'aligned_subject_id'),
    )

# Question Models
class QuestionSet(Base, UUIDMixin, TimestampMixin):
    """Sets of generated questions"""
    __tablename__ = "question_sets"
    
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    # Generation parameters
    generation_parameters = Column(JSON, nullable=False)  # GenerationParams schema
    
    # Structured question data
    questions_data = Column(JSON, nullable=False)  # QuestionSet schema from LangChain
    quality_report = Column(JSON)  # QualityReport schema
    
    # Summary metrics
    total_questions = Column(Integer, nullable=False, default=0)
    questions_passed_quality = Column(Integer, default=0)
    overall_quality_score = Column(Float)  # 0.0 to 1.0
    
    # Generation metadata
    generation_model = Column(String(100))  # Which AI model was used
    generation_time_seconds = Column(Float)
    tokens_used = Column(Integer)
    
    # Status
    generation_status = Column(
        String(50), 
        default="pending", 
        nullable=False
    )  # pending, generating, completed, failed
    
    # Relationships
    document = relationship("Document", back_populates="question_sets")
    exports = relationship("Export", back_populates="question_set", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_questionset_document', 'document_id'),
        Index('idx_questionset_status', 'generation_status'),
        Index('idx_questionset_quality', 'overall_quality_score'),
    )

# Export Models
class Export(Base, UUIDMixin, TimestampMixin):
    """Question set exports in different formats"""
    __tablename__ = "exports"
    
    question_set_id = Column(UUID(as_uuid=True), ForeignKey("question_sets.id"), nullable=False)
    
    export_format = Column(String(20), nullable=False)  # pdf, docx, excel, json
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    
    # Export parameters
    export_parameters = Column(JSON)  # Export configuration
    
    # Status
    export_status = Column(
        String(50), 
        default="pending", 
        nullable=False
    )  # pending, generating, completed, failed
    
    export_errors = Column(JSON)  # Any errors during export
    
    # Relationships
    question_set = relationship("QuestionSet", back_populates="exports")
    
    __table_args__ = (
        Index('idx_export_questionset', 'question_set_id'),
        Index('idx_export_format', 'export_format'),
        Index('idx_export_status', 'export_status'),
    )

# Processing Pipeline Models
class ProcessingPipeline(Base, UUIDMixin, TimestampMixin):
    """Track processing pipeline execution"""
    __tablename__ = "processing_pipelines"
    
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    # Pipeline configuration
    pipeline_type = Column(String(100), nullable=False)  # document_analysis, question_generation, etc.
    pipeline_config = Column(JSON)  # Configuration parameters
    
    # Pipeline status
    pipeline_status = Column(
        String(50), 
        default="started", 
        nullable=False
    )  # started, running, completed, failed, cancelled
    
    current_step = Column(String(100))  # Current processing step
    total_steps = Column(Integer)
    completed_steps = Column(Integer, default=0)
    
    # Structured outputs at each step
    step_outputs = Column(JSON, default=dict)  # All structured outputs by step
    
    # Performance metrics
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    total_duration_seconds = Column(Float)
    
    # Error handling
    error_details = Column(JSON)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Relationships
    document = relationship("Document")
    
    __table_args__ = (
        Index('idx_pipeline_document', 'document_id'),
        Index('idx_pipeline_status', 'pipeline_status'),
        Index('idx_pipeline_type', 'pipeline_type'),
    )

# Analytics Models
class UsageAnalytics(Base, UUIDMixin, TimestampMixin):
    """Track usage analytics and metrics"""
    __tablename__ = "usage_analytics"
    
    # Event details
    event_type = Column(String(100), nullable=False)  # document_upload, question_generation, etc.
    event_data = Column(JSON)  # Event-specific data
    
    # Performance metrics
    duration_seconds = Column(Float)
    memory_usage_mb = Column(Float)
    tokens_used = Column(Integer)
    
    # Quality metrics
    success = Column(Boolean, nullable=False)
    quality_score = Column(Float)  # If applicable
    
    # User context (for future user management)
    session_id = Column(String(100))
    user_agent = Column(String(500))
    ip_address = Column(String(45))  # IPv6 compatible
    
    __table_args__ = (
        Index('idx_analytics_event_type', 'event_type'),
        Index('idx_analytics_timestamp', 'created_at'),
        Index('idx_analytics_success', 'success'),
    )

# Database Engine and Session Management
class DatabaseManager:
    """Manages database connections and sessions"""
    
    def __init__(self):
        self.settings = get_settings()
        self.logger = database_logger
        self._engine = None
        self._async_engine = None
        self._session_factory = None
        self._async_session_factory = None
    
    def get_engine(self):
        """Get synchronous database engine"""
        if self._engine is None:
            database_config = self.settings.get_database_config()
            
            if database_config.url.startswith("sqlite"):
                # SQLite configuration
                self._engine = create_engine(
                    database_config.url,
                    echo=database_config.echo,
                    connect_args={"check_same_thread": False}
                )
            else:
                # PostgreSQL configuration
                self._engine = create_engine(
                    database_config.url,
                    echo=database_config.echo,
                    pool_size=database_config.pool_size,
                    max_overflow=database_config.max_overflow
                )
            
            self.logger.log_step("Database engine created", url=database_config.url)
        
        return self._engine
    
    def get_async_engine(self):
        """Get asynchronous database engine"""
        if self._async_engine is None:
            database_config = self.settings.get_database_config()
            
            # Convert sync URL to async URL
            if database_config.url.startswith("sqlite"):
                async_url = database_config.url.replace("sqlite://", "sqlite+aiosqlite://")
            else:
                async_url = database_config.url.replace("postgresql://", "postgresql+asyncpg://")
            
            self._async_engine = create_async_engine(
                async_url,
                echo=database_config.echo
            )
            
            self.logger.log_step("Async database engine created", url=async_url)
        
        return self._async_engine
    
    def get_session_factory(self):
        """Get synchronous session factory"""
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                bind=self.get_engine(),
                autocommit=False,
                autoflush=False
            )
        
        return self._session_factory
    
    def get_async_session_factory(self):
        """Get asynchronous session factory"""
        if self._async_session_factory is None:
            self._async_session_factory = async_sessionmaker(
                bind=self.get_async_engine(),
                class_=AsyncSession,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False
            )
        
        return self._async_session_factory
    
    async def create_tables(self):
        """Create all database tables"""
        try:
            async_engine = self.get_async_engine()
            
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            
            self.logger.log_step("Database tables created successfully")
            
        except Exception as e:
            self.logger.log_error(e, "create_tables")
            raise
    
    async def drop_tables(self):
        """Drop all database tables (use with caution)"""
        try:
            async_engine = self.get_async_engine()
            
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)
            
            self.logger.log_step("Database tables dropped")
            
        except Exception as e:
            self.logger.log_error(e, "drop_tables")
            raise

# Global database manager instance
db_manager = DatabaseManager()

# Dependency functions for FastAPI
async def get_async_session() -> AsyncSession:
    """Get async database session for FastAPI dependency injection"""
    async_session_factory = db_manager.get_async_session_factory()
    
    async with async_session_factory() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            database_logger.log_error(e, "database_session")
            raise
        finally:
            await session.close()

def get_session():
    """Get sync database session"""
    session_factory = db_manager.get_session_factory()
    
    session = session_factory()
    try:
        yield session
    except Exception as e:
        session.rollback()
        database_logger.log_error(e, "database_session")
        raise
    finally:
        session.close()

# Database initialization
async def init_database():
    """Initialize database with required data"""
    try:
        # Create tables
        await db_manager.create_tables()
        
        # Create session for initial data
        async_session_factory = db_manager.get_async_session_factory()
        
        async with async_session_factory() as session:
            # Check if initial data exists
            from sqlalchemy import select
            result = await session.execute(select(Grade))
            existing_grades = result.scalars().all()
            
            if not existing_grades:
                await _create_initial_curriculum_data(session)
                await session.commit()
                database_logger.log_step("Initial curriculum data created")
            else:
                database_logger.log_step("Initial curriculum data already exists")
    
    except Exception as e:
        database_logger.log_error(e, "init_database")
        raise

async def _create_initial_curriculum_data(session: AsyncSession):
    """Create initial curriculum data"""
    
    # Create grades 1-12
    grades_data = []
    for level in range(1, 13):
        grade = Grade(
            name=f"Grade {level}",
            grade_level=level,
            description=f"Educational content for grade {level}"
        )
        grades_data.append(grade)
        session.add(grade)
    
    await session.flush()  # Get IDs for grades
    
    # Create subjects for each grade
    subjects_config = {
        "Science": "SCI",
        "Mathematics": "MATH", 
        "English": "ENG",
        "Social Studies": "SST",
        "Hindi": "HIN"
    }
    
    for grade in grades_data:
        for subject_name, subject_code in subjects_config.items():
            subject = Subject(
                grade_id=grade.id,
                name=subject_name,
                subject_code=subject_code,
                description=f"{subject_name} curriculum for {grade.name}"
            )
            session.add(subject)