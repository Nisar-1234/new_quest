"""
User-Friendly API Schemas
Simplified input schemas with better validation and documentation
"""

from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum
from datetime import datetime

# User-friendly enums for better Swagger UI
class QuestionTypeEnum(str, Enum):
    """Question types with user-friendly descriptions"""
    MULTIPLE_CHOICE = "multiple_choice"
    LONG_ANSWER = "long_answer"
    SHORT_ANSWER = "short_answer"
    FILL_IN_BLANK = "fill_in_blank"
    TRUE_FALSE = "true_false"
    NUMERICAL = "numerical"

class DifficultyEnum(str, Enum):
    """Difficulty levels"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"

class BloomLevelEnum(str, Enum):
    """Bloom's Taxonomy levels with descriptions"""
    REMEMBER = "remember"
    UNDERSTAND = "understand"
    APPLY = "apply"
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    CREATE = "create"

class SubjectEnum(str, Enum):
    """Academic subjects"""
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    MATHEMATICS = "mathematics"
    BIOLOGY = "biology"
    ENGLISH = "english"
    SCIENCE = "science"
    SOCIAL_STUDIES = "social_studies"
    HINDI = "hindi"

class BoardEnum(str, Enum):
    """Education boards"""
    CBSE = "CBSE"
    ICSE = "ICSE"
    STATE = "State"

class ProcessingStatus(str, Enum):
    """Document processing status"""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    ANALYZED = "analyzed"
    FAILED = "failed"

# Simplified input schemas
class QuestionGenerationRequest(BaseModel):
    """Simplified question generation request"""
    
    document_id: str = Field(
        ..., 
        description="Document ID from upload",
        example="d0b80174-4be0-4bd7-b5ce-1e41163bcf65"
    )
    
    # Question Configuration
    question_count: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Number of questions to generate (1-50)",
        example=10
    )
    
    question_types: List[QuestionTypeEnum] = Field(
        default=[QuestionTypeEnum.MULTIPLE_CHOICE, QuestionTypeEnum.SHORT_ANSWER],
        description="Types of questions to generate",
        example=["multiple_choice", "short_answer", "long_answer"]
    )
    
    difficulty_levels: List[DifficultyEnum] = Field(
        default=[DifficultyEnum.MEDIUM],
        description="Difficulty levels to include",
        example=["easy", "medium", "hard"]
    )
    
    bloom_levels: List[BloomLevelEnum] = Field(
        default=[BloomLevelEnum.UNDERSTAND, BloomLevelEnum.APPLY],
        description="Bloom's taxonomy levels to target",
        example=["remember", "understand", "apply"]
    )
    
    # Curriculum Context
    grade: int = Field(
        default=9,
        ge=1,
        le=12,
        description="Grade level (1-12)",
        example=9
    )
    
    subject: SubjectEnum = Field(
        default=SubjectEnum.SCIENCE,
        description="Academic subject",
        example="physics"
    )
    
    chapter: Optional[str] = Field(
        default=None,
        description="Chapter or topic name",
        example="motion"
    )
    
    board: BoardEnum = Field(
        default=BoardEnum.CBSE,
        description="Education board/curriculum",
        example="CBSE"
    )
    
    # Advanced Options (Optional)
    include_explanations: bool = Field(
        default=True,
        description="Include detailed explanations for answers"
    )
    
    include_hints: bool = Field(
        default=True,
        description="Include learning hints"
    )
    
    focus_areas: Optional[List[str]] = Field(
        default=None,
        description="Specific topics to focus on",
        example=["velocity", "acceleration", "displacement"]
    )

# Preset configurations
class PresetConfig(BaseModel):
    """Preset configuration for common scenarios"""
    name: str
    description: str
    question_count: int
    question_types: List[QuestionTypeEnum]
    difficulty_levels: List[DifficultyEnum]
    bloom_levels: List[BloomLevelEnum]
    grade_range: List[int]
    subjects: List[SubjectEnum]

