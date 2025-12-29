"""
Base extractor class with common functionality for evidence validation.
"""
from abc import ABC, abstractmethod
from typing import List, Any
import re


class BaseExtractor(ABC):
    """Base class for all extractors with evidence validation."""
    
    def validate_evidence_in_transcript(self, evidence: str, transcript: str) -> bool:
        """
        Validate that evidence quote exists in the transcript.
        Uses fuzzy matching to handle minor variations.
        
        Args:
            evidence: The evidence quote to validate
            transcript: The full transcript text
            
        Returns:
            True if evidence is found (or close match), False otherwise
        """
        if not evidence or not evidence.strip():
            return False
        
        # Normalize both strings for comparison
        evidence_normalized = self._normalize_text(evidence)
        transcript_normalized = self._normalize_text(transcript)
        
        # Check for exact match (case-insensitive)
        if evidence_normalized in transcript_normalized:
            return True
        
        # Check for partial match (at least 70% of words match)
        evidence_words = set(evidence_normalized.split())
        if len(evidence_words) == 0:
            return False
        
        # Try to find a sentence in transcript that contains most evidence words
        transcript_sentences = re.split(r'[.!?]\s+', transcript_normalized)
        for sentence in transcript_sentences:
            sentence_words = set(sentence.split())
            if len(sentence_words) == 0:
                continue
            overlap = len(evidence_words & sentence_words)
            similarity = overlap / len(evidence_words)
            if similarity >= 0.7:  # 70% word overlap
                return True
        
        return False
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison.
        Removes extra whitespace, converts to lowercase.
        Preserves punctuation for better matching.
        
        Args:
            text: Text to normalize
            
        Returns:
            Normalized text string
        """
        if not text:
            return ""
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace (normalize multiple spaces to single space)
        text = ' '.join(text.split())
        return text
    
    @abstractmethod
    def extract(self, transcript: str) -> List[Any]:
        """
        Extract information from transcript.
        Must be implemented by subclasses.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of extracted items with evidence
        """
        pass

