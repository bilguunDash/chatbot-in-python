"""
Service for managing similar questions
"""
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from repositories.question_repository import QuestionRepository
from repositories.simular_repository import SimularRepository
from schemas import QuestionDTO, QuestionClient
from utils.similarity_utils import calculate_comprehensive_similarity, preprocess_text
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

SIMILARITY_THRESHOLD = 0.6
HIGH_SIMILARITY_THRESHOLD = 0.6


class SimilarQuestionResult:
    def __init__(self, question_id: UUID, question_text: str, answer: str, similarity: float):
        self.question_id = question_id
        self.question_text = question_text
        self.answer = answer
        self.similarity = similarity


class SimularService:
    def __init__(self, db: Session):
        self.question_repo = QuestionRepository(db)
        self.simular_repo = SimularRepository(db)
        self.db = db
    
    def create(self, req: QuestionDTO) -> QuestionClient:
        """Create new question and find similar questions"""
        logger.info(f"Creating new question: {req.question}")
        
        # Create new question
        client = QuestionClient(
            id=req.id if req.id else UUID(),
            question=req.question,
            answer=req.answer,
            created_date=datetime.utcnow()
        )
        inserted_client = self.question_repo.create(client)
        
        logger.info(f"Question inserted with ID: {inserted_client.id}")
        
        try:
            # Get all existing questions
            existing_questions = self.question_repo.get_all()
            
            # Find and insert similar questions
            self._insert_similar_questions_for_new_question(
                inserted_client.id,
                inserted_client.question,
                existing_questions
            )
            
            logger.info(f"Similar questions processing completed for question ID: {inserted_client.id}")
        except Exception as e:
            logger.error(f"Error processing similar questions: {e}", exc_info=True)
        
        return inserted_client
    
    def _insert_similar_questions_for_new_question(
        self,
        new_question_id: UUID,
        new_question_text: str,
        existing_questions: List[QuestionClient]
    ):
        """Find and insert similar questions for new question"""
        if not new_question_id or not new_question_text or not existing_questions:
            logger.info("Ижил төстэй question оруулах параметрүүд буруу байна.")
            return
        
        logger.info(f"Үүнтэй төстэй questions хайж олох: {new_question_text}")
        
        # Filter out the new question itself
        filtered_questions = [q for q in existing_questions if q.id != new_question_id]
        
        # Find similar questions
        similar_questions = self._find_similar_questions(new_question_text, filtered_questions)
        
        # Filter by high similarity threshold
        high_similarity_questions = [
            s for s in similar_questions 
            if s.similarity >= HIGH_SIMILARITY_THRESHOLD
        ]
        
        logger.info(f"Found {len(high_similarity_questions)} questions with similarity >= {HIGH_SIMILARITY_THRESHOLD}")
        
        inserted_count = 0
        
        if high_similarity_questions:
            # Get best match (already sorted by similarity)
            best_match = high_similarity_questions[0]
            
            try:
                # Insert similarity record
                self.simular_repo.create(new_question_id, best_match.question_id, best_match.similarity)
                
                # Update answer if best match has answer
                self._insert_answer_to_question(new_question_id, best_match)
                
                inserted_count += 1
                logger.info(
                    f"Inserted BEST match: {new_question_text} -> {best_match.question_text} "
                    f"(score: {best_match.similarity:.4f}) with answer"
                )
                
                # Log other high similarity questions
                for other in high_similarity_questions[1:]:
                    logger.info(
                        f"Skipped other high similarity: {new_question_text} -> "
                        f"{other.question_text} (score: {other.similarity:.4f})"
                    )
            except Exception as e:
                logger.error(f"Error inserting similarity record: {e}", exc_info=True)
        else:
            logger.info(f"No questions found with similarity >= {HIGH_SIMILARITY_THRESHOLD}")
        
        logger.info(
            f"Inserted {inserted_count} best similarity question relationship "
            f"(threshold: {HIGH_SIMILARITY_THRESHOLD})"
        )
    
    def _find_similar_questions(
        self,
        new_question_text: str,
        existing_questions: List[QuestionClient]
    ) -> List[SimilarQuestionResult]:
        """Find similar questions"""
        results = []
        
        for existing_question in existing_questions:
            if not existing_question.question:
                continue
            
            # Calculate similarity
            similarity = calculate_comprehensive_similarity(
                new_question_text,
                existing_question.question
            )
            
            # Add if above threshold and not identical
            if similarity >= SIMILARITY_THRESHOLD and new_question_text != existing_question.question:
                results.append(SimilarQuestionResult(
                    existing_question.id,
                    existing_question.question,
                    existing_question.answer or "",
                    similarity
                ))
        
        # Sort by similarity (descending)
        results.sort(key=lambda x: x.similarity, reverse=True)
        
        return results
    
    def _insert_answer_to_question(self, question_id: UUID, best_match: SimilarQuestionResult):
        """Insert answer from best match to question"""
        try:
            if best_match.answer:
                current_question = self.question_repo.find_by_id(question_id)
                if current_question:
                    current_question.answer = best_match.answer
                    self.question_repo.update(current_question)
                    logger.info(f"Updated question answer: {question_id} -> {best_match.answer}")
                else:
                    logger.warning(f"Question not found for ID: {question_id}")
            else:
                logger.warning(f"Best match question has no answer: {best_match.question_id}")
        except Exception as e:
            logger.error(f"Error updating question answer: {e}", exc_info=True)

