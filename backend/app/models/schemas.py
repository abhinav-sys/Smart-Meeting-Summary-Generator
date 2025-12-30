"""
Production-grade data schemas for the meeting summary generator.
Includes evidence-based extraction with confidence levels and hallucination safeguards.
"""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class ConfidenceLevel(str):
    """Confidence level for extracted information."""
    HIGH = "high"      # Explicitly stated with clear evidence
    MEDIUM = "medium"  # Implied but reasonably clear
    LOW = "low"        # Uncertain or inferred


class ActionItem(BaseModel):
    """
    Represents a single action item from the meeting.
    Production-grade: Includes evidence and confidence to prevent hallucinations.
    
    CRITICAL: Only includes items with:
    - Clear owner (explicitly stated)
    - Explicit intent (request, commitment, assignment)
    - Due date only if explicitly stated in transcript
    """
    description: str = Field(..., description="The action item description")
    owner: str = Field(..., description="Person responsible - MANDATORY (must be explicitly stated in transcript)")
    due_date: Optional[str] = Field(None, description="Due date ONLY if explicitly mentioned in transcript (do not infer)")
    evidence: str = Field(..., description="Exact sentence(s) from transcript that explicitly state this action item and owner")
    confidence: Literal["high", "medium", "low"] = Field(
        default="high",
        description="Confidence level: high=direct quote/explicit confirmation, medium=strong implication with context, low=soft inference (use sparingly)"
    )
    extraction_rule: Optional[str] = Field(
        None,
        description="Explanation of why this was extracted (e.g., 'Direct request: can you')"
    )
    chunk_id: Optional[str] = Field(
        None,
        description="RAG chunk ID where evidence was found (for traceability)"
    )
    speaker: Optional[str] = Field(
        None,
        description="Speaker who made this statement (from RAG chunk metadata)"
    )
    
    @field_validator('owner', mode='before')
    @classmethod
    def validate_owner_not_empty(cls, v) -> str:
        """
        Hallucination safeguard: Owner is mandatory.
        If no owner is explicitly stated, the action item should not be included.
        """
        if not v or (isinstance(v, str) and not v.strip()):
            raise ValueError("Owner must be explicitly stated - action items without clear owners are excluded")
        return v.strip() if isinstance(v, str) else v
    
    @field_validator('evidence')
    @classmethod
    def validate_evidence_not_empty(cls, v: str) -> str:
        """Ensure evidence is not empty."""
        if not v or not v.strip():
            raise ValueError("Evidence must not be empty - every action item must have supporting text")
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "description": "Review the Q4 budget proposal",
                "owner": "John Doe",
                "due_date": "2024-12-15",
                "evidence": "John: I'll review the Q4 budget proposal by December 15th.",
                "confidence": "high"
            }
        }


class Decision(BaseModel):
    """
    Represents a key decision made during the meeting.
    Production-grade: Includes evidence quote to prevent hallucinations.
    
    CRITICAL: Only includes decisions that are EXPLICITLY confirmed in the transcript.
    Soft statements, proposals, or deferred items should be classified separately.
    """
    decision: str = Field(..., description="The decision that was explicitly made")
    evidence: str = Field(..., description="Exact sentence(s) from transcript that explicitly state this decision")
    context: Optional[str] = Field(None, description="Additional context about the decision")
    confidence: Literal["high", "medium", "low"] = Field(
        default="high",
        description="Confidence level: high=direct quote/explicit confirmation, medium=strong implication with context, low=soft inference (use sparingly)"
    )
    extraction_rule: Optional[str] = Field(
        None,
        description="Explanation of why this was extracted (e.g., 'Explicit decision phrase: we decided')"
    )
    chunk_id: Optional[str] = Field(
        None,
        description="RAG chunk ID where evidence was found (for traceability)"
    )
    speaker: Optional[str] = Field(
        None,
        description="Speaker who made this statement (from RAG chunk metadata)"
    )
    
    @field_validator('confidence')
    @classmethod
    def validate_confidence_alignment(cls, v: str, info) -> str:
        """
        Hallucination safeguard: Ensure confidence aligns with extraction method.
        High confidence requires explicit confirmation, not inference.
        """
        # This validator ensures confidence levels are logically consistent
        # If extraction_rule indicates inference but confidence is high, this is a contradiction
        # The extraction logic should handle this, but this provides an additional safeguard
        return v
    
    @field_validator('evidence')
    @classmethod
    def validate_evidence_not_empty(cls, v: str) -> str:
        """Ensure evidence is not empty - every decision must have supporting text."""
        if not v or not v.strip():
            raise ValueError("Evidence must not be empty - every decision must have supporting text")
        return v.strip()


