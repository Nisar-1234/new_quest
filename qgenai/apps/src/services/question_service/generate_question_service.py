"""
Advanced Question Generation Service
LangChain-powered question generation with structured output
"""

from typing import List, Dict, Any, Optional, Type
import asyncio
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from schemas import *
from utils.claude_connection import get_multi_model_manager
from utils.config_service import get_settings
from app_logging.logger_config import question_logger
from database_connection.database_connection import get_async_session
from utils.prompts import QuestionGenerationPrompts

class AdvancedQuestionGenerationService:
    """Advanced service for generating educational questions using LangChain"""
    
    def __init__(self):
        self.ai_manager = get_multi_model_manager()
        self.settings = get_settings()
        self.logger = question_logger
        self.prompts = QuestionGenerationPrompts()
    
    async def analyze_document_content(self, 
                                     document_content: str,
                                     document_id: str) -> DocumentAnalysis:
        """Analyze document content and extract educational structure"""
        
        self.logger.log_step(
            "Starting document content analysis",
            document_id=document_id,
            content_length=len(document_content)
        )
        
        try:
            # Use structured output for document analysis
            result = await self.ai_manager.generate_structured_output_with_fallback(
                prompt=self.prompts.get_document_analysis_prompt(),
                output_schema=DocumentAnalysis,
                system_message=self.prompts.get_document_analysis_system_message(),
                document_content=document_content,
                document_id=document_id
            )
            
            self.logger.log_step(
                "Document analysis completed",
                document_id=document_id,
                chunks_found=result.total_chunks,
                primary_subject=result.primary_subject,
                estimated_grade=result.estimated_grade_level
            )
            
            return result
            
        except Exception as e:
            self.logger.log_error(e, "analyze_document_content", document_id=document_id)
            raise
    
    async def align_with_curriculum(self,
                                   document_analysis: DocumentAnalysis,
                                   curriculum_context: Optional[Dict[str, Any]] = None) -> CurriculumAlignment:
        """Align document content with curriculum standards"""
        
        self.logger.log_step(
            "Starting curriculum alignment",
            document_id=document_analysis.document_id,
            primary_subject=document_analysis.primary_subject
        )
        
        try:
            # Prepare curriculum context
            if not curriculum_context:
                curriculum_context = {}
            
            result = await self.ai_manager.generate_structured_output_with_fallback(
                prompt=self.prompts.get_curriculum_alignment_prompt(),
                output_schema=CurriculumAlignment,
                system_message=self.prompts.get_curriculum_alignment_system_message(),
                document_analysis=document_analysis.dict(),
                curriculum_context=curriculum_context
            )
            
            self.logger.log_step(
                "Curriculum alignment completed",
                document_id=document_analysis.document_id,
                recommended_grade=result.recommended_grade,
                curriculum_board=result.curriculum_board,
                confidence=result.alignment_confidence
            )
            
            return result
            
        except Exception as e:
            self.logger.log_error(e, "align_with_curriculum", 
                                document_id=document_analysis.document_id)
            raise
    
    async def generate_questions_by_subject(self,
                                           document_analysis: DocumentAnalysis,
                                           curriculum_alignment: CurriculumAlignment,
                                           generation_params: Dict[str, Any]) -> UniversalQuestionSet:
        """Generate questions based on subject type"""
        
        subject = document_analysis.primary_subject
        
        self.logger.log_step(
            "Starting subject-specific question generation",
            document_id=document_analysis.document_id,
            subject=subject,
            generation_params=generation_params
        )
        
        try:
            # Route to subject-specific generation
            if subject == SubjectType.PHYSICS:
                return await self._generate_physics_questions(
                    document_analysis, curriculum_alignment, generation_params
                )
            elif subject == SubjectType.MATHEMATICS:
                return await self._generate_math_questions(
                    document_analysis, curriculum_alignment, generation_params
                )
            elif subject == SubjectType.CHEMISTRY:
                return await self._generate_chemistry_questions(
                    document_analysis, curriculum_alignment, generation_params
                )
            elif subject == SubjectType.BIOLOGY:
                return await self._generate_biology_questions(
                    document_analysis, curriculum_alignment, generation_params
                )
            else:
                return await self._generate_general_questions(
                    document_analysis, curriculum_alignment, generation_params
                )
                
        except Exception as e:
            self.logger.log_error(e, "generate_questions_by_subject",
                                document_id=document_analysis.document_id,
                                subject=subject)
            raise
    
    async def _generate_physics_questions(self,
                                        document_analysis: DocumentAnalysis,
                                        curriculum_alignment: CurriculumAlignment,
                                        generation_params: Dict[str, Any]) -> UniversalQuestionSet:
        """Generate physics-specific questions"""
        
        self.logger.log_step("Generating physics questions")
        
        # First, analyze physics content specifically
        physics_analysis = await self.ai_manager.generate_structured_output_with_fallback(
            prompt=self.prompts.get_physics_content_analysis_prompt(),
            output_schema=PhysicsContentAnalysis,
            system_message=self.prompts.get_physics_analysis_system_message(),
            document_analysis=document_analysis.dict(),
            curriculum_alignment=curriculum_alignment.dict()
        )
        
        # Generate physics questions
        physics_questions = await self.ai_manager.generate_structured_output_with_fallback(
            prompt=self.prompts.get_physics_question_generation_prompt(),
            output_schema=PhysicsQuestionSet,
            system_message=self.prompts.get_physics_generation_system_message(),
            physics_analysis=physics_analysis.dict(),
            generation_params=generation_params
        )
        
        # Convert to universal format
        universal_questions = self._convert_physics_to_universal(physics_questions)
        
        return UniversalQuestionSet(
            document_id=document_analysis.document_id,
            subject=SubjectType.PHYSICS,
            generation_parameters=generation_params,
            questions=universal_questions,
            total_questions=len(universal_questions),
            difficulty_distribution=self._calculate_difficulty_distribution(universal_questions),
            question_type_distribution=self._calculate_type_distribution(universal_questions),
            bloom_level_distribution=self._calculate_bloom_distribution(universal_questions),
            topic_coverage=self._calculate_topic_coverage(universal_questions),
            overall_quality_score=physics_questions.overall_quality_score,
            quality_metrics={},
            subject_specific_data=physics_questions.dict()
        )
    
    async def _generate_math_questions(self,
                                     document_analysis: DocumentAnalysis,
                                     curriculum_alignment: CurriculumAlignment,
                                     generation_params: Dict[str, Any]) -> UniversalQuestionSet:
        """Generate mathematics-specific questions"""
        
        self.logger.log_step("Generating mathematics questions")
        
        # Analyze math content specifically
        math_analysis = await self.ai_manager.generate_structured_output_with_fallback(
            prompt=self.prompts.get_math_content_analysis_prompt(),
            output_schema=MathContentAnalysis,
            system_message=self.prompts.get_math_analysis_system_message(),
            document_analysis=document_analysis.dict(),
            curriculum_alignment=curriculum_alignment.dict()
        )
        
        # Generate math questions
        math_questions = await self.ai_manager.generate_structured_output_with_fallback(
            prompt=self.prompts.get_math_question_generation_prompt(),
            output_schema=MathQuestionSet,
            system_message=self.prompts.get_math_generation_system_message(),
            math_analysis=math_analysis.dict(),
            generation_params=generation_params
        )
        
        # Convert to universal format
        universal_questions = self._convert_math_to_universal(math_questions)
        
        return UniversalQuestionSet(
            document_id=document_analysis.document_id,
            subject=SubjectType.MATHEMATICS,
            generation_parameters=generation_params,
            questions=universal_questions,
            total_questions=len(universal_questions),
            difficulty_distribution=self._calculate_difficulty_distribution(universal_questions),
            question_type_distribution=self._calculate_type_distribution(universal_questions),
            bloom_level_distribution=self._calculate_bloom_distribution(universal_questions),
            topic_coverage=self._calculate_topic_coverage(universal_questions),
            overall_quality_score=math_questions.overall_quality_score,
            quality_metrics={},
            subject_specific_data=math_questions.dict()
        )
    
    async def _generate_chemistry_questions(self,
                                          document_analysis: DocumentAnalysis,
                                          curriculum_alignment: CurriculumAlignment,
                                          generation_params: Dict[str, Any]) -> UniversalQuestionSet:
        """Generate chemistry-specific questions"""
        
        self.logger.log_step("Generating chemistry questions")
        
        # For now, use general question generation
        # TODO: Implement chemistry-specific schemas and prompts
        return await self._generate_general_questions(
            document_analysis, curriculum_alignment, generation_params
        )
    
    async def _generate_biology_questions(self,
                                        document_analysis: DocumentAnalysis,
                                        curriculum_alignment: CurriculumAlignment,
                                        generation_params: Dict[str, Any]) -> UniversalQuestionSet:
        """Generate biology-specific questions"""
        
        self.logger.log_step("Generating biology questions")
        
        # For now, use general question generation
        # TODO: Implement biology-specific schemas and prompts
        return await self._generate_general_questions(
            document_analysis, curriculum_alignment, generation_params
        )
    
    async def _generate_general_questions(self,
                                        document_analysis: DocumentAnalysis,
                                        curriculum_alignment: CurriculumAlignment,
                                        generation_params: Dict[str, Any]) -> UniversalQuestionSet:
        """Generate general educational questions"""
        
        self.logger.log_step("Generating general questions")
        
        result = await self.ai_manager.generate_structured_output_with_fallback(
            prompt=self.prompts.get_general_question_generation_prompt(),
            output_schema=UniversalQuestionSet,
            system_message=self.prompts.get_general_generation_system_message(),
            document_analysis=document_analysis.dict(),
            curriculum_alignment=curriculum_alignment.dict(),
            generation_params=generation_params
        )
        
        return result
    
    async def assess_question_quality(self,
                                    question_set: UniversalQuestionSet) -> QualityReport:
        """Assess the quality of generated questions"""
        
        self.logger.log_step(
            "Starting question quality assessment",
            question_set_id=question_set.document_id,
            total_questions=question_set.total_questions
        )
        
        try:
            result = await self.ai_manager.generate_structured_output_with_fallback(
                prompt=self.prompts.get_quality_assessment_prompt(),
                output_schema=QualityReport,
                system_message=self.prompts.get_quality_assessment_system_message(),
                question_set=question_set.dict()
            )
            
            self.logger.log_step(
                "Quality assessment completed",
                question_set_id=question_set.document_id,
                overall_score=result.overall_quality_score,
                pass_rate=result.pass_rate
            )
            
            return result
            
        except Exception as e:
            self.logger.log_error(e, "assess_question_quality",
                                question_set_id=question_set.document_id)
            raise
    
    async def complete_question_generation_pipeline(self,
                                                   document_content: str,
                                                   document_id: str,
                                                   generation_params: Dict[str, Any],
                                                   curriculum_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Complete end-to-end question generation pipeline"""
        
        pipeline_id = str(uuid.uuid4())
        
        self.logger.log_step(
            "Starting complete question generation pipeline",
            pipeline_id=pipeline_id,
            document_id=document_id
        )
        
        try:
            # Step 1: Document Analysis
            document_analysis = await self.analyze_document_content(
                document_content, document_id
            )
            
            # Step 2: Curriculum Alignment
            curriculum_alignment = await self.align_with_curriculum(
                document_analysis, curriculum_context
            )
            
            # Step 3: Question Generation
            question_set = await self.generate_questions_by_subject(
                document_analysis, curriculum_alignment, generation_params
            )
            
            # Step 4: Quality Assessment
            quality_report = await self.assess_question_quality(question_set)
            
            # Step 5: Filter questions based on quality
            filtered_questions = self._filter_by_quality(question_set, quality_report)
            
            pipeline_result = {
                "pipeline_id": pipeline_id,
                "document_analysis": document_analysis,
                "curriculum_alignment": curriculum_alignment,
                "question_set": filtered_questions,
                "quality_report": quality_report,
                "processing_metrics": {
                    "total_questions_generated": question_set.total_questions,
                    "questions_passed_quality": len(filtered_questions.questions),
                    "overall_quality_score": quality_report.overall_quality_score,
                    "processing_timestamp": datetime.now().isoformat()
                }
            }
            
            self.logger.log_question_generation(
                document_id=document_id,
                questions_count=len(filtered_questions.questions),
                quality_score=quality_report.overall_quality_score,
                pipeline_id=pipeline_id
            )
            
            return pipeline_result
            
        except Exception as e:
            self.logger.log_error(e, "complete_pipeline", 
                                pipeline_id=pipeline_id,
                                document_id=document_id)
            raise
    
    def _convert_physics_to_universal(self, physics_questions: PhysicsQuestionSet) -> List[UniversalQuestion]:
        """Convert physics questions to universal format"""
        universal_questions = []
        
        # Convert numerical questions
        for q in physics_questions.numerical_questions:
            universal_q = UniversalQuestion(
                question_id=str(uuid.uuid4()),
                question_text=q.question_text,
                question_type=QuestionType.NUMERICAL,
                subject=SubjectType.PHYSICS,
                topic=q.topic.value,
                difficulty_level=DifficultyLevel(q.difficulty_level),
                bloom_level=BloomLevel.APPLY,  # Default for numerical
                correct_answer=q.final_answer,
                explanation="\n".join(q.solution_steps),
                source_chunk_id="",
                estimated_time_minutes=10,
                learning_objectives=[]
            )
            universal_questions.append(universal_q)
        
        # Convert conceptual questions
        for q in physics_questions.conceptual_questions:
            universal_q = UniversalQuestion(
                question_id=str(uuid.uuid4()),
                question_text=q.question_text,
                question_type=QuestionType.SAQ,
                subject=SubjectType.PHYSICS,
                topic=q.topic.value,
                difficulty_level=DifficultyLevel.MEDIUM,
                bloom_level=BloomLevel.UNDERSTAND,
                correct_answer=q.sample_answer,
                explanation=q.sample_answer,
                source_chunk_id="",
                estimated_time_minutes=5,
                learning_objectives=q.key_concepts
            )
            universal_questions.append(universal_q)
        
        return universal_questions
    
    def _convert_math_to_universal(self, math_questions: MathQuestionSet) -> List[UniversalQuestion]:
        """Convert math questions to universal format"""
        universal_questions = []
        
        # Convert computational questions
        for q in math_questions.computational_questions:
            universal_q = UniversalQuestion(
                question_id=str(uuid.uuid4()),
                question_text=q.question_text,
                question_type=QuestionType.NUMERICAL,
                subject=SubjectType.MATHEMATICS,
                topic=q.topic.value,
                difficulty_level=DifficultyLevel(q.difficulty_level),
                bloom_level=BloomLevel.APPLY,
                correct_answer=q.final_answer,
                explanation="\n".join(q.solution_steps),
                source_chunk_id="",
                estimated_time_minutes=8,
                learning_objectives=q.skills_required
            )
            universal_questions.append(universal_q)
        
        # Convert word problems
        for q in math_questions.word_problems:
            universal_q = UniversalQuestion(
                question_id=str(uuid.uuid4()),
                question_text=q.question_text,
                question_type=QuestionType.LAQ,
                subject=SubjectType.MATHEMATICS,
                topic=q.topic.value,
                difficulty_level=DifficultyLevel.MEDIUM,
                bloom_level=BloomLevel.APPLY,
                correct_answer=q.final_answer,
                explanation="\n".join(q.solution_steps),
                source_chunk_id="",
                estimated_time_minutes=15,
                learning_objectives=q.life_skills
            )
            universal_questions.append(universal_q)
        
        return universal_questions
    
    def _filter_by_quality(self, question_set: UniversalQuestionSet, 
                          quality_report: QualityReport) -> UniversalQuestionSet:
        """Filter questions based on quality assessment"""
        
        quality_threshold = 0.7
        passed_question_ids = {
            assessment.question_id
            for assessment in quality_report.individual_assessments
            if assessment.passes_quality_check and assessment.overall_score >= quality_threshold
        }
        
        filtered_questions = [
            q for q in question_set.questions
            if q.question_id in passed_question_ids
        ]
        
        # Create new question set with filtered questions
        filtered_set = question_set.copy()
        filtered_set.questions = filtered_questions
        filtered_set.total_questions = len(filtered_questions)
        filtered_set.difficulty_distribution = self._calculate_difficulty_distribution(filtered_questions)
        filtered_set.question_type_distribution = self._calculate_type_distribution(filtered_questions)
        filtered_set.bloom_level_distribution = self._calculate_bloom_distribution(filtered_questions)
        
        return filtered_set
    
    def _calculate_difficulty_distribution(self, questions: List[UniversalQuestion]) -> Dict[str, int]:
        """Calculate difficulty distribution"""
        distribution = {"easy": 0, "medium": 0, "hard": 0}
        for q in questions:
            distribution[q.difficulty_level.value] += 1
        return distribution
    
    def _calculate_type_distribution(self, questions: List[UniversalQuestion]) -> Dict[str, int]:
        """Calculate question type distribution"""
        distribution = {}
        for q in questions:
            distribution[q.question_type.value] = distribution.get(q.question_type.value, 0) + 1
        return distribution
    
    def _calculate_bloom_distribution(self, questions: List[UniversalQuestion]) -> Dict[str, int]:
        """Calculate Bloom's taxonomy distribution"""
        distribution = {}
        for q in questions:
            distribution[q.bloom_level.value] = distribution.get(q.bloom_level.value, 0) + 1
        return distribution
    
    def _calculate_topic_coverage(self, questions: List[UniversalQuestion]) -> Dict[str, int]:
        """Calculate topic coverage distribution"""
        distribution = {}
        for q in questions:
            distribution[q.topic] = distribution.get(q.topic, 0) + 1
        return distribution

# Global service instance
question_generation_service = AdvancedQuestionGenerationService()

def get_question_generation_service() -> AdvancedQuestionGenerationService:
    """Get the global question generation service instance"""
    return question_generation_service