class QuickQuizRequest(BaseModel):
    """Quick quiz generation - simplified input"""
    
    document_id: str = Field(
        ..., 
        description="Document ID from upload"
    )
    
    quiz_type: Literal["quick", "comprehensive", "assessment"] = Field(
        default="quick",
        description="Type of quiz: quick (5 MCQs), comprehensive (mixed), assessment (formal test)"
    )
    
    grade: int = Field(
        default=9,
        ge=1,
        le=12,
        description="Grade level"
    )
    
    subject: SubjectEnum = Field(
        default=SubjectEnum.SCIENCE,
        description="Subject"
    )

class DocumentUploadResponse(BaseModel):
    """Enhanced upload response with better status info"""
    
    document_id: str = Field(description="Unique document identifier")
    filename: str = Field(description="Original filename")
    status: ProcessingStatus = Field(description="Current processing status")
    size_bytes: int = Field(description="File size in bytes")
    size_mb: float = Field(description="File size in MB")
    estimated_processing_time: str = Field(description="Estimated processing time")
    next_steps: List[str] = Field(description="What to do next")
    status_check_url: str = Field(description="URL to check processing status")

class DocumentStatusResponse(BaseModel):
    """Detailed document status with progress info"""
    
    document_id: str = Field(description="Document identifier")
    filename: str = Field(description="Original filename")
    status: ProcessingStatus = Field(description="Current status")
    
    # Progress information
    progress_percentage: int = Field(
        ge=0, le=100,
        description="Processing progress (0-100%)"
    )
    current_step: str = Field(description="Current processing step")
    total_steps: int = Field(description="Total processing steps")
    completed_steps: int = Field(description="Completed steps")
    
    # Timing information
    uploaded_at: datetime = Field(description="Upload timestamp")
    processing_started_at: Optional[datetime] = Field(description="Processing start time")
    estimated_completion: Optional[datetime] = Field(description="Estimated completion time")
    
    # Status-specific information
    ready_for_questions: bool = Field(description="Ready for question generation")
    error_message: Optional[str] = Field(description="Error details if failed")
    
    # Content preview
    content_preview: Optional[str] = Field(description="First 200 characters of content")
    detected_subject: Optional[str] = Field(description="Auto-detected subject")
    detected_grade: Optional[int] = Field(description="Auto-detected grade level")
    
    # Next actions
    available_actions: List[str] = Field(description="Available next actions")

class QuestionGenerationResponse(BaseModel):
    """Enhanced question generation response"""
    
    status: str = Field(description="Generation status")
    document_id: str = Field(description="Source document ID")
    generation_id: str = Field(description="Unique generation ID")
    
    # Generation summary
    questions_requested: int = Field(description="Number of questions requested")
    questions_generated: int = Field(description="Number of questions actually generated")
    quality_score: float = Field(
        ge=0, le=1,
        description="Overall quality score (0-1)"
    )
    
    # Processing metrics
    generation_time_seconds: float = Field(description="Time taken to generate")
    tokens_used: Optional[int] = Field(description="AI tokens consumed")
    
    # Question breakdown
    question_breakdown: Dict[str, int] = Field(description="Questions by type")
    difficulty_breakdown: Dict[str, int] = Field(description="Questions by difficulty")
    bloom_breakdown: Dict[str, int] = Field(description="Questions by Bloom level")
    
    # The actual questions
    questions: List[Dict[str, Any]] = Field(description="Generated questions")
    
    # Export options
    export_options: List[str] = Field(description="Available export formats")
    export_urls: Dict[str, str] = Field(description="Download URLs for each format")

class PresetListResponse(BaseModel):
    """Available preset configurations"""
    
    presets: List[PresetConfig] = Field(description="Available preset configurations")
    
    class Config:
        json_schema_extra = {
            "example": {
                "presets": [
                    {
                        "name": "Quick Quiz",
                        "description": "5 multiple choice questions for quick assessment",
                        "question_count": 5,
                        "question_types": ["multiple_choice"],
                        "difficulty_levels": ["easy", "medium"],
                        "bloom_levels": ["remember", "understand"],
                        "grade_range": [6, 7, 8, 9, 10],
                        "subjects": ["science", "mathematics"]
                    },
                    {
                        "name": "Comprehensive Test",
                        "description": "Mixed question types for thorough assessment",
                        "question_count": 20,
                        "question_types": ["multiple_choice", "short_answer", "long_answer"],
                        "difficulty_levels": ["easy", "medium", "hard"],
                        "bloom_levels": ["remember", "understand", "apply", "analyze"],
                        "grade_range": [9, 10, 11, 12],
                        "subjects": ["physics", "chemistry", "mathematics", "biology"]
                    }
                ]
            }
        }

