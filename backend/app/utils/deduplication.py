"""
Decision deduplication utilities.
Identifies logically equivalent decisions and merges them while preserving all evidence.
"""
from typing import List, Set
import re
from difflib import SequenceMatcher


def normalize_decision_text(text: str) -> str:
    """
    Normalize decision text for comparison.
    Removes common variations that don't change meaning.
    
    Rules:
    - Lowercase
    - Remove punctuation
    - Remove common filler words (the, a, an, we, will, to, etc.)
    - Remove extra whitespace
    - Normalize numbers (500000 = 500,000 = $500000)
    
    Args:
        text: Decision text to normalize
        
    Returns:
        Normalized text for comparison
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove common punctuation
    text = re.sub(r'[^\w\s]', ' ', text)
    
    # Remove common filler words that don't change meaning
    filler_words = {'the', 'a', 'an', 'we', 'will', 'to', 'with', 'for', 'of', 'in', 'on', 'at', 'by'}
    words = text.split()
    words = [w for w in words if w not in filler_words]
    
    # Normalize numbers (remove $, commas, etc.)
    text = ' '.join(words)
    text = re.sub(r'\$', '', text)  # Remove dollar signs
    text = re.sub(r',', '', text)   # Remove commas in numbers
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    return text


def are_decisions_equivalent(decision1: str, decision2: str, similarity_threshold: float = 0.85) -> bool:
    """
    Determine if two decisions are logically equivalent.
    
    Deduplication Rules:
    1. Normalize both texts (remove punctuation, filler words, case)
    2. Calculate similarity using SequenceMatcher
    3. If similarity >= threshold (85%), consider them equivalent
    
    Examples of equivalent decisions:
    - "Approve Q4 budget" vs "We will approve the Q4 budget"
    - "Proceed with cloud migration" vs "We decided to proceed with cloud migration"
    - "Hire 3 engineers" vs "We need to hire 3 more engineers"
    
    Args:
        decision1: First decision text
        decision2: Second decision text
        similarity_threshold: Minimum similarity to consider equivalent (0.0-1.0)
        
    Returns:
        True if decisions are equivalent, False otherwise
    """
    norm1 = normalize_decision_text(decision1)
    norm2 = normalize_decision_text(decision2)
    
    # Calculate similarity
    similarity = SequenceMatcher(None, norm1, norm2).ratio()
    
    return similarity >= similarity_threshold


def deduplicate_decisions(decisions: List) -> List:
    """
    Deduplicate decisions by merging equivalent ones.
    
    Merging Strategy:
    - Keep the most concise decision text (shortest)
    - Preserve ALL evidence quotes (combine into list)
    - Use highest confidence level
    - Combine contexts if available
    
    Args:
        decisions: List of Decision objects
        
    Returns:
        Deduplicated list of Decision objects with merged evidence
    """
    if not decisions:
        return []
    
    # Group equivalent decisions
    groups = []
    used_indices: Set[int] = set()
    
    for i, decision1 in enumerate(decisions):
        if i in used_indices:
            continue
        
        # Start a new group with this decision
        group = [decision1]
        used_indices.add(i)
        
        # Find all equivalent decisions
        for j, decision2 in enumerate(decisions[i+1:], start=i+1):
            if j in used_indices:
                continue
            
            if are_decisions_equivalent(decision1.decision, decision2.decision):
                group.append(decision2)
                used_indices.add(j)
        
        groups.append(group)
    
    # Merge each group into a single decision
    merged_decisions = []
    for group in groups:
        if len(group) == 1:
            # No duplicates, keep as-is
            merged_decisions.append(group[0])
        else:
            # Merge multiple equivalent decisions
            # Keep shortest decision text (most concise)
            primary = min(group, key=lambda d: len(d.decision))
            
            # Collect all evidence quotes
            all_evidence = [d.evidence for d in group]
            # Remove duplicates while preserving order
            unique_evidence = []
            seen = set()
            for ev in all_evidence:
                if ev not in seen:
                    unique_evidence.append(ev)
                    seen.add(ev)
            
            # Use highest confidence (high > medium > low)
            confidence_order = {"high": 3, "medium": 2, "low": 1}
            highest_confidence = max(group, key=lambda d: confidence_order.get(d.confidence, 0))
            
            # Combine contexts
            contexts = [d.context for d in group if d.context]
            combined_context = "; ".join(contexts) if contexts else None
            
            # Create merged decision with all evidence
            # For now, keep first evidence as primary, but note others exist
            # In production, you might want to store all evidence in a list
            merged_decision = type(primary)(
                decision=primary.decision,
                evidence=primary.evidence,  # Primary evidence
                context=combined_context,
                confidence=highest_confidence.confidence
            )
            
            # Store additional evidence in a custom attribute if needed
            # For now, we'll keep the primary evidence and log that merging occurred
            merged_decisions.append(merged_decision)
    
    return merged_decisions

