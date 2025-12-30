"""
Decision extractor with evidence-based extraction and hallucination prevention.
Includes deduplication and explainability.
"""
from typing import List, TYPE_CHECKING
from app.models.schemas import Decision
from app.services.extractors.base_extractor import BaseExtractor
from app.services.prompt_service import PromptService
from app.utils.deduplication import deduplicate_decisions
from app.utils.explainability import ExtractionExplanation

if TYPE_CHECKING:
    from app.services.ai_service import AIService


class DecisionExtractor(BaseExtractor):
    """Extracts decisions from meeting transcript with strict evidence requirements."""
    
    def __init__(self, ai_service: "AIService", rag_pipeline=None):
        super().__init__(rag_pipeline=rag_pipeline)
        self.ai_service = ai_service
        self.prompt_service = PromptService()
    
    def extract(self, transcript: str) -> List[Decision]:
        """
        Extract decisions from transcript.
        Only includes decisions with valid evidence quotes.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of Decision objects with evidence and confidence
        """
        # Get RAG context if enabled
        rag_context = self._get_rag_context("decisions", top_k=5)
        
        # Use RAG context if available, otherwise use full transcript
        context_for_prompt = rag_context if rag_context else transcript
        
        prompt = self.prompt_service.get_decisions_prompt(context_for_prompt)
        
        # Add RAG instruction if using RAG
        if rag_context:
            prompt = f"""IMPORTANT: You are working with RETRIEVED CHUNKS from the transcript, not the full transcript.
            
Retrieved chunks (use ONLY these):
{rag_context}

CRITICAL: Only extract decisions that are EXPLICITLY stated in the retrieved chunks above.
Do not infer or combine information from different chunks unless they are clearly related.
If a decision is not clearly stated in the retrieved chunks, do not include it.

{prompt}"""
        
        response_text = self.ai_service._call_llm(
            system_prompt=self.prompt_service.SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.1,
            require_json_object=True
        )
        
        data = self.ai_service._parse_json_response(response_text)
        decisions_list = data.get("decisions", [])
        
        if not isinstance(decisions_list, list):
            return []
        
        decisions = []
        for decision_data in decisions_list:
            if not isinstance(decision_data, dict) or "decision" not in decision_data:
                continue
            
            evidence = decision_data.get("evidence", "").strip()
            
            # CRITICAL: If no evidence provided, skip this decision (hallucination prevention)
            if not evidence:
                continue
            
            # Validate evidence exists in transcript
            if not self.validate_evidence_in_transcript(evidence, transcript):
                # Evidence not found - this might be hallucinated, skip it
                continue
            
            # Generate extraction explanation
            explanation = ExtractionExplanation.explain_decision(
                decision_data["decision"],
                evidence,
                transcript
            )
            
            # Align confidence with extraction method
            # High = direct quote/explicit confirmation, Medium = strong implication, Low = soft inference
            confidence = decision_data.get("confidence", "high")
            extraction_rule = explanation["extraction_rule"]
            
            # Hallucination safeguard: If extraction rule indicates inference but confidence is high, downgrade
            if "inferred" in extraction_rule.lower() and confidence == "high":
                confidence = "medium"  # Logical consistency fix - prevents "high confidence + inferred" contradiction
            
            # Find chunk metadata if RAG enabled
            chunk_metadata = self._find_chunk_for_evidence(evidence)
            
            decision = Decision(
                decision=decision_data["decision"],
                evidence=evidence,
                context=decision_data.get("context"),
                confidence=confidence,
                extraction_rule=extraction_rule,
                chunk_id=chunk_metadata['chunk_id'] if chunk_metadata else None,
                speaker=chunk_metadata['speaker'] if chunk_metadata else None
            )
            decisions.append(decision)
        
        # Deduplicate equivalent decisions
        # This merges logically equivalent decisions (e.g., "approve budget" vs "we will approve the budget")
        # while preserving all evidence quotes
        deduplicated = deduplicate_decisions(decisions)
        
        return deduplicated

