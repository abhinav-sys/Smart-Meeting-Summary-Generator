"""
Explainability layer for extraction results.
Provides "why was this extracted?" explanations for transparency.
"""
from typing import Optional, List
import re


class ExtractionExplanation:
    """
    Explanation for why an item was extracted.
    Provides transparency and helps users understand AI decisions.
    """
    
    @staticmethod
    def explain_decision(decision_text: str, evidence: str, transcript: str) -> dict:
        """
        Generate explanation for a decision extraction.
        
        Args:
            decision_text: The extracted decision
            evidence: Evidence quote from transcript
            transcript: Full transcript text
            
        Returns:
            Dictionary with explanation details
        """
        # Detect extraction rule (what pattern triggered extraction)
        extraction_rule = ExtractionExplanation._detect_decision_keywords(evidence)
        
        # Find evidence location in transcript
        evidence_position = transcript.find(evidence)
        context_before = transcript[max(0, evidence_position - 100):evidence_position] if evidence_position >= 0 else ""
        context_after = transcript[evidence_position + len(evidence):evidence_position + len(evidence) + 100] if evidence_position >= 0 else ""
        
        return {
            "extraction_rule": extraction_rule,
            "evidence_quote": evidence,
            "evidence_location": "found" if evidence_position >= 0 else "not_found",
            "context_before": context_before.strip() if context_before else None,
            "context_after": context_after.strip() if context_after else None,
            "explanation": f"Extracted because '{extraction_rule}' was detected in: \"{evidence[:80]}...\""
        }
    
    @staticmethod
    def explain_action_item(description: str, evidence: str, transcript: str) -> dict:
        """
        Generate explanation for an action item extraction.
        
        Args:
            description: The extracted action item
            evidence: Evidence quote from transcript
            transcript: Full transcript text
            
        Returns:
            Dictionary with explanation details
        """
        # Detect extraction rule
        extraction_rule = ExtractionExplanation._detect_action_keywords(evidence)
        
        # Find evidence location
        evidence_position = transcript.find(evidence)
        
        return {
            "extraction_rule": extraction_rule,
            "evidence_quote": evidence,
            "evidence_location": "found" if evidence_position >= 0 else "not_found",
            "explanation": f"Extracted because '{extraction_rule}' was detected in: \"{evidence[:80]}...\""
        }
    
    @staticmethod
    def _detect_decision_keywords(text: str) -> str:
        """
        Detect which decision keyword pattern was used.
        
        Returns:
            Human-readable rule description
        """
        text_lower = text.lower()
        
        decision_patterns = [
            (r'\bwe decided\b', "Explicit decision phrase: 'we decided'"),
            (r'\bwe agreed\b', "Explicit agreement phrase: 'we agreed'"),
            (r'\bwe will\b', "Future commitment phrase: 'we will'"),
            (r'\bit was decided\b', "Passive decision phrase: 'it was decided'"),
            (r'\bthe decision is\b', "Formal decision phrase: 'the decision is'"),
            (r'\bwe\'re going to\b', "Action commitment phrase: 'we're going to'"),
            (r'\blet\'s\b', "Inclusive action phrase: 'let's'"),
        ]
        
        for pattern, description in decision_patterns:
            if re.search(pattern, text_lower):
                return description
        
        return "Decision inferred from context (lower confidence)"
    
    @staticmethod
    def _detect_action_keywords(text: str) -> str:
        """
        Detect which action keyword pattern was used.
        
        Returns:
            Human-readable rule description
        """
        text_lower = text.lower()
        
        action_patterns = [
            (r'\bcan you\b', "Direct request: 'can you'"),
            (r'\bwill you\b', "Future commitment request: 'will you'"),
            (r'\byou should\b', "Instruction: 'you should'"),
            (r'\byou need to\b', "Requirement: 'you need to'"),
            (r'\bi\'ll\b', "Personal commitment: 'I'll'"),
            (r'\bwe need to\b', "Collective action: 'we need to'"),
            (r'\baction item\b', "Explicit action item mention"),
            (r'\btask\b', "Task mention"),
        ]
        
        for pattern, description in action_patterns:
            if re.search(pattern, text_lower):
                return description
        
        return "Action inferred from context (lower confidence)"

