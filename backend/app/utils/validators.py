"""
Input validation utilities.
"""
from typing import Optional


def validate_transcript(transcript: str) -> tuple[bool, Optional[str]]:
    """
    Validate meeting transcript input.
    
    Enterprise-grade validation:
    - Checks for empty/null input
    - Validates minimum length
    - Enforces maximum length (DoS protection)
    - Basic content validation
    
    Args:
        transcript: Raw transcript text
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not transcript:
        return False, "Transcript cannot be empty"
    
    if not isinstance(transcript, str):
        return False, "Transcript must be a string"
    
    # Trim whitespace
    transcript = transcript.strip()
    
    if len(transcript) < 10:
        return False, "Transcript must be at least 10 characters long"
    
    # Basic sanity check - transcript should contain some words
    words = transcript.split()
    if len(words) < 3:
        return False, "Transcript must contain at least 3 words"
    
    # Check for extremely long transcripts (potential DoS protection)
    if len(transcript) > 100000:  # 100KB limit
        return False, "Transcript is too long (maximum 100,000 characters)"
    
    return True, None

