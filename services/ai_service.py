"""
AI Service for chat operations using OpenAI
"""
from openai import OpenAI
from services.question_service import QuestionService
from schemas import SimularsDTO, ChatResponse
from config import settings
import re
import logging

logger = logging.getLogger(__name__)


class AiService:
    def __init__(self, question_service: QuestionService):
        self.question_service = question_service
        self.client = OpenAI(api_key=settings.openai_api_key)
    
    def chat(self, req: SimularsDTO) -> ChatResponse:
        """Process chat request"""
        # Get similar questions
        sim_response = self.question_service.get_all_similar_questions(req)
        
        final_answer = ""
        
        if sim_response.similar_questions and len(sim_response.similar_questions) > 0:
            # Best match → answer
            best_match = sim_response.similar_questions[0]
            answer = best_match.answer
            similarity = best_match.similarity
            
            # Enhance with GPT in Mongolian
            prompt = (
                f"Та монгол хэл дээр хариулах ёстой. Хэрэглэгч асуусан: {req.question}\n"
                f"Өгөгдлийн сангийн хариу: {answer}\n"
                f"Ижил төстэй байдлын хувь: {similarity * 100:.1f}%\n\n"
                f"Энэ хариуг монгол хэлээр хүнтэй ярилцаж байгаа мэт байгалийн, эелдэг, тодорхой болгоод дахин бичнэ үү. "
                f"Анхаарах зүйл: зөвхөн байгаа мэдээллийг ашиглаж, нэмэлт мэдээлэл нэмэхгүйгээр, "
                f"хэрэглэгчийн асуултад шууд хариулах ёстой. Хариу нь монгол хэл дээр байх ёстой."
            )
            
            try:
                response = self.client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=settings.openai_temperature
                )
                gpt_response = response.choices[0].message.content
                
                final_answer = self._format_response(gpt_response) if gpt_response and gpt_response.strip() else answer
            except Exception as e:
                logger.error(f"Error calling OpenAI: {e}", exc_info=True)
                final_answer = answer
        else:
            # Fallback - no match found
            fallback = "Уучлаарай, таны асуултад тохирсон мэдээлэл олдсонгүй."
            prompt = (
                f"Та монгол хэл дээр хариулах ёстой. Хэрэглэгч асуусан: {req.question}\n"
                f"Өгөгдлийн сангаас тохирох хариу олдсонгүй.\n\n"
                f"Энэ асуултад монгол хэлээр эелдэг, хүнтэй ярилцаж байгаа мэт хариулна уу. "
                f"Хэрэглэгчид мэдээлэл олдохгүй байгаагийн талаар уучлалт гуйж, "
                f"өөр асуулт асуухыг санал болгоно уу. Хариу нь монгол хэл дээр байх ёстой."
            )
            
            try:
                response = self.client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=settings.openai_temperature
                )
                gpt_response = response.choices[0].message.content
                
                final_answer = self._format_response(gpt_response) if gpt_response and gpt_response.strip() else fallback
            except Exception as e:
                logger.error(f"Error calling OpenAI: {e}", exc_info=True)
                final_answer = fallback
        
        answer_map = {
            "content": final_answer,
            "type": "text",
            "length": len(final_answer)
        }
        
        return ChatResponse(prompt=req.question, answer=answer_map)
    
    def _format_response(self, response: str) -> str:
        """Format response text"""
        if not response or not response.strip():
            return ""
        
        # Clean whitespace
        cleaned = re.sub(r'\s+', ' ', response).strip()
        
        # Format code blocks
        formatted = cleaned.replace('```c', '\n```c\n').replace('```', '\n```\n')
        formatted = re.sub(r'([.!?])\s+', r'\1\n', formatted)
        
        # Format code block content
        pattern = re.compile(r'(```c)(.*?)(```)', re.DOTALL)
        
        def format_code_block(match):
            code_block = match.group(2)
            code_block = code_block.replace(';', ';\n')
            code_block = code_block.replace('{', '{\n')
            code_block = code_block.replace('}', '\n}\n')
            code_block = re.sub(r'\n\s+', '\n', code_block).strip()
            return f"{match.group(1)}\n{code_block}\n{match.group(3)}"
        
        formatted = pattern.sub(format_code_block, formatted)
        
        return formatted.strip()

