"""
Mathematics-specific LangChain Structured Output Schemas
Advanced Pydantic models for mathematics question generation
"""

from typing import List, Optional, Union, Literal
from pydantic import BaseModel, Field, validator
from enum import Enum
from datetime import datetime

# Mathematics-specific enums
class MathTopicType(str, Enum):
    ALGEBRA = "algebra"
    GEOMETRY = "geometry"
    TRIGONOMETRY = "trigonometry"
    CALCULUS = "calculus"
    STATISTICS = "statistics"
    PROBABILITY = "probability"
    NUMBER_THEORY = "number_theory"
    COORDINATE_GEOMETRY = "coordinate_geometry"
    MENSURATION = "mensuration"
    SEQUENCES_SERIES = "sequences_series"

class MathConceptType(str, Enum):
    THEOREM = "theorem"
    FORMULA = "formula"
    DEFINITION = "definition"
    PROPERTY = "property"
    RULE = "rule"
    METHOD = "method"
    IDENTITY = "identity"
    PROOF = "proof"

class MathQuestionType(str, Enum):
    COMPUTATIONAL = "computational"
    PROOF_BASED = "proof_based"
    WORD_PROBLEM = "word_problem"
    GRAPH_ANALYSIS = "graph_analysis"
    CONSTRUCTION = "construction"
    CONCEPTUAL = "conceptual"
    MULTI_STEP = "multi_step"

# Mathematics content analysis schemas
class MathFormula(BaseModel):
    """Mathematical formula structure"""
    formula: str = Field(description="Mathematical formula or equation")
    variables: List[str] = Field(description="Variables in the formula")
    domain: Optional[str] = Field(description="Domain of validity")
    description: str = Field(description="What the formula represents")
    topic: MathTopicType = Field(description="Mathematical topic category")
    applications: List[str] = Field(description="Applications of the formula")

class MathTheorem(BaseModel):
    """Mathematical theorem or property"""
    name: str = Field(description="Name of the theorem")
    statement: str = Field(description="Formal statement of the theorem")
    conditions: List[str] = Field(description="Conditions for the theorem")
    proof_outline: Optional[str] = Field(description="Brief proof outline")
    applications: List[str] = Field(description="Applications of the theorem")
    topic: MathTopicType = Field(description="Mathematical topic category")

class MathDefinition(BaseModel):
    """Mathematical definition"""
    term: str = Field(description="Mathematical term being defined")
    definition: str = Field(description="Formal definition")
    examples: List[str] = Field(description="Examples illustrating the definition")
    counter_examples: List[str] = Field(description="Counter-examples", default_factory=list)
    topic: MathTopicType = Field(description="Mathematical topic category")

class MathMethod(BaseModel):
    """Mathematical method or algorithm"""
    name: str = Field(description="Name of the method")
    description: str = Field(description="Description of the method")
    steps: List[str] = Field(description="Steps in the method")
    when_to_use: str = Field(description="When to apply this method")
    example: Optional[str] = Field(description="Example application")
    topic: MathTopicType = Field(description="Mathematical topic category")

# Mathematics question generation schemas
class MathComputationalQuestion(BaseModel):
    """Computational mathematics question"""
    question_text: str = Field(description="The computational problem")
    solution_method: str = Field(description="Method to solve the problem")
    solution_steps: List[str] = Field(description="Step-by-step solution")
    final_answer: str = Field(description="Final answer")
    difficulty_level: Literal["easy", "medium", "hard"] = Field(description="Problem difficulty")
    topic: MathTopicType = Field(description="Mathematical topic")
    skills_required: List[str] = Field(description="Mathematical skills required")

class MathWordProblem(BaseModel):
    """Word problem in mathematics"""
    question_text: str = Field(description="The word problem statement")
    real_world_context: str = Field(description="Real-world context of the problem")
    mathematical_model: str = Field(description="Mathematical representation")
    solution_approach: str = Field(description="Approach to solve the problem")
    solution_steps: List[str] = Field(description="Detailed solution steps")
    final_answer: str = Field(description="Final answer with units if applicable")
    topic: MathTopicType = Field(description="Mathematical topic")
    life_skills: List[str] = Field(description="Life skills developed")

class MathProofQuestion(BaseModel):
    """Proof-based mathematics question"""
    question_text: str = Field(description="What needs to be proved")
    given_conditions: List[str] = Field(description="Given conditions")
    to_prove: str = Field(description="Statement to prove")
    proof_strategy: str = Field(description="Strategy for the proof")
    proof_steps: List[str] = Field(description="Steps in the proof")
    topic: MathTopicType = Field(description="Mathematical topic")
    proof_techniques: List[str] = Field(description="Proof techniques used")

