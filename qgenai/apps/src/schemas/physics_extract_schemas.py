"""
Physics-specific LangChain Structured Output Schemas
Advanced Pydantic models for physics question generation
"""

from typing import List, Optional, Union, Literal
from pydantic import BaseModel, Field, validator
from enum import Enum
from datetime import datetime

# Physics-specific enums
class PhysicsTopicType(str, Enum):
    MECHANICS = "mechanics"
    THERMODYNAMICS = "thermodynamics"
    ELECTROMAGNETISM = "electromagnetism"
    OPTICS = "optics"
    WAVES = "waves"
    MODERN_PHYSICS = "modern_physics"
    ATOMIC_PHYSICS = "atomic_physics"
    NUCLEAR_PHYSICS = "nuclear_physics"

class PhysicsConceptType(str, Enum):
    LAW = "law"
    PRINCIPLE = "principle"
    THEOREM = "theorem"
    FORMULA = "formula"
    DEFINITION = "definition"
    UNIT = "unit"
    CONSTANT = "constant"
    PHENOMENON = "phenomenon"

class PhysicsQuestionType(str, Enum):
    CONCEPTUAL = "conceptual"
    NUMERICAL = "numerical"
    DERIVATION = "derivation"
    GRAPH_BASED = "graph_based"
    EXPERIMENT = "experiment"
    APPLICATION = "application"

# Physics content analysis schemas
class PhysicsFormula(BaseModel):
    """Physics formula structure"""
    formula: str = Field(description="Mathematical formula")
    variables: List[str] = Field(description="Variables in the formula")
    units: List[str] = Field(description="Units for each variable")
    description: str = Field(description="What the formula represents")
    topic: PhysicsTopicType = Field(description="Physics topic category")

class PhysicsLaw(BaseModel):
    """Physics law or principle"""
    name: str = Field(description="Name of the law/principle")
    statement: str = Field(description="Formal statement of the law")
    mathematical_form: Optional[str] = Field(description="Mathematical expression")
    applications: List[str] = Field(description="Real-world applications")
    topic: PhysicsTopicType = Field(description="Physics topic category")

class PhysicsUnit(BaseModel):
    """Physics unit information"""
    quantity: str = Field(description="Physical quantity")
    unit: str = Field(description="Unit name")
    symbol: str = Field(description="Unit symbol")
    dimension: str = Field(description="Dimensional formula")
    type: Literal["base", "derived"] = Field(description="Base or derived unit")

class PhysicsExperiment(BaseModel):
    """Physics experiment description"""
    name: str = Field(description="Experiment name")
    objective: str = Field(description="Experiment objective")
    apparatus: List[str] = Field(description="Required apparatus")
    procedure_steps: List[str] = Field(description="Experiment steps")
    observations: List[str] = Field(description="Expected observations")
    conclusion: str = Field(description="Experiment conclusion")
    topic: PhysicsTopicType = Field(description="Physics topic category")

# Physics question generation schemas
class PhysicsNumericalQuestion(BaseModel):
    """Numerical physics question"""
    question_text: str = Field(description="The numerical problem statement")
    given_values: dict = Field(description="Given numerical values with units")
    required_formula: str = Field(description="Formula needed for solution")
    solution_steps: List[str] = Field(description="Step-by-step solution")
    final_answer: str = Field(description="Final numerical answer with units")
    difficulty_level: Literal["easy", "medium", "hard"] = Field(description="Problem difficulty")
    topic: PhysicsTopicType = Field(description="Physics topic")

class PhysicsConceptualQuestion(BaseModel):
    """Conceptual physics question"""
    question_text: str = Field(description="The conceptual question")
    key_concepts: List[str] = Field(description="Key physics concepts tested")
    sample_answer: str = Field(description="Expected answer outline")
    common_misconceptions: List[str] = Field(description="Common student errors")
    topic: PhysicsTopicType = Field(description="Physics topic")

class PhysicsDerivationQuestion(BaseModel):
    """Physics derivation question"""
    question_text: str = Field(description="What to derive")
    starting_equation: str = Field(description="Starting point equation")
    derivation_steps: List[str] = Field(description="Derivation steps")
    final_equation: str = Field(description="Final derived equation")
    assumptions: List[str] = Field(description="Assumptions made")
    topic: PhysicsTopicType = Field(description="Physics topic")

class PhysicsGraphQuestion(BaseModel):
    """Graph-based physics question"""
    question_text: str = Field(description="Question about the graph")
    graph_type: str = Field(description="Type of graph (v-t, s-t, F-x, etc.)")
    x_axis: str = Field(description="X-axis variable and unit")
    y_axis: str = Field(description="Y-axis variable and unit")
    key_features: List[str] = Field(description="Important graph features to analyze")
    interpretation: str = Field(description="What the graph represents physically")
    topic: PhysicsTopicType = Field(description="Physics topic")

