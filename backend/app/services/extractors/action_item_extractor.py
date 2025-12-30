"""
Action item extractor with evidence-based extraction and hallucination prevention.
Includes explainability.
"""
from typing import List, TYPE_CHECKING
from app.models.schemas import ActionItem
from app.services.extractors.base_extractor import BaseExtractor
from app.services.prompt_service import PromptService
from app.utils.explainability import ExtractionExplanation

if TYPE_CHECKING:
    from app.services.ai_service import AIService


class ActionItemExtractor(BaseExtractor):
    """Extracts action items from meeting transcript with strict evidence requirements."""
    
    def __init__(self, ai_service: "AIService", rag_pipeline=None):
        super().__init__(rag_pipeline=rag_pipeline)
        self.ai_service = ai_service
        self.prompt_service = PromptService()
    
    def extract(self, transcript: str) -> List[ActionItem]:
        """
        Extract action items from transcript.
        Only includes items with valid evidence quotes.
        Owner and due_date are only included if explicitly stated.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of ActionItem objects with evidence and confidence
        """
        # Get RAG context if enabled
        rag_context = self._get_rag_context("action_items", top_k=5)
        
        # Use RAG context if available, otherwise use full transcript
        context_for_prompt = rag_context if rag_context else transcript
        
        prompt = self.prompt_service.get_action_items_prompt(context_for_prompt)
        
        # Add RAG instruction if using RAG
        if rag_context:
            prompt = f"""IMPORTANT: You are working with RETRIEVED CHUNKS from the transcript, not the full transcript.
            
Retrieved chunks (use ONLY these):
{rag_context}

CRITICAL: Only extract action items that are EXPLICITLY stated in the retrieved chunks above.
Do not infer or combine information from different chunks unless they are clearly related.
If an action item is not clearly stated in the retrieved chunks, do not include it.

{prompt}"""
        
        response_text = self.ai_service._call_llm(
            system_prompt=self.prompt_service.SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.1,
            require_json_object=True
        )
        
        data = self.ai_service._parse_json_response(response_text)
        action_items_list = data.get("action_items", [])
        
        if not isinstance(action_items_list, list):
            return []
        
        action_items = []
        for item_data in action_items_list:
            if not isinstance(item_data, dict) or "description" not in item_data:
                continue
            
            evidence = item_data.get("evidence", "").strip()
            
            # CRITICAL: If no evidence provided, skip this action item (hallucination prevention)
            if not evidence:
                continue
            
            # Validate evidence exists in transcript
            if not self.validate_evidence_in_transcript(evidence, transcript):
                # Evidence not found - this might be hallucinated, skip it
                continue
            
            # CRITICAL: Owner is now MANDATORY - skip if not explicitly stated
            owner = item_data.get("owner", "").strip() if item_data.get("owner") else None
            if not owner:
                # Hallucination safeguard: Action items without explicit owners are excluded
                continue
            
            # Validate that evidence contains owner (hallucination safeguard)
            # Note: Owner might be in a different sentence, so we check if owner name appears in evidence
            # This is a conservative check - if owner is not mentioned in evidence at all, it's suspicious
            evidence_lower = evidence.lower()
            owner_lower = owner.lower()
            # Split owner name to check for first/last name separately (e.g., "Sarah Chen" might appear as "Sarah" or "Chen")
            owner_parts = [part for part in owner_lower.split() if len(part) > 2]  # Only check parts > 2 chars (filter out "Mr", "Ms", etc.)
            
            if not owner_parts:
                # No valid name parts found - skip this item
                continue
            
            # Check if at least one name part appears in evidence
            owner_found = any(part in evidence_lower for part in owner_parts)
            if not owner_found:
                # Owner name not found in evidence - might be hallucinated, skip it
                # Hallucination safeguard: Evidence should mention the owner
                continue
            
            # Generate extraction explanation
            explanation = ExtractionExplanation.explain_action_item(
                item_data["description"],
                evidence,
                transcript
            )
            
            # Align confidence with extraction method
            # High = direct quote with explicit owner, Medium = strong implication, Low = soft inference
            confidence = item_data.get("confidence", "high")
            extraction_rule = explanation["extraction_rule"]
            
            # Hallucination safeguard: If extraction rule indicates inference but confidence is high, downgrade
            if "inferred" in extraction_rule.lower() and confidence == "high":
                confidence = "medium"  # Logical consistency fix
            
            # Find chunk metadata if RAG enabled
            chunk_metadata = self._find_chunk_for_evidence(evidence)
            
            action_item = ActionItem(
                description=item_data["description"],
                owner=owner,  # MANDATORY - validated above
                due_date=item_data.get("due_date"),  # None if not explicitly stated
                evidence=evidence,
                confidence=confidence,
                extraction_rule=extraction_rule,
                chunk_id=chunk_metadata['chunk_id'] if chunk_metadata else None,
                speaker=chunk_metadata['speaker'] if chunk_metadata else None
            )
            action_items.append(action_item)
        
        return action_items

