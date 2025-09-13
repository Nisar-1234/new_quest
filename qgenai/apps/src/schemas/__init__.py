"""
Comprehensive LangChain Structured Output Schemas
Subject-specific schemas for advanced question generation
"""

from .physics_extract_schemas import (
    PhysicsTopicType,
    PhysicsConceptType,
    PhysicsQuestionType,
    PhysicsFormula,
    PhysicsLaw,
    PhysicsUnit,
    PhysicsExperiment,
    PhysicsNumericalQuestion,
    PhysicsConceptualQuestion,
    PhysicsDerivationQuestion,
    PhysicsGraphQuestion,
    PhysicsQuestionSet,
    PhysicsContentAnalysis,
    PhysicsCurriculumAlignment,
    PhysicsQuestionQuality
)

from .maths_extract_schemas import (
    MathTopicType,
    MathConceptType,
    MathQuestionType,
    MathFormula,
    MathTheorem,
    MathDefinition,
    MathMethod,
    MathComputationalQuestion,
    MathWordProblem,
    MathProofQuestion,
    MathGraphQuestion,
    MathConstructionQuestion,
    MathQuestionSet,
    MathContentAnalysis,
    MathCurriculumAlignment,
    MathQuestionQuality,
    MathLearningAnalytics
)

# Core structured output schemas for all subjects
from typing import List, Optional, Union, Literal, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum
from datetime import datetime

# Universal enums and types
class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"

class BloomLevel(str, Enum):
    REMEMBER = "remember"
    UNDERSTAND = "understand"
    APPLY = "apply"
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    CREATE = "create"

class QuestionType(str, Enum):
    MCQ = "multiple_choice"
    LAQ = "long_answer"
    SAQ = "short_answer"
    FILL_BLANK = "fill_in_blank"
    TRUE_FALSE = "true_false"
    MATCHING = "matching"
    NUMERICAL = "numerical"
    ESSAY = "essay"

class SubjectType(str, Enum):
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    MATHEMATICS = "mathematics"
    BIOLOGY = "biology"
    ENGLISH = "english"
    SOCIAL_STUDIES = "social_studies"
    HINDI = "hindi"

