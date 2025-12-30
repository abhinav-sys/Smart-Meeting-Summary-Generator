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
    
    def __init__(self, ai_service: "AIService", rag_pipeline=None):
        super().__init__(rag_pipeline=rag_pipeline)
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
        # Get RAG context if enabled
        rag_context = self._get_rag_context("deferred_items", top_k=5)
        
        # Use RAG context if available, otherwise use full transcript
        context_for_prompt = rag_context if rag_context else transcript
        
        prompt = self.prompt_service.get_deferred_items_prompt(context_for_prompt)
        
        # Add RAG instruction if using RAG
        if rag_context:
            prompt = f"""IMPORTANT: You are working with RETRIEVED CHUNKS from the transcript, not the full transcript.
            
Retrieved chunks (use ONLY these):
{rag_context}

CRITICAL: Only extract deferred items that are EXPLICITLY stated in the retrieved chunks above.
Do not infer or combine information from different chunks unless they are clearly related.

{prompt}"""
        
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
            
            # Find chunk metadata if RAG enabled
            chunk_metadata = self._find_chunk_for_evidence(evidence)
            
            deferred_item = DeferredItem(
                item=item_data["item"],
                evidence=evidence,
                reason=item_data.get("reason"),
                chunk_id=chunk_metadata['chunk_id'] if chunk_metadata else None,
                speaker=chunk_metadata['speaker'] if chunk_metadata else None
            )
            deferred_items.append(deferred_item)
        
        return deferred_items

