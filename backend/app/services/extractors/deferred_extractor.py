"""
Deferred items extractor - identifies items discussed but NOT decided, or explicitly deferred.
Examples: "let's not lock any dates", "we'll discuss this later", "no decision taken".
"""
from typing import List, TYPE_CHECKING
from app.models.schemas import DeferredItem
from app.services.extractors.base_extractor import BaseExtractor
from app.services.prompt_service import PromptService

if TYPE_CHECKING:
    from app.services.ai_service import AIService


class DeferredExtractor(BaseExtractor):
    """
    Extracts items that were discussed but NOT decided, or explicitly deferred.
    Critical for audit safety - separates decisions from non-decisions.
    """
    
    def __init__(self, ai_service: "AIService"):
        self.ai_service = ai_service
        self.prompt_service = PromptService()
    
    def extract(self, transcript: str) -> List[DeferredItem]:
        """
        Extract deferred items or items where no decision was taken.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of DeferredItem objects with evidence
        """
        prompt = self.prompt_service.get_deferred_items_prompt(transcript)
        
        response_text = self.ai_service._call_llm(
            system_prompt=self.prompt_service.SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.1,
            require_json_object=True
        )
        
        data = self.ai_service._parse_json_response(response_text)
        deferred_list = data.get("deferred_items", [])
        
        if not isinstance(deferred_list, list):
            return []
        
        deferred_items = []
        for item_data in deferred_list:
            if not isinstance(item_data, dict) or "item" not in item_data:
                continue
            
            evidence = item_data.get("evidence", "").strip()
            
            # CRITICAL: If no evidence provided, skip (hallucination prevention)
            if not evidence:
                continue
            
            # Validate evidence exists in transcript
            if not self.validate_evidence_in_transcript(evidence, transcript):
                continue
            
            deferred_item = DeferredItem(
                item=item_data["item"],
                evidence=evidence,
                reason=item_data.get("reason")
            )
            deferred_items.append(deferred_item)
        
        return deferred_items