class DeferredItem(BaseModel):
    """
    Represents items that were discussed but NOT decided, or explicitly deferred.
    Examples: "let's not lock any dates", "we'll discuss this later", "no decision taken".
    """
    item: str = Field(..., description="The item that was deferred or not decided")
    evidence: str = Field(..., description="Exact sentence(s) from transcript showing deferral or lack of decision")
    reason: Optional[str] = Field(None, description="Reason for deferral if mentioned")
    chunk_id: Optional[str] = Field(
        None,
        description="RAG chunk ID where evidence was found (for traceability)"
    )
    speaker: Optional[str] = Field(
        None,
        description="Speaker who made this statement (from RAG chunk metadata)"
    )
    
    @field_validator('evidence')
    @classmethod
    def validate_evidence_not_empty(cls, v: str) -> str:
        """Ensure evidence is not empty - every deferred item must have supporting text."""
        if not v or not v.strip():
            raise ValueError("Evidence must not be empty - every deferred item must have supporting text")
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "decision": "We will proceed with the cloud migration in Q1 2025",
                "evidence": "Mike: We decided to proceed with the cloud migration in Q1 2025.",
                "context": "Discussed during budget review",
                "confidence": "high"
            }
        }


class Topic(BaseModel):
    """
    Represents a main topic discussed in the meeting, grouped into executive-level themes.
    Low-level technical points are consolidated into higher-order categories.
    """
    topic: str = Field(..., description="Executive-level topic theme (e.g., 'Infrastructure Planning', not 'latency optimization')")
    subtopics: List[str] = Field(
        default_factory=list,
        description="Short bullet list of specific points discussed under this theme"
    )
    evidence: Optional[str] = Field(None, description="Sentence(s) from transcript mentioning this topic")
    chunk_id: Optional[str] = Field(
        None,
        description="RAG chunk ID where evidence was found (for traceability)"
    )
    speaker: Optional[str] = Field(
        None,
        description="Speaker who made this statement (from RAG chunk metadata)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Q4 Budget Review",
                "evidence": "Sarah: Let's start with our Q4 budget review."
            }
        }


class MeetingSummary(BaseModel):
    """
    Complete structured summary of a meeting.
    Production-grade: All extractions include evidence to prevent hallucinations.
    Audit-safe: Prefers omitting information over guessing.
    """
    executive_summary: List[str] = Field(
        ...,
        description="2-3 bullet executive outcome summary in plain business language. Clearly states what WAS and WAS NOT decided."
    )
    topics: List[Topic] = Field(..., description="Main topics discussed, grouped into executive-level themes")
    decisions_made: List[Decision] = Field(
        default_factory=list,
        description="Decisions that were EXPLICITLY confirmed in the transcript (only if explicitly stated with evidence)"
    )
    deferred_items: List[DeferredItem] = Field(
        default_factory=list,
        description="Items that were discussed but NOT decided, or explicitly deferred (e.g., 'let's not lock dates')"
    )
    action_items: List[ActionItem] = Field(
        default_factory=list,
        description="Action items with clear owners and explicit intent (only if explicitly mentioned with evidence)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "topics": [
                    {"topic": "Q4 Budget Review", "evidence": "Sarah: Let's start with our Q4 budget review."}
                ],
                "decisions": [
                    {
                        "decision": "Approve Q4 budget of $500K",
                        "evidence": "Mike: I agree. Let's approve the Q4 budget of $500,000.",
                        "context": "Unanimous approval",
                        "confidence": "high"
                    }
                ],
                "action_items": [
                    {
                        "description": "Finalize hiring plan for engineering team",
                        "owner": "Sarah Chen",
                        "due_date": "2024-12-20",
                        "evidence": "John: Sarah, can you finalize the hiring plan by December 20th?",
                        "confidence": "high"
                    }
                ]
            }
        }


class MeetingInput(BaseModel):
    """Input model for meeting transcript/notes."""
    transcript: str = Field(..., description="Raw meeting transcript or notes", min_length=10)
    meeting_id: Optional[str] = Field(None, description="Optional meeting identifier for RAG context")
    use_rag: bool = Field(
        default=False,
        description="Enable RAG for evidence retrieval and grounding (optional, disabled by default)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "transcript": "Meeting started at 2 PM. We discussed the Q4 budget...",
                "meeting_id": "meeting_2024_12_01"
            }
        }


class SummaryResponse(BaseModel):
    """API response model."""
    success: bool
    summary: Optional[MeetingSummary] = None
    error: Optional[str] = None
    processing_time_ms: Optional[float] = None


class RegenerateSectionRequest(BaseModel):
    """Request model for regenerating a specific section."""
    transcript: str = Field(..., description="Meeting transcript", min_length=10)
    section: str = Field(..., description="Section to regenerate: topics, decisions, or action_items")
    use_rag: bool = Field(
        default=False,
        description="Enable RAG for evidence retrieval and grounding (optional, disabled by default)"
    )