# Complete physics question set
class PhysicsQuestionSet(BaseModel):
    """Complete set of physics questions with analysis"""
    document_id: str = Field(description="Source document identifier")
    generation_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Content analysis
    identified_topics: List[PhysicsTopicType] = Field(description="Physics topics found")
    formulas_found: List[PhysicsFormula] = Field(description="Formulas in content")
    laws_principles: List[PhysicsLaw] = Field(description="Laws and principles")
    experiments: List[PhysicsExperiment] = Field(description="Experiments described")
    
    # Generated questions by type
    numerical_questions: List[PhysicsNumericalQuestion] = Field(default_factory=list)
    conceptual_questions: List[PhysicsConceptualQuestion] = Field(default_factory=list)
    derivation_questions: List[PhysicsDerivationQuestion] = Field(default_factory=list)
    graph_questions: List[PhysicsGraphQuestion] = Field(default_factory=list)
    
    # Quality metrics
    total_questions: int = Field(description="Total questions generated")
    topic_coverage: dict = Field(description="Questions per topic")
    difficulty_distribution: dict = Field(description="Questions per difficulty level")
    overall_quality_score: float = Field(ge=0, le=1, description="Overall quality score")
    
    @validator('overall_quality_score')
    def validate_quality_score(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Quality score must be between 0 and 1')
        return v

# Physics content analysis output
class PhysicsContentAnalysis(BaseModel):
    """Comprehensive physics content analysis"""
    document_id: str = Field(description="Document identifier")
    analysis_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Topic classification
    primary_topics: List[PhysicsTopicType] = Field(description="Main physics topics")
    secondary_topics: List[PhysicsTopicType] = Field(description="Secondary topics")
    topic_confidence: dict = Field(description="Confidence scores for each topic")
    
    # Content categorization
    concept_types: List[PhysicsConceptType] = Field(description="Types of concepts present")
    mathematical_content: bool = Field(description="Contains mathematical derivations")
    experimental_content: bool = Field(description="Contains experimental procedures")
    numerical_examples: bool = Field(description="Contains numerical examples")
    
    # Complexity assessment
    mathematical_complexity: float = Field(ge=0, le=1, description="Math complexity (0-1)")
    conceptual_complexity: float = Field(ge=0, le=1, description="Concept complexity (0-1)")
    recommended_grade_level: int = Field(ge=9, le=12, description="Recommended grade")
    
    # Extracted content
    key_formulas: List[PhysicsFormula] = Field(description="Important formulas")
    important_laws: List[PhysicsLaw] = Field(description="Laws and principles")
    units_mentioned: List[PhysicsUnit] = Field(description="Physics units")
    experiments: List[PhysicsExperiment] = Field(description="Experiments")
    
    # Learning objectives
    learning_objectives: List[str] = Field(description="Identified learning objectives")
    prerequisite_concepts: List[str] = Field(description="Required prior knowledge")
    
    @validator('mathematical_complexity', 'conceptual_complexity')
    def validate_complexity(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Complexity scores must be between 0 and 1')
        return v
    
    @validator('recommended_grade_level')
    def validate_grade_level(cls, v):
        if not 9 <= v <= 12:
            raise ValueError('Grade level must be between 9 and 12')
        return v

# Physics curriculum alignment
class PhysicsCurriculumAlignment(BaseModel):
    """Physics curriculum alignment analysis"""
    document_id: str = Field(description="Document identifier")
    
    # NCERT alignment
    ncert_class: int = Field(ge=9, le=12, description="NCERT class level")
    ncert_chapter: str = Field(description="Relevant NCERT chapter")
    ncert_topics: List[str] = Field(description="NCERT topics covered")
    
    # Syllabus alignment
    cbse_alignment: bool = Field(description="Aligns with CBSE syllabus")
    icse_alignment: bool = Field(description="Aligns with ICSE syllabus")
    state_board_alignment: bool = Field(description="Aligns with state boards")
    
    # Learning outcomes
    learning_outcomes: List[str] = Field(description="Curriculum learning outcomes met")
    skill_development: List[str] = Field(description="Skills developed")
    
    # Assessment alignment
    assessment_objectives: List[str] = Field(description="Assessment objectives")
    bloom_levels: List[str] = Field(description="Bloom's taxonomy levels addressed")
    
    # Confidence and recommendations
    alignment_confidence: float = Field(ge=0, le=1, description="Alignment confidence")
    curriculum_gaps: List[str] = Field(description="Missing curriculum elements")
    enhancement_suggestions: List[str] = Field(description="Content enhancement suggestions")

# Physics question quality assessment
class PhysicsQuestionQuality(BaseModel):
    """Quality assessment for physics questions"""
    question_id: str = Field(description="Question identifier")
    question_type: PhysicsQuestionType = Field(description="Type of physics question")
    
    # Quality metrics
    scientific_accuracy: float = Field(ge=0, le=1, description="Scientific accuracy score")
    mathematical_correctness: float = Field(ge=0, le=1, description="Mathematical correctness")
    conceptual_clarity: float = Field(ge=0, le=1, description="Conceptual clarity")
    difficulty_appropriateness: float = Field(ge=0, le=1, description="Difficulty appropriateness")
    
    # Physics-specific quality checks
    units_consistency: bool = Field(description="Units are consistent throughout")
    significant_figures: bool = Field(description="Proper significant figures used")
    realistic_values: bool = Field(description="Realistic numerical values")
    proper_notation: bool = Field(description="Proper physics notation used")
    
    # Educational value
    curriculum_relevance: float = Field(ge=0, le=1, description="Curriculum relevance")
    skill_assessment: List[str] = Field(description="Skills being assessed")
    misconception_potential: float = Field(ge=0, le=1, description="Potential for misconceptions")
    
    # Overall assessment
    overall_quality: float = Field(ge=0, le=1, description="Overall quality score")
    quality_category: Literal["excellent", "good", "fair", "poor"] = Field(description="Quality category")
    improvement_suggestions: List[str] = Field(description="Suggestions for improvement")
    
    @validator('scientific_accuracy', 'mathematical_correctness', 'conceptual_clarity', 
              'difficulty_appropriateness', 'curriculum_relevance', 'misconception_potential', 
              'overall_quality')
    def validate_scores(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Scores must be between 0 and 1')
        return v