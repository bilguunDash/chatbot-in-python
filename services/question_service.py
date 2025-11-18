"""
Service for question similarity operations
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from repositories.question_repository import QuestionRepository
from repositories.simular_repository import SimularRepository
from schemas import SimularsDTO, SimularResponseDTO, SimilarQuestionItem, QuestionClient
from utils.similarity_utils import (
    calculate_comprehensive_similarity,
    preprocess_text,
    is_valid_input
)
from config import settings
import logging

logger = logging.getLogger(__name__)


class QuestionSimilarity:
    def __init__(self, question: QuestionClient, similarity: float):
        self.question = question
        self.similarity = similarity


class QuestionService:
    def __init__(self, db: Session):
        self.question_repo = QuestionRepository(db)
        self.simular_repo = SimularRepository(db)
        self.db = db
    
    def get_all_similar_questions(self, req: SimularsDTO) -> SimularResponseDTO:
        """Get similar questions based on input"""
        logger.info(f"Input question: '{req.question}'")
        
        if not is_valid_input(req.question):
            return self._create_empty_response(req.question, "Invalid or empty question provided")
        
        # Preprocess input
        processed_input = preprocess_text(req.question)
        
        # Get all questions from database
        all_questions = self.question_repo.get_all()
        
        if not all_questions:
            return self._create_empty_response(req.question, "No questions in database")
        
        logger.info(f"Total questions to check: {len(all_questions)}")
        
        # Calculate similarities
        similarities = self._calculate_enhanced_similarities(processed_input, all_questions)
        
        if not similarities:
            return self._create_empty_response(req.question, "No similar questions found")
        
        # Resolve parameters
        threshold = self._resolve_threshold(req.question)
        top_k = self._resolve_top_k(req.top_k)
        margin = self._resolve_margin(req.margin)
        
        # Filter by threshold
        above_threshold = [s for s in similarities if s.similarity >= threshold]
        
        if not above_threshold:
            return self._create_empty_response(req.question, "No similar questions above threshold found")
        
        # Top-K slice
        top_k_list = sorted(above_threshold, key=lambda x: x.similarity, reverse=True)[:top_k]
        
        # Margin rule: select best with tiebreakers if needed
        selected_best = self._select_best_with_tiebreakers(processed_input, top_k_list)
        
        if not selected_best:
            return self._create_empty_response(req.question, "No similar questions above threshold found")
        
        logger.info(f"BEST MATCH SELECTED: '{selected_best.question.question}' - score: {selected_best.similarity:.4f}")
        
        # Create response with single best match
        return self._create_response(req, selected_best)
    
    def _calculate_enhanced_similarities(
        self, 
        input_question: str, 
        all_questions: List[QuestionClient]
    ) -> List[QuestionSimilarity]:
        """Calculate enhanced similarities"""
        results = []
        
        for question in all_questions:
            if not question.question or not question.question.strip():
                continue
            
            processed_candidate = preprocess_text(question.question)
            similarity = calculate_comprehensive_similarity(input_question, processed_candidate)
            
            # Dynamic threshold
            dynamic_threshold = self._calculate_dynamic_threshold(input_question, similarity)
            
            if similarity >= dynamic_threshold:
                results.append(QuestionSimilarity(question, similarity))
        
        # Sort by similarity
        results.sort(key=lambda x: x.similarity, reverse=True)
        
        logger.info(f"Total checked: {len(all_questions)}, Above threshold: {len(results)}")
        
        return results
    
    def _calculate_dynamic_threshold(self, input_question: str, base_similarity: float) -> float:
        """Calculate dynamic threshold based on input characteristics"""
        threshold = settings.similarity_threshold if settings.similarity_threshold > 0 else 0.6
        
        length = len(input_question)
        if length <= 10:
            threshold = max(threshold, 0.6)
        elif length <= 20:
            threshold = max(threshold, 0.55)
        elif length <= 50:
            threshold = max(threshold, 0.6)
        
        if base_similarity > 0.8:
            threshold = max(threshold, 0.7)
        
        return threshold
    
    def _resolve_threshold(self, input_question: str) -> float:
        """Resolve threshold for input question"""
        threshold = settings.similarity_threshold if settings.similarity_threshold > 0 else 0.6
        length = len(input_question) if input_question else 0
        
        if length <= 10:
            threshold = max(threshold, 0.6)
        elif length <= 20:
            threshold = max(threshold, 0.55)
        elif length <= 50:
            threshold = max(threshold, 0.6)
        
        return threshold
    
    def _resolve_top_k(self, requested_top_k: Optional[int]) -> int:
        """Resolve top K value"""
        tk = requested_top_k if requested_top_k and requested_top_k > 0 else settings.similarity_top_k
        return min(max(tk, 1), 10)
    
    def _resolve_margin(self, requested_margin: Optional[float]) -> float:
        """Resolve margin value"""
        m = requested_margin if requested_margin and requested_margin >= 0 else settings.similarity_margin
        return min(max(m, 0.0), 0.5)
    
    def _select_best_with_tiebreakers(
        self, 
        processed_input: str, 
        candidates: List[QuestionSimilarity]
    ) -> Optional[QuestionSimilarity]:
        """Select best match with tiebreakers"""
        if not candidates:
            return None
        
        if len(candidates) < 2:
            return candidates[0]
        
        best = candidates[0]
        second = candidates[1]
        margin = settings.similarity_margin
        
        # If best is not sufficiently better, use tiebreakers
        if (best.similarity - second.similarity) < margin:
            # 1) Check if any candidate contains the full input
            for qs in candidates:
                q = preprocess_text(qs.question.question)
                if processed_input and processed_input in q:
                    return qs
            
            # 2) Prefer candidates with non-empty answers
            with_answer = [qs for qs in candidates if qs.question.answer]
            if with_answer:
                return with_answer[0]
        
        return best
    
    def _create_response(self, req: SimularsDTO, best_match: QuestionSimilarity) -> SimularResponseDTO:
        """Create response with best match"""
        item = SimilarQuestionItem(
            id=best_match.question.id,
            question=best_match.question.question,
            answer=best_match.question.answer or "",
            similarity=round(best_match.similarity, 4)
        )
        
        return SimularResponseDTO(
            input_question=req.question,
            total_matches=1,
            similar_questions=[item]
        )
    
    def _create_empty_response(self, input_question: str, message: str) -> SimularResponseDTO:
        """Create empty response"""
        logger.info(f"Empty response: {message}")
        return SimularResponseDTO(
            input_question=input_question,
            total_matches=0,
            similar_questions=[]
        )

