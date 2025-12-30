"""
Transcript chunker that splits transcripts by speaker turns.

Chunks are created by:
1. Splitting transcript by speaker turns (e.g., "Speaker: text")
2. Merging adjacent turns into chunks of ~150-300 tokens
3. Assigning metadata (chunk_id, speaker, start_index, end_index)
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class TranscriptChunk:
    """Represents a chunk of transcript with metadata."""
    chunk_id: str
    speaker: Optional[str]
    text: str
    start_index: int
    end_index: int
    
    def to_dict(self) -> Dict:
        """Convert chunk to dictionary."""
        return {
            "chunk_id": self.chunk_id,
            "speaker": self.speaker,
            "text": self.text,
            "start_index": self.start_index,
            "end_index": self.end_index
        }


class TranscriptChunker:
    """
    Chunks transcripts by speaker turns into manageable segments.
    
    Strategy:
    - Split by speaker patterns (e.g., "Name:", "Name -", "Name:")
    - Merge adjacent turns into chunks of ~150-300 tokens
    - Preserve speaker information for traceability
    """
    
    # Common speaker patterns
    SPEAKER_PATTERNS = [
        r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*[:]\s*',  # "John: text"
        r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*[-]\s*',  # "John - text"
        r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*[.]\s*',  # "John. text"
    ]
    
    # Approximate tokens per word (conservative estimate)
    TOKENS_PER_WORD = 1.3
    MIN_CHUNK_TOKENS = 150
    MAX_CHUNK_TOKENS = 300
    
    def __init__(self, min_chunk_tokens: int = MIN_CHUNK_TOKENS, 
                 max_chunk_tokens: int = MAX_CHUNK_TOKENS):
        """
        Initialize chunker.
        
        Args:
            min_chunk_tokens: Minimum tokens per chunk
            max_chunk_tokens: Maximum tokens per chunk
        """
        self.min_chunk_tokens = min_chunk_tokens
        self.max_chunk_tokens = max_chunk_tokens
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (rough approximation)."""
        words = len(text.split())
        return int(words * self.TOKENS_PER_WORD)
    
    def _split_by_speakers(self, transcript: str) -> List[Dict[str, any]]:
        """
        Split transcript into speaker turns.
        
        Returns:
            List of dicts with 'speaker' and 'text' keys
        """
        lines = transcript.split('\n')
        turns = []
        current_speaker = None
        current_text = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Try to match speaker patterns
            matched = False
            for pattern in self.SPEAKER_PATTERNS:
                match = re.match(pattern, line)
                if match:
                    # Save previous turn if exists
                    if current_text:
                        turns.append({
                            'speaker': current_speaker,
                            'text': ' '.join(current_text)
                        })
                    
                    # Start new turn
                    current_speaker = match.group(1)
                    current_text = [line[match.end():].strip()]
                    matched = True
                    break
            
            if not matched:
                # Continuation of current turn
                if current_text:
                    current_text.append(line)
                else:
                    # No speaker identified yet, treat as continuation
                    current_text = [line]
        
        # Add final turn
        if current_text:
            turns.append({
                'speaker': current_speaker,
                'text': ' '.join(current_text)
            })
        
        return turns
    
    def chunk(self, transcript: str) -> List[TranscriptChunk]:
        """
        Chunk transcript into segments with metadata.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of TranscriptChunk objects with metadata
        """
        # Split by speakers
        turns = self._split_by_speakers(transcript)
        
        if not turns:
            # Fallback: chunk by sentences if no speaker pattern found
            return self._chunk_by_sentences(transcript)
        
        # Merge turns into chunks
        chunks = []
        current_chunk_text = []
        current_speaker = None
        current_start = 0
        chunk_id = 0
        
        for turn in turns:
            turn_text = turn['text']
            turn_speaker = turn['speaker']
            turn_tokens = self._estimate_tokens(turn_text)
            
            # If single turn exceeds max, split it
            if turn_tokens > self.max_chunk_tokens:
                # Save current chunk if exists
                if current_chunk_text:
                    chunk_text = ' '.join(current_chunk_text)
                    chunk_end = transcript.find(chunk_text) + len(chunk_text)
                    chunks.append(TranscriptChunk(
                        chunk_id=f"chunk_{chunk_id}",
                        speaker=current_speaker,
                        text=chunk_text,
                        start_index=current_start,
                        end_index=chunk_end
                    ))
                    chunk_id += 1
                    current_chunk_text = []
                
                # Split large turn by sentences
                sentences = re.split(r'([.!?]+\s+)', turn_text)
                # Recombine sentences with their punctuation
                combined_sentences = []
                for i in range(0, len(sentences), 2):
                    if i < len(sentences):
                        sentence = sentences[i] + (sentences[i+1] if i+1 < len(sentences) else '')
                        if sentence.strip():
                            combined_sentences.append(sentence.strip())
                
                sentence_chunk = []
                for sentence in combined_sentences:
                    if self._estimate_tokens(' '.join(sentence_chunk + [sentence])) > self.max_chunk_tokens:
                        if sentence_chunk:
                            chunk_text = ' '.join(sentence_chunk)
                            chunk_start = transcript.find(chunk_text, current_start) if current_start < len(transcript) else 0
                            chunk_end = chunk_start + len(chunk_text)
                            chunks.append(TranscriptChunk(
                                chunk_id=f"chunk_{chunk_id}",
                                speaker=turn_speaker,
                                text=chunk_text,
                                start_index=chunk_start,
                                end_index=chunk_end
                            ))
                            chunk_id += 1
                            current_start = chunk_end
                        sentence_chunk = [sentence]
                    else:
                        sentence_chunk.append(sentence)
                
                if sentence_chunk:
                    current_chunk_text = sentence_chunk
                    current_speaker = turn_speaker
                continue
            
            # Check if adding this turn would exceed max
            combined_text = ' '.join(current_chunk_text + [turn_text])
            combined_tokens = self._estimate_tokens(combined_text)
            
            if combined_tokens > self.max_chunk_tokens and current_chunk_text:
                # Save current chunk
                chunk_text = ' '.join(current_chunk_text)
                chunk_start = transcript.find(chunk_text, current_start) if current_start < len(transcript) else 0
                chunk_end = chunk_start + len(chunk_text)
                chunks.append(TranscriptChunk(
                    chunk_id=f"chunk_{chunk_id}",
                    speaker=current_speaker,
                    text=chunk_text,
                    start_index=chunk_start,
                    end_index=chunk_end
                ))
                chunk_id += 1
                current_start = chunk_end
                current_chunk_text = [turn_text]
                current_speaker = turn_speaker
            else:
                # Add to current chunk
                current_chunk_text.append(turn_text)
                if current_speaker is None:
                    current_speaker = turn_speaker
        
        # Add final chunk
        if current_chunk_text:
            chunk_text = ' '.join(current_chunk_text)
            chunk_start = transcript.find(chunk_text, current_start) if current_start < len(transcript) else 0
            chunk_end = chunk_start + len(chunk_text)
            chunks.append(TranscriptChunk(
                chunk_id=f"chunk_{chunk_id}",
                speaker=current_speaker,
                text=chunk_text,
                start_index=chunk_start,
                end_index=chunk_end
            ))
        
        return chunks
    
    def _chunk_by_sentences(self, transcript: str) -> List[TranscriptChunk]:
        """Fallback: chunk by sentences if no speaker pattern found."""
        sentences = re.split(r'([.!?]+\s+)', transcript)
        chunks = []
        current_chunk = []
        chunk_id = 0
        current_start = 0
        
        for i in range(0, len(sentences), 2):
            if i < len(sentences):
                sentence = sentences[i] + (sentences[i+1] if i+1 < len(sentences) else '')
                sentence = sentence.strip()
                if not sentence:
                    continue
                
                combined = ' '.join(current_chunk + [sentence])
                tokens = self._estimate_tokens(combined)
                
                if tokens > self.max_chunk_tokens and current_chunk:
                    chunk_text = ' '.join(current_chunk)
                    chunk_end = current_start + len(chunk_text)
                    chunks.append(TranscriptChunk(
                        chunk_id=f"chunk_{chunk_id}",
                        speaker=None,
                        text=chunk_text,
                        start_index=current_start,
                        end_index=chunk_end
                    ))
                    chunk_id += 1
                    current_start = chunk_end
                    current_chunk = [sentence]
                else:
                    current_chunk.append(sentence)
        
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(TranscriptChunk(
                chunk_id=f"chunk_{chunk_id}",
                speaker=None,
                text=chunk_text,
                start_index=current_start,
                end_index=current_start + len(chunk_text)
            ))
        
        return chunks

