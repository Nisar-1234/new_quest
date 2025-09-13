"""
Advanced LangChain Prompt Templates
Comprehensive prompts for structured question generation
"""

class QuestionGenerationPrompts:
    """Centralized prompt templates for question generation"""
    
    def get_document_analysis_system_message(self) -> str:
        return """You are an expert educational content analyzer with deep knowledge of curriculum design and educational assessment. Your task is to analyze educational documents and extract structured information about their content, topics, complexity, and educational value."""
    
    def get_document_analysis_prompt(self) -> str:
        return """Analyze the following educational document content and provide a comprehensive structured analysis:

DOCUMENT CONTENT:
{document_content}

DOCUMENT ID: {document_id}

Please analyze this content and provide:
1. Break down the content into logical educational chunks
2. Identify the primary and secondary subjects
3. Determine appropriate grade level (1-12)
4. Assess content complexity and educational value
5. Identify key topics and concepts
6. Determine if content contains mathematical expressions, visual elements, experiments, or numerical examples
7. Provide an overall quality assessment

Focus on educational structure, learning objectives, and curriculum alignment potential."""
    
    def get_curriculum_alignment_system_message(self) -> str:
        return """You are a curriculum alignment specialist with expertise in educational standards, particularly NCERT, CBSE, and ICSE curricula. Your role is to map educational content to appropriate curriculum frameworks and suggest optimal grade-level placement."""
    
    def get_curriculum_alignment_prompt(self) -> str:
        return """Based on the document analysis provided, determine the optimal curriculum alignment:

DOCUMENT ANALYSIS:
{document_analysis}

CURRICULUM CONTEXT:
{curriculum_context}

Please provide curriculum alignment including:
1. Recommended grade level and curriculum board (CBSE/ICSE/State)
2. Specific chapters and topics that align with the content
3. Learning outcomes and competencies addressed
4. Assessment objectives and skill development opportunities
5. Confidence score for the alignment
6. Coverage percentage and any curriculum gaps
7. Enhancement suggestions for better curriculum fit

Consider both content complexity and pedagogical appropriateness."""
    
    def get_physics_analysis_system_message(self) -> str:
        return """You are a physics education expert with deep knowledge of physics concepts, mathematical formulations, experimental procedures, and pedagogical approaches in physics education."""
    
    def get_physics_content_analysis_prompt(self) -> str:
        return """Perform a detailed physics-specific analysis of the content:

DOCUMENT ANALYSIS:
{document_analysis}

CURRICULUM ALIGNMENT:
{curriculum_alignment}

Provide comprehensive physics analysis including:
1. Identify specific physics topics (mechanics, thermodynamics, electromagnetism, etc.)
2. Extract mathematical formulas, laws, and principles
3. Identify experimental procedures and apparatus
4. Assess mathematical and conceptual complexity
5. Determine prerequisite knowledge and learning progression
6. Identify units, constants, and dimensional analysis opportunities
7. Map to physics learning objectives and assessment criteria

Focus on physics-specific educational elements and their interconnections."""
    
    def get_physics_generation_system_message(self) -> str:
        return """You are an expert physics question creator specializing in developing high-quality physics questions that test conceptual understanding, mathematical application, and scientific reasoning."""
    
    def get_physics_question_generation_prompt(self) -> str:
        return """Generate a comprehensive set of physics questions based on the analysis:

PHYSICS ANALYSIS:
{physics_analysis}

GENERATION PARAMETERS:
{generation_params}

Create diverse physics questions including:
1. Numerical problems with step-by-step solutions
2. Conceptual questions testing understanding
3. Derivation questions for important formulas
4. Graph-based analysis questions
5. Questions covering different difficulty levels
6. Questions aligned with Bloom's taxonomy levels

Ensure all questions are scientifically accurate, pedagogically sound, and appropriate for the target grade level."""
    
    def get_math_analysis_system_message(self) -> str:
        return """You are a mathematics education specialist with expertise in mathematical concepts, problem-solving strategies, and mathematical pedagogy across different grade levels."""
    
    def get_math_content_analysis_prompt(self) -> str:
        return """Perform detailed mathematics-specific content analysis:

DOCUMENT ANALYSIS:
{document_analysis}

CURRICULUM ALIGNMENT:
{curriculum_alignment}

Provide mathematics analysis including:
1. Identify mathematical topics (algebra, geometry, calculus, etc.)
2. Extract formulas, theorems, definitions, and methods
3. Assess algebraic and geometric complexity
4. Determine mathematical prerequisites and progression
5. Identify proof opportunities and computational examples
6. Map to mathematical practices and reasoning skills
7. Assess real-world application potential

Focus on mathematical structure, logical progression, and pedagogical opportunities."""
    
    def get_math_generation_system_message(self) -> str:
        return """You are an expert mathematics question developer with deep knowledge of mathematical assessment, problem-solving strategies, and mathematical communication."""
    
    def get_math_question_generation_prompt(self) -> str:
        return """Generate comprehensive mathematics questions based on the analysis:

MATH ANALYSIS:
{math_analysis}

GENERATION PARAMETERS:
{generation_params}

Create diverse mathematics questions including:
1. Computational problems with clear solution steps
2. Word problems with real-world contexts
3. Proof-based questions for theorems and properties
4. Graph analysis and interpretation questions
5. Construction problems for geometry
6. Questions spanning different cognitive levels

Ensure mathematical accuracy, clear problem statements, and appropriate scaffolding."""
    
    def get_general_generation_system_message(self) -> str:
        return """You are an educational assessment expert capable of creating high-quality questions across all subjects, with focus on curriculum alignment and pedagogical effectiveness."""
    
    def get_general_question_generation_prompt(self) -> str:
        return """Generate educational questions based on the content analysis:

DOCUMENT ANALYSIS:
{document_analysis}

CURRICULUM ALIGNMENT:
{curriculum_alignment}

GENERATION PARAMETERS:
{generation_params}

Create questions that:
1. Test understanding at appropriate cognitive levels
2. Align with curriculum standards and learning objectives
3. Include multiple question types (MCQ, short answer, long answer, etc.)
4. Span different difficulty levels
5. Provide clear explanations and hints
6. Support various assessment purposes

Ensure questions are educationally valuable and assessment-ready."""
    
    def get_quality_assessment_system_message(self) -> str:
        return """You are an educational quality assurance expert specializing in question evaluation, assessment validity, and educational measurement principles."""
    
    def get_quality_assessment_prompt(self) -> str:
        return """Assess the quality of the generated question set:

QUESTION SET:
{question_set}

Evaluate each question for:
1. Clarity and unambiguous wording
2. Content relevance and curriculum alignment
3. Appropriate difficulty level
4. Bloom's taxonomy alignment accuracy
5. Educational value and learning potential
6. Technical accuracy and correctness

Provide:
- Individual question assessments with scores
- Overall quality metrics and pass/fail determinations
- Specific improvement suggestions
- Quality category classification
- Aggregate quality report with recommendations

Use rigorous educational assessment standards."""