class ErrorResponse(BaseModel):
    """Standardized error response"""
    
    error: str = Field(description="Error type")
    message: str = Field(description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(description="Additional error details")
    suggestions: List[str] = Field(description="Suggested solutions")
    support_info: Dict[str, str] = Field(description="Support contact information")

# Validation helpers
def validate_question_distribution(question_types: List[str], question_count: int):
    """Ensure question distribution is reasonable"""
    if len(question_types) > question_count:
        raise ValueError(f"Cannot have more question types ({len(question_types)}) than total questions ({question_count})")

# Built-in presets
AVAILABLE_PRESETS = [
    PresetConfig(
        name="Quick Quiz",
        description="Fast 5-question multiple choice quiz for quick assessment",
        question_count=5,
        question_types=[QuestionTypeEnum.MULTIPLE_CHOICE],
        difficulty_levels=[DifficultyEnum.EASY, DifficultyEnum.MEDIUM],
        bloom_levels=[BloomLevelEnum.REMEMBER, BloomLevelEnum.UNDERSTAND],
        grade_range=[6, 7, 8, 9, 10],
        subjects=[SubjectEnum.SCIENCE, SubjectEnum.MATHEMATICS]
    ),
    PresetConfig(
        name="Practice Test",
        description="10 mixed questions for practice and review",
        question_count=10,
        question_types=[QuestionTypeEnum.MULTIPLE_CHOICE, QuestionTypeEnum.SHORT_ANSWER],
        difficulty_levels=[DifficultyEnum.MEDIUM],
        bloom_levels=[BloomLevelEnum.UNDERSTAND, BloomLevelEnum.APPLY],
        grade_range=[8, 9, 10, 11, 12],
        subjects=[SubjectEnum.PHYSICS, SubjectEnum.CHEMISTRY, SubjectEnum.MATHEMATICS, SubjectEnum.BIOLOGY]
    ),
    PresetConfig(
        name="Comprehensive Assessment",
        description="20 questions covering all difficulty levels and question types",
        question_count=20,
        question_types=[
            QuestionTypeEnum.MULTIPLE_CHOICE, 
            QuestionTypeEnum.SHORT_ANSWER, 
            QuestionTypeEnum.LONG_ANSWER,
            QuestionTypeEnum.FILL_IN_BLANK
        ],
        difficulty_levels=[DifficultyEnum.EASY, DifficultyEnum.MEDIUM, DifficultyEnum.HARD],
        bloom_levels=[
            BloomLevelEnum.REMEMBER, 
            BloomLevelEnum.UNDERSTAND, 
            BloomLevelEnum.APPLY, 
            BloomLevelEnum.ANALYZE
        ],
        grade_range=[9, 10, 11, 12],
        subjects=[SubjectEnum.PHYSICS, SubjectEnum.CHEMISTRY, SubjectEnum.MATHEMATICS, SubjectEnum.BIOLOGY]
    ),
    PresetConfig(
        name="CBSE Board Prep",
        description="Board exam preparation with focus on higher-order thinking",
        question_count=15,
        question_types=[
            QuestionTypeEnum.MULTIPLE_CHOICE, 
            QuestionTypeEnum.SHORT_ANSWER, 
            QuestionTypeEnum.LONG_ANSWER
        ],
        difficulty_levels=[DifficultyEnum.MEDIUM, DifficultyEnum.HARD],
        bloom_levels=[
            BloomLevelEnum.APPLY, 
            BloomLevelEnum.ANALYZE, 
            BloomLevelEnum.EVALUATE
        ],
        grade_range=[10, 11, 12],
        subjects=[SubjectEnum.PHYSICS, SubjectEnum.CHEMISTRY, SubjectEnum.MATHEMATICS, SubjectEnum.BIOLOGY]
    )
]