# Universal content analysis schemas
class ContentChunk(BaseModel):
    """Individual content chunk analysis"""
    chunk_id: str = Field(description="Unique chunk identifier")
    content: str = Field(description="The actual text content")
    content_type: str = Field(description="Type of content (definition, example, etc.)")
    topic: str = Field(description="Main topic or concept")
    subtopics: List[str] = Field(description="Related subtopics", default_factory=list)
    complexity_score: float = Field(ge=0, le=1, description="Content complexity (0-1)")
    key_concepts: List[str] = Field(description="Key concepts mentioned")
    subject: SubjectType = Field(description="Subject classification")
    
    @validator('complexity_score')
    def validate_complexity(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Complexity score must be between 0 and 1')
        return v

class DocumentAnalysis(BaseModel):
    """Universal document analysis output"""
    document_id: str = Field(description="Document identifier")
    analysis_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Basic analysis
    total_chunks: int = Field(description="Total number of content chunks")
    chunks: List[ContentChunk] = Field(description="Analyzed content chunks")
    overall_topics: List[str] = Field(description="Main topics in document")
    
    # Classification
    primary_subject: SubjectType = Field(description="Primary subject classification")
    secondary_subjects: List[SubjectType] = Field(description="Secondary subjects", default_factory=list)
    estimated_grade_level: int = Field(ge=1, le=12, description="Estimated grade level")
    
    # Content characteristics
    has_mathematical_content: bool = Field(description="Contains mathematical expressions")
    has_visual_content: bool = Field(description="Contains images, diagrams, charts")
    has_experimental_content: bool = Field(description="Contains experiments or procedures")
    has_numerical_examples: bool = Field(description="Contains numerical examples")
    
    # Quality metrics
    content_quality_score: float = Field(ge=0, le=1, description="Overall content quality")
    readability_score: float = Field(ge=0, le=1, description="Content readability")
    educational_value: float = Field(ge=0, le=1, description="Educational value assessment")

# Universal question schemas
class MCQOption(BaseModel):
    """Multiple choice option structure"""
    option_id: str = Field(description="Option identifier (A, B, C, D)")
    text: str = Field(description="Option text")
    is_correct: bool = Field(description="Whether this is the correct answer")
    explanation: Optional[str] = Field(description="Explanation for this option")

class UniversalQuestion(BaseModel):
    """Universal question structure for all subjects"""
    question_id: str = Field(description="Unique question identifier")
    question_text: str = Field(description="The actual question")
    question_type: QuestionType = Field(description="Type of question")
    subject: SubjectType = Field(description="Subject area")
    topic: str = Field(description="Specific topic")
    
    # Difficulty and taxonomy
    difficulty_level: DifficultyLevel = Field(description="Difficulty assessment")
    bloom_level: BloomLevel = Field(description="Bloom's taxonomy level")
    
    # Question-specific content
    options: Optional[List[MCQOption]] = Field(description="MCQ options", default=None)
    correct_answer: str = Field(description="Correct answer or answer key")
    explanation: str = Field(description="Detailed explanation")
    hints: List[str] = Field(description="Learning hints", default_factory=list)
    
    # Educational metadata
    source_chunk_id: str = Field(description="Source content chunk")
    estimated_time_minutes: int = Field(ge=1, description="Estimated time to answer")
    learning_objectives: List[str] = Field(description="Learning objectives covered")
    prerequisite_concepts: List[str] = Field(description="Required prior knowledge", default_factory=list)
    
    # Curriculum alignment
    curriculum_standards: List[str] = Field(description="Aligned curriculum standards", default_factory=list)
    assessment_objectives: List[str] = Field(description="Assessment objectives", default_factory=list)

class UniversalQuestionSet(BaseModel):
    """Universal question set for any subject"""
    document_id: str = Field(description="Source document identifier")
    subject: SubjectType = Field(description="Primary subject")
    generation_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Generation parameters
    generation_parameters: Dict[str, Any] = Field(description="Parameters used for generation")
    
    # Questions
    questions: List[UniversalQuestion] = Field(description="Generated questions")
    total_questions: int = Field(description="Total number of questions generated")
    
    # Quality and distribution metrics
    difficulty_distribution: Dict[str, int] = Field(description="Questions per difficulty level")
    question_type_distribution: Dict[str, int] = Field(description="Questions per type")
    bloom_level_distribution: Dict[str, int] = Field(description="Questions per Bloom level")
    topic_coverage: Dict[str, int] = Field(description="Questions per topic")
    
    # Quality assessment
    overall_quality_score: float = Field(ge=0, le=1, description="Overall quality score")
    quality_metrics: Dict[str, float] = Field(description="Detailed quality metrics")
    
    # Subject-specific data (polymorphic field)
    subject_specific_data: Optional[Dict[str, Any]] = Field(
        description="Subject-specific structured data", 
        default=None
    )

# Curriculum alignment schemas
class CurriculumAlignment(BaseModel):
    """Universal curriculum alignment"""
    document_id: str = Field(description="Document identifier")
    subject: SubjectType = Field(description="Subject area")
    
    # Grade and curriculum
    recommended_grade: int = Field(ge=1, le=12, description="Recommended grade level")
    curriculum_board: Literal["CBSE", "ICSE", "State"] = Field(description="Curriculum board")
    
    # Alignment details
    aligned_chapters: List[str] = Field(description="Aligned curriculum chapters")
    learning_outcomes: List[str] = Field(description="Learning outcomes addressed")
    competencies: List[str] = Field(description="Competencies developed")
    
    # Assessment alignment
    assessment_objectives: List[str] = Field(description="Assessment objectives")
    skill_development: List[str] = Field(description="Skills developed")
    
    # Confidence and quality
    alignment_confidence: float = Field(ge=0, le=1, description="Alignment confidence score")
    coverage_percentage: float = Field(ge=0, le=1, description="Curriculum coverage percentage")
    
    # Recommendations
    enhancement_suggestions: List[str] = Field(description="Content enhancement suggestions")
    curriculum_gaps: List[str] = Field(description="Identified curriculum gaps")

# Quality assessment schemas
class QualityMetrics(BaseModel):
    """Comprehensive quality metrics"""
    clarity_score: float = Field(ge=0, le=1, description="Question clarity (0-1)")
    relevance_score: float = Field(ge=0, le=1, description="Content relevance (0-1)")
    difficulty_accuracy: float = Field(ge=0, le=1, description="Difficulty level accuracy")
    bloom_alignment: float = Field(ge=0, le=1, description="Bloom's taxonomy alignment accuracy")
    curriculum_alignment: float = Field(ge=0, le=1, description="Curriculum alignment score")
    educational_value: float = Field(ge=0, le=1, description="Educational value score")

class QuestionQualityAssessment(BaseModel):
    """Individual question quality assessment"""
    question_id: str = Field(description="Question identifier")
    subject: SubjectType = Field(description="Subject area")
    
    # Quality scores
    overall_score: float = Field(ge=0, le=1, description="Overall quality score")
    metrics: QualityMetrics = Field(description="Detailed quality metrics")
    
    # Subject-specific quality checks
    subject_specific_quality: Dict[str, Any] = Field(
        description="Subject-specific quality assessments",
        default_factory=dict
    )
    
    # Improvement recommendations
    strengths: List[str] = Field(description="Question strengths")
    improvement_suggestions: List[str] = Field(description="Suggestions for improvement")
    
    # Pass/fail assessment
    quality_threshold: float = Field(ge=0, le=1, description="Quality threshold used")
    passes_quality_check: bool = Field(description="Whether question meets quality threshold")

class QualityReport(BaseModel):
    """Complete quality assessment report"""
    question_set_id: str = Field(description="Question set identifier")
    subject: SubjectType = Field(description="Subject area")
    assessment_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Individual assessments
    individual_assessments: List[QuestionQualityAssessment] = Field(
        description="Per-question assessments"
    )
    
    # Aggregate metrics
    total_questions_assessed: int = Field(description="Total questions assessed")
    questions_passed: int = Field(description="Questions passing quality checks")
    pass_rate: float = Field(ge=0, le=1, description="Overall pass rate")
    
    # Quality distribution
    quality_score_distribution: Dict[str, int] = Field(
        description="Distribution of quality scores"
    )
    
    # Overall assessment
    overall_quality_score: float = Field(ge=0, le=1, description="Set-wide quality score")
    quality_category: Literal["excellent", "good", "fair", "poor"] = Field(
        description="Overall quality category"
    )
    
    # Recommendations
    overall_strengths: List[str] = Field(description="Overall strengths of the question set")
    overall_improvements: List[str] = Field(description="Overall improvement recommendations")
    subject_specific_feedback: Dict[str, Any] = Field(
        description="Subject-specific feedback",
        default_factory=dict
    )

__all__ = [
    # Universal schemas
    "DifficultyLevel",
    "BloomLevel", 
    "QuestionType",
    "SubjectType",
    "ContentChunk",
    "DocumentAnalysis",
    "MCQOption",
    "UniversalQuestion",
    "UniversalQuestionSet",
    "CurriculumAlignment",
    "QualityMetrics",
    "QuestionQualityAssessment",
    "QualityReport",
    
    # Physics schemas
    "PhysicsTopicType",
    "PhysicsConceptType",
    "PhysicsQuestionType",
    "PhysicsFormula",
    "PhysicsLaw",
    "PhysicsUnit",
    "PhysicsExperiment",
    "PhysicsNumericalQuestion",
    "PhysicsConceptualQuestion",
    "PhysicsDerivationQuestion",
    "PhysicsGraphQuestion",
    "PhysicsQuestionSet",
    "PhysicsContentAnalysis",
    "PhysicsCurriculumAlignment",
    "PhysicsQuestionQuality",
    
    # Mathematics schemas
    "MathTopicType",
    "MathConceptType", 
    "MathQuestionType",
    "MathFormula",
    "MathTheorem",
    "MathDefinition",
    "MathMethod",
    "MathComputationalQuestion",
    "MathWordProblem",
    "MathProofQuestion",
    "MathGraphQuestion",
    "MathConstructionQuestion",
    "MathQuestionSet",
    "MathContentAnalysis",
    "MathCurriculumAlignment",
    "MathQuestionQuality",
    "MathLearningAnalytics"
]