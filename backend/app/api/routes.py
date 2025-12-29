"""
Production-grade API routes with modular extraction support.
Enables independent section regeneration for cost and control benefits.
"""
import time
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.models.schemas import (
    MeetingInput, SummaryResponse, RegenerateSectionRequest,
    Topic, Decision, ActionItem, DeferredItem
)
from app.services.ai_service import AIService
from app.utils.validators import validate_transcript

router = APIRouter()

# Initialize AI service (in production, use dependency injection)
ai_service = None


def get_ai_service() -> AIService:
    """Get or initialize AI service singleton."""
    global ai_service
    if ai_service is None:
        try:
            ai_service = AIService()
        except ValueError as e:
            raise ValueError(
                f"{str(e)}\n\n"
                "Please create a .env file in the backend directory with:\n"
                "OPENAI_API_KEY=your_api_key_here"
            )
    return ai_service


@router.options("/summarize")
async def options_summarize():
    """Handle CORS preflight requests."""
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        }
    )


@router.post("/summarize", response_model=SummaryResponse)
async def summarize_meeting(input_data: MeetingInput) -> SummaryResponse:
    """
    Generate structured summary from meeting transcript.
    
    Uses modular extractors for each section, enabling:
    - Evidence-based extraction (prevents hallucinations)
    - Independent section regeneration
    - Better error isolation
    
    Args:
        input_data: MeetingInput containing transcript and optional meeting_id
        
    Returns:
        SummaryResponse with extracted summary (all sections include evidence)
    """
    start_time = time.time()
    
    # Validate input
    is_valid, error_msg = validate_transcript(input_data.transcript)
    if not is_valid:
        return SummaryResponse(
            success=False,
            error=error_msg,
            processing_time_ms=(time.time() - start_time) * 1000
        )
    
    try:
        # Extract summary using modular extractors
        # Each section is extracted independently with evidence validation
        service = get_ai_service()
        summary = service.extract_summary(input_data.transcript)
        
        processing_time = (time.time() - start_time) * 1000
        
        return SummaryResponse(
            success=True,
            summary=summary,
            processing_time_ms=processing_time
        )
    
    except ValueError as e:
        # Validation errors - return user-friendly message
        return SummaryResponse(
            success=False,
            error=f"Validation error: {str(e)}",
            processing_time_ms=(time.time() - start_time) * 1000
        )
    except RuntimeError as e:
        # AI service errors (e.g., API key issues)
        return SummaryResponse(
            success=False,
            error=f"AI service error: {str(e)}",
            processing_time_ms=(time.time() - start_time) * 1000
        )
    except Exception as e:
        # Generic errors - log full error but return user-friendly message
        import logging
        logging.error(f"Unexpected error processing transcript: {e}", exc_info=True)
        return SummaryResponse(
            success=False,
            error="An unexpected error occurred while processing the transcript. Please try again.",
            processing_time_ms=(time.time() - start_time) * 1000
        )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "meeting-summary-generator"}


@router.post("/summarize/regenerate-section")
async def regenerate_section(request: RegenerateSectionRequest):
    """
    Regenerate a specific section of the summary independently.
    
    Benefits of partial regeneration:
    1. Cost: Only one API call instead of regenerating all sections
    2. Control: User can refine one section without affecting others
    3. Speed: Faster response time
    4. Isolation: Errors in one section don't affect others
    
    Architecture:
    - Uses dedicated extractors for each section
    - Evidence validation ensures no hallucinations
    - Other sections remain unchanged
    
    Args:
        request: RegenerateSectionRequest with transcript and section name
        
    Returns:
        Regenerated section data with evidence
    """
    if request.section not in ["topics", "decisions_made", "deferred_items", "action_items"]:
        raise HTTPException(
            status_code=400,
            detail="Section must be one of: topics, decisions_made, deferred_items, action_items"
        )
    
    is_valid, error_msg = validate_transcript(request.transcript)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    try:
        service = get_ai_service()
        
        # Use dedicated extractors for independent regeneration
        # This ensures proper isolation - regenerating one section doesn't affect others
        if request.section == "topics":
            topics = service.extract_topics(request.transcript)
            return {
                "section": request.section,
                "data": [topic.model_dump() for topic in topics]
            }
        
        elif request.section == "decisions_made":
            decisions = service.extract_decisions(request.transcript)
            return {
                "section": request.section,
                "data": [decision.model_dump() for decision in decisions]
            }
        
        elif request.section == "deferred_items":
            deferred = service.extract_deferred_items(request.transcript)
            return {
                "section": request.section,
                "data": [item.model_dump() for item in deferred]
            }
        
        elif request.section == "action_items":
            action_items = service.extract_action_items(request.transcript)
            return {
                "section": request.section,
                "data": [item.model_dump() for item in action_items]
            }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error regenerating section: {str(e)}"
        )
