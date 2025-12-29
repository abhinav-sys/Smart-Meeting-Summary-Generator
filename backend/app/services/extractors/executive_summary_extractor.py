"""
Executive summary extractor - generates 2-3 bullet executive outcome summary.
Plain business language, clearly states what WAS and WAS NOT decided.
"""
from typing import List, TYPE_CHECKING
from app.services.extractors.base_extractor import BaseExtractor
from app.services.prompt_service import PromptService

if TYPE_CHECKING:
    from app.services.ai_service import AIService


class ExecutiveSummaryExtractor(BaseExtractor):
    """
    Extracts executive-level outcome summary.
    Critical for CTO-level trust - provides clear, audit-safe summary.
    """
    
    def __init__(self, ai_service: "AIService"):
        self.ai_service = ai_service
        self.prompt_service = PromptService()
    
    def extract(self, transcript: str) -> List[str]:
        """
        Extract executive summary as 2-3 bullet points.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of 2-3 bullet point strings in plain business language
        """
        prompt = self.prompt_service.get_executive_summary_prompt(transcript)
        
        response_text = self.ai_service._call_llm(
            system_prompt=self.prompt_service.SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.1,
            require_json_object=True
        )
        
        data = self.ai_service._parse_json_response(response_text)
        summary_bullets = data.get("executive_summary", [])
        
        if not isinstance(summary_bullets, list):
            return []
        
        # Validate and clean bullets
        cleaned_bullets = []
        for bullet in summary_bullets:
            if isinstance(bullet, str) and bullet.strip():
                cleaned_bullets.append(bullet.strip())
        
        # Ensure we have 2-3 bullets (prefer 3, but allow 2 if transcript is short)
        # If we have more than 3, take the first 3 (most important)
        # If we have less than 2, return what we have (better than nothing)
        if len(cleaned_bullets) >= 2:
            return cleaned_bullets[:3]  # Max 3 bullets
        elif len(cleaned_bullets) == 1:
            return cleaned_bullets  # Single bullet is acceptable
        else:
            # Fallback: Return empty list if no bullets extracted
            return []

