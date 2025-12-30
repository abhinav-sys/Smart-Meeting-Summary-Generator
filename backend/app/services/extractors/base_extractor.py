"""
Base extractor class with common functionality for evidence validation.
"""
from abc import ABC, abstractmethod
from typing import List, Any, Optional, TYPE_CHECKING
import re

if TYPE_CHECKING:
    from app.services.rag.rag_pipeline import RAGPipeline


class BaseExtractor(ABC):
    """Base class for all extractors with evidence validation."""
    
    def __init__(self, rag_pipeline: Optional["RAGPipeline"] = None):
        """
        Initialize base extractor.
        
        Args:
            rag_pipeline: Optional RAG pipeline for evidence retrieval
        """
        self.rag_pipeline = rag_pipeline
    
    def _get_rag_context(self, extraction_type: str, top_k: int = 5) -> str:
        """
        Get RAG-retrieved context for extraction.
        
        Args:
            extraction_type: Type of extraction (topics, decisions, etc.)
            top_k: Number of chunks to retrieve
            
        Returns:
            Combined text from retrieved chunks, or empty string if RAG not enabled
        """
        if not self.rag_pipeline:
            return ""
        
        try:
            # Check if pipeline is initialized
            if not hasattr(self.rag_pipeline, '_initialized') or not self.rag_pipeline._initialized:
                return ""
            
            results = self.rag_pipeline.get_chunks_for_extraction(extraction_type, top_k=top_k)
            if not results:
                return ""
            
            # Combine retrieved chunks
            chunk_texts = [result['chunk'].text for result in results if result.get('chunk')]
            if not chunk_texts:
                return ""
            
            return "\n\n".join(chunk_texts)
        except Exception as e:
            # If RAG fails, fall back to no RAG (graceful degradation)
            import logging
            logging.warning(f"RAG retrieval failed for {extraction_type}: {e}. Falling back to full transcript.")
            return ""
    
    def _find_chunk_for_evidence(self, evidence: str) -> Optional[dict]:
        """
        Find the chunk containing the evidence text.
        
        Args:
            evidence: Evidence text to find
            
        Returns:
            Dict with chunk_id and speaker, or None if not found
        """
        if not self.rag_pipeline:
            return None
        
        try:
            # Check if pipeline is initialized
            if not hasattr(self.rag_pipeline, '_initialized') or not self.rag_pipeline._initialized:
                return None
            
            # Search for chunk containing this evidence
            chunks = self.rag_pipeline.get_all_chunks()
            if not chunks:
                return None
            
            evidence_lower = evidence.lower().strip()
            if not evidence_lower:
                return None
            
            # Try exact match first, then partial match
            for chunk in chunks:
                if not chunk.text:
                    continue
                chunk_text_lower = chunk.text.lower()
                
                # Exact match (preferred)
                if evidence_lower in chunk_text_lower:
                    return {
                        'chunk_id': chunk.chunk_id,
                        'speaker': chunk.speaker
                    }
                
                # Partial match (if evidence is long enough)
                if len(evidence_lower) > 20:
                    # Check if most words from evidence appear in chunk
                    evidence_words = set(evidence_lower.split())
                    chunk_words = set(chunk_text_lower.split())
                    overlap = len(evidence_words & chunk_words)
                    if overlap >= len(evidence_words) * 0.7:  # 70% word overlap
                        return {
                            'chunk_id': chunk.chunk_id,
                            'speaker': chunk.speaker
                        }
        except Exception as e:
            # If chunk finding fails, return None (graceful degradation)
            import logging
            logging.debug(f"Failed to find chunk for evidence: {e}")
            pass
        
        return None
    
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

