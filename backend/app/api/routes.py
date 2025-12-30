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
    - Optional RAG for evidence retrieval and grounding
    
    Args:
        input_data: MeetingInput containing transcript, optional meeting_id, and use_rag flag
        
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
        # RAG is optional and can be enabled via use_rag flag
        service = get_ai_service()
        summary = service.extract_summary(input_data.transcript, use_rag=input_data.use_rag)
        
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
        error_msg = str(e)
        if "API key" in error_msg or "invalid_api_key" in error_msg.lower() or "401" in error_msg or "your_openai_api_key" in error_msg.lower():
            if "your_openai_api_key" in error_msg.lower() or "your_ope" in error_msg.lower():
                error_display = "OpenAI API key is still set to placeholder value. Please edit backend/.env and replace 'your_openai_api_key_here' with your actual API key from https://platform.openai.com/api-keys"
            else:
                error_display = "OpenAI API key is missing or invalid. Please check your .env file."
        else:
            error_display = f"AI service error: {error_msg}"
        
        return SummaryResponse(
            success=False,
            error=error_display,
            processing_time_ms=(time.time() - start_time) * 1000
        )
    except Exception as e:
        # Generic errors - log full error but return user-friendly message
        import logging
        import traceback
        error_msg = str(e)
        error_type = type(e).__name__
        
        # Log full error with traceback
        logging.error(f"Unexpected error processing transcript: {error_type}: {error_msg}", exc_info=True)
        
        # Provide more helpful error messages for common issues
        if "API key" in error_msg or "OPENAI_API_KEY" in error_msg or "api_key" in error_msg.lower() or "invalid_api_key" in error_msg.lower() or "401" in error_msg:
            if "your_openai_api_key" in error_msg.lower() or "your_ope" in error_msg.lower():
                error_display = "OpenAI API key is still set to placeholder value. Please edit backend/.env and replace 'your_openai_api_key_here' with your actual API key from https://platform.openai.com/api-keys"
            else:
                error_display = "OpenAI API key is missing or invalid. Please check your .env file and ensure OPENAI_API_KEY is set correctly."
        elif "rate limit" in error_msg.lower() or "rate_limit" in error_msg.lower():
            error_display = "OpenAI API rate limit exceeded. Please try again later."
        elif "insufficient_quota" in error_msg.lower() or "quota" in error_msg.lower():
            error_display = "OpenAI API quota exceeded. Please check your account billing and credits."
        elif "authentication" in error_msg.lower() or "unauthorized" in error_msg.lower():
            error_display = "OpenAI API authentication failed. Please check your API key is correct."
        elif "connection" in error_msg.lower() or "timeout" in error_msg.lower():
            error_display = f"Connection error: {error_msg}. Please check your internet connection."
        elif "sentence-transformers" in error_msg.lower() or "faiss" in error_msg.lower() or "rag dependencies" in error_msg.lower():
            error_display = "RAG dependencies not installed. Install with: pip install sentence-transformers faiss-cpu. Note: RAG is optional - uncheck 'Use RAG' to use the system without it."
        else:
            # Show actual error in development mode for debugging
            error_display = f"Error ({error_type}): {error_msg}"
            # For production, you might want to use: "An unexpected error occurred. Please try again."
        
        return SummaryResponse(
            success=False,
            error=error_display,
            processing_time_ms=(time.time() - start_time) * 1000
        )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "meeting-summary-generator"}


@router.post("/debug/retrieved-chunks")
async def get_retrieved_chunks(input_data: MeetingInput):
    """
    Debug endpoint to view RAG-retrieved chunks for a transcript.
    
    This endpoint helps understand what chunks RAG retrieves for different extraction types.
    Useful for debugging and understanding RAG behavior.
    
    Args:
        input_data: MeetingInput with transcript and use_rag=True
        
    Returns:
        Dict with retrieved chunks for each extraction type
    """
    if not input_data.use_rag:
        raise HTTPException(
            status_code=400,
            detail="use_rag must be True to retrieve chunks"
        )
    
    is_valid, error_msg = validate_transcript(input_data.transcript)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    try:
        service = get_ai_service()
        
        # Initialize RAG
        service._initialize_rag_if_needed(input_data.transcript, use_rag=True)
        
        if not service.rag_pipeline:
            raise HTTPException(
                status_code=500,
                detail="RAG pipeline not initialized"
            )
        
        # Get chunks for each extraction type
        results = {}
        for extraction_type in ["topics", "decisions", "action_items", "deferred_items"]:
            chunks = service.rag_pipeline.get_chunks_for_extraction(extraction_type, top_k=5)
            results[extraction_type] = [
                {
                    "chunk_id": result['chunk'].chunk_id,
                    "speaker": result['chunk'].speaker,
                    "text": result['chunk'].text,
                    "score": result['score'],
                    "metadata": result['metadata']
                }
                for result in chunks
            ]
        
        return {
            "transcript_length": len(input_data.transcript),
            "total_chunks": len(service.rag_pipeline.get_all_chunks()),
            "retrieved_chunks": results
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving chunks: {str(e)}"
        )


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
            topics = service.extract_topics(request.transcript, use_rag=request.use_rag)
            return {
                "section": request.section,
                "data": [topic.model_dump() for topic in topics]
            }
        
        elif request.section == "decisions_made":
            decisions = service.extract_decisions(request.transcript, use_rag=request.use_rag)
            return {
                "section": request.section,
                "data": [decision.model_dump() for decision in decisions]
            }
        
        elif request.section == "deferred_items":
            deferred = service.extract_deferred_items(request.transcript, use_rag=request.use_rag)
            return {
                "section": request.section,
                "data": [item.model_dump() for item in deferred]
            }
        
        elif request.section == "action_items":
            action_items = service.extract_action_items(request.transcript, use_rag=request.use_rag)
            return {
                "section": request.section,
                "data": [item.model_dump() for item in action_items]
            }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error regenerating section: {str(e)}"
        )