class MathGraphQuestion(BaseModel):
    """Graph-based mathematics question"""
    question_text: str = Field(description="Question about the graph or function")
    function_type: str = Field(description="Type of function (linear, quadratic, etc.)")
    graph_features: List[str] = Field(description="Key features to analyze")
    domain_range: dict = Field(description="Domain and range information")
    critical_points: List[str] = Field(description="Critical points of interest")
    interpretation: str = Field(description="Mathematical interpretation")
    topic: MathTopicType = Field(description="Mathematical topic")

class MathConstructionQuestion(BaseModel):
    """Geometric construction question"""
    question_text: str = Field(description="Construction problem statement")
    given_elements: List[str] = Field(description="Given geometric elements")
    to_construct: str = Field(description="What needs to be constructed")
    construction_steps: List[str] = Field(description="Steps for construction")
    tools_required: List[str] = Field(description="Geometric tools required")
    justification: str = Field(description="Mathematical justification")
    topic: MathTopicType = Field(description="Mathematical topic")

# Complete mathematics question set
class MathQuestionSet(BaseModel):
    """Complete set of mathematics questions with analysis"""
    document_id: str = Field(description="Source document identifier")
    generation_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Content analysis
    identified_topics: List[MathTopicType] = Field(description="Mathematical topics found")
    formulas_found: List[MathFormula] = Field(description="Formulas in content")
    theorems_properties: List[MathTheorem] = Field(description="Theorems and properties")
    definitions: List[MathDefinition] = Field(description="Mathematical definitions")
    methods_algorithms: List[MathMethod] = Field(description="Methods and algorithms")
    
    # Generated questions by type
    computational_questions: List[MathComputationalQuestion] = Field(default_factory=list)
    word_problems: List[MathWordProblem] = Field(default_factory=list)
    proof_questions: List[MathProofQuestion] = Field(default_factory=list)
    graph_questions: List[MathGraphQuestion] = Field(default_factory=list)
    construction_questions: List[MathConstructionQuestion] = Field(default_factory=list)
    
    # Quality metrics
    total_questions: int = Field(description="Total questions generated")
    topic_coverage: dict = Field(description="Questions per topic")
    difficulty_distribution: dict = Field(description="Questions per difficulty level")
    question_type_distribution: dict = Field(description="Questions per type")
    overall_quality_score: float = Field(ge=0, le=1, description="Overall quality score")
    
    @validator('overall_quality_score')
    def validate_quality_score(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Quality score must be between 0 and 1')
        return v

# Mathematics content analysis output
class MathContentAnalysis(BaseModel):
    """Comprehensive mathematics content analysis"""
    document_id: str = Field(description="Document identifier")
    analysis_timestamp: datetime = Field(default_factory=datetime.now)
    
    # Topic classification
    primary_topics: List[MathTopicType] = Field(description="Main mathematical topics")
    secondary_topics: List[MathTopicType] = Field(description="Secondary topics")
    topic_confidence: dict = Field(description="Confidence scores for each topic")
    topic_connections: dict = Field(description="Connections between topics")
    
    # Content categorization
    concept_types: List[MathConceptType] = Field(description="Types of concepts present")
    proof_content: bool = Field(description="Contains mathematical proofs")
    computational_content: bool = Field(description="Contains computational examples")
    application_examples: bool = Field(description="Contains real-world applications")
    visual_content: bool = Field(description="Contains graphs, diagrams, or figures")
    
    # Complexity assessment
    algebraic_complexity: float = Field(ge=0, le=1, description="Algebraic complexity (0-1)")
    geometric_complexity: float = Field(ge=0, le=1, description="Geometric complexity (0-1)")
    conceptual_depth: float = Field(ge=0, le=1, description="Conceptual depth (0-1)")
    recommended_grade_level: int = Field(ge=6, le=12, description="Recommended grade")
    
    # Extracted mathematical content
    key_formulas: List[MathFormula] = Field(description="Important formulas")
    important_theorems: List[MathTheorem] = Field(description="Theorems and properties")
    definitions: List[MathDefinition] = Field(description="Mathematical definitions")
    methods: List[MathMethod] = Field(description="Mathematical methods")
    
    # Learning structure
    prerequisite_topics: List[str] = Field(description="Required prior knowledge")
    learning_progression: List[str] = Field(description="Suggested learning sequence")
    assessment_focus: List[str] = Field(description="Key areas for assessment")
    
    @validator('algebraic_complexity', 'geometric_complexity', 'conceptual_depth')
    def validate_complexity(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Complexity scores must be between 0 and 1')
        return v
    
    @validator('recommended_grade_level')
    def validate_grade_level(cls, v):
        if not 6 <= v <= 12:
            raise ValueError('Grade level must be between 6 and 12')
        return v

# Mathematics curriculum alignment
class MathCurriculumAlignment(BaseModel):
    """Mathematics curriculum alignment analysis"""
    document_id: str = Field(description="Document identifier")
    
    # NCERT alignment
    ncert_class: int = Field(ge=6, le=12, description="NCERT class level")
    ncert_chapter: str = Field(description="Relevant NCERT chapter")
    ncert_topics: List[str] = Field(description="NCERT topics covered")
    ncert_learning_outcomes: List[str] = Field(description="NCERT learning outcomes")
    
    # Board alignment
    cbse_alignment: bool = Field(description="Aligns with CBSE syllabus")
    icse_alignment: bool = Field(description="Aligns with ICSE syllabus")
    state_board_alignment: bool = Field(description="Aligns with state boards")
    
    # Mathematical practices
    problem_solving_skills: List[str] = Field(description="Problem-solving skills developed")
    mathematical_reasoning: List[str] = Field(description="Reasoning skills addressed")
    mathematical_communication: List[str] = Field(description="Communication skills")
    mathematical_connections: List[str] = Field(description="Connections to other areas")
    
    # Assessment alignment
    assessment_objectives: List[str] = Field(description="Assessment objectives")
    bloom_levels: List[str] = Field(description="Bloom's taxonomy levels addressed")
    question_types_suitable: List[MathQuestionType] = Field(description="Suitable question types")
    
    # Quality indicators
    alignment_confidence: float = Field(ge=0, le=1, description="Alignment confidence")
    curriculum_coverage: float = Field(ge=0, le=1, description="Curriculum coverage percentage")
    enhancement_opportunities: List[str] = Field(description="Enhancement opportunities")

# Mathematics question quality assessment
class MathQuestionQuality(BaseModel):
    """Quality assessment for mathematics questions"""
    question_id: str = Field(description="Question identifier")
    question_type: MathQuestionType = Field(description="Type of mathematics question")
    
    # Mathematical quality metrics
    mathematical_accuracy: float = Field(ge=0, le=1, description="Mathematical accuracy score")
    solution_correctness: float = Field(ge=0, le=1, description="Solution correctness")
    conceptual_clarity: float = Field(ge=0, le=1, description="Conceptual clarity")
    difficulty_appropriateness: float = Field(ge=0, le=1, description="Difficulty appropriateness")
    
    # Mathematics-specific quality checks
    notation_correctness: bool = Field(description="Proper mathematical notation")
    logical_flow: bool = Field(description="Logical flow in solution")
    step_clarity: bool = Field(description="Clear solution steps")
    answer_reasonableness: bool = Field(description="Reasonable answer")
    
    # Pedagogical value
    curriculum_alignment: float = Field(ge=0, le=1, description="Curriculum alignment")
    skill_development: List[str] = Field(description="Mathematical skills developed")
    conceptual_understanding: float = Field(ge=0, le=1, description="Conceptual understanding promoted")
    
    # Engagement and accessibility
    real_world_relevance: float = Field(ge=0, le=1, description="Real-world relevance")
    student_accessibility: float = Field(ge=0, le=1, description="Student accessibility")
    cognitive_load: float = Field(ge=0, le=1, description="Appropriate cognitive load")
    
    # Overall assessment
    overall_quality: float = Field(ge=0, le=1, description="Overall quality score")
    quality_category: Literal["excellent", "good", "fair", "poor"] = Field(description="Quality category")
    strengths: List[str] = Field(description="Question strengths")
    improvement_areas: List[str] = Field(description="Areas for improvement")
    
    @validator('mathematical_accuracy', 'solution_correctness', 'conceptual_clarity',
              'difficulty_appropriateness', 'curriculum_alignment', 'conceptual_understanding',
              'real_world_relevance', 'student_accessibility', 'cognitive_load', 'overall_quality')
    def validate_scores(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Scores must be between 0 and 1')
        return v

# Mathematics learning analytics
class MathLearningAnalytics(BaseModel):
    """Learning analytics for mathematics content"""
    document_id: str = Field(description="Document identifier")
    
    # Learning pathway analysis
    prerequisite_chain: List[str] = Field(description="Chain of prerequisite concepts")
    learning_objectives: List[str] = Field(description="Specific learning objectives")
    competency_development: List[str] = Field(description="Mathematical competencies developed")
    
    # Difficulty progression
    difficulty_progression: List[float] = Field(description="Difficulty progression through content")
    cognitive_load_distribution: dict = Field(description="Cognitive load by section")
    scaffolding_opportunities: List[str] = Field(description="Opportunities for scaffolding")
    
    # Assessment insights
    formative_assessment_points: List[str] = Field(description="Formative assessment opportunities")
    summative_assessment_focus: List[str] = Field(description="Summative assessment focus areas")
    misconception_alerts: List[str] = Field(description="Potential misconception areas")
    
    # Personalization opportunities
    differentiation_strategies: List[str] = Field(description="Differentiation strategies")
    extension_activities: List[str] = Field(description="Extension activities for advanced learners")
    remediation_focus: List[str] = Field(description="Areas needing remediation support")