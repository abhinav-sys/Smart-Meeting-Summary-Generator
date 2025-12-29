"""
Production-grade AI service with modular extraction architecture.
Uses separate extractors for each section to enable independent regeneration.
"""
import json
import os
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv
from openai import OpenAI

# Load .env file from backend directory
backend_dir = Path(__file__).parent.parent.parent
env_path = backend_dir / ".env"
if not env_path.exists():
    env_path = Path.cwd() / ".env"
if not env_path.exists():
    env_path = Path.cwd().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

from app.models.schemas import MeetingSummary, Topic, Decision, ActionItem, DeferredItem
from app.services.prompt_service import PromptService
from app.services.extractors.topic_extractor import TopicExtractor
from app.services.extractors.decision_extractor import DecisionExtractor
from app.services.extractors.action_item_extractor import ActionItemExtractor
from app.services.extractors.executive_summary_extractor import ExecutiveSummaryExtractor
from app.services.extractors.deferred_extractor import DeferredExtractor


class AIService:
    """
    Production-grade AI service with modular extraction architecture.
    
    Benefits of modular design:
    - Each section can be regenerated independently (cost savings)
    - Clear separation of concerns (testability)
    - Easy to add new extraction types
    - Evidence validation per extractor
    """
    
    def __init__(self, model: str = "gpt-4o-mini", api_key: Optional[str] = None):
        """
        Initialize AI service with extractors.
        
        Args:
            model: Model identifier (default: gpt-4o-mini for cost efficiency)
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        client_kwargs = {"api_key": self.api_key}
        self.client = OpenAI(**client_kwargs)
        self.prompt_service = PromptService()
        
        # Initialize extractors (modular architecture for independent regeneration)
        # Each extractor is independent, enabling partial regeneration and better error isolation
        # Hallucination safeguard: Evidence validation happens in each extractor
        self.executive_summary_extractor = ExecutiveSummaryExtractor(self)
        self.topic_extractor = TopicExtractor(self)
        self.decision_extractor = DecisionExtractor(self)
        self.deferred_extractor = DeferredExtractor(self)
        self.action_item_extractor = ActionItemExtractor(self)
    
    def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_tokens: int = 2000,
        require_json_object: bool = True
    ) -> str:
        """
        Make a call to the LLM with error handling.
        
        Args:
            system_prompt: System instructions
            user_prompt: User query
            temperature: Lower temperature for more deterministic output
            max_tokens: Maximum tokens in response
            require_json_object: If True, force JSON object format
            
        Returns:
            Model response text
        """
        try:
            params = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            if require_json_object:
                params["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**params)
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"AI service error: {str(e)}")
    
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON response with error handling."""
        try:
            cleaned = response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse AI response as JSON: {str(e)}\nResponse: {response[:200]}")
    
    def extract_summary(self, transcript: str) -> MeetingSummary:
        """
        Extract complete summary using modular extractors.
        
        Enterprise-grade extraction with:
        - Executive summary (2-3 bullets, plain business language)
        - Decision classification (decisions made vs deferred)
        - Evidence-first extraction (hallucination prevention)
        - Confidence alignment (high=direct quote, medium=implication, low=inference)
        
        This method uses separate extractors for each section, enabling:
        - Independent regeneration of sections (cost savings)
        - Better error isolation
        - Evidence validation per section
        
        Args:
            transcript: Raw meeting transcript text
            
        Returns:
            MeetingSummary object with extracted information and evidence
        """
        # Extract each section independently using dedicated extractors
        # This modular approach allows partial regeneration without affecting other sections
        # Order: Executive summary first (for CTO-level overview), then detailed sections
        
        # Hallucination safeguard: Each extractor validates evidence independently
        # If any extractor fails, we continue with others (error isolation)
        # Extract each section with error isolation
        # If one extractor fails, others continue (graceful degradation)
        # This ensures partial results are still returned even if some sections fail
        
        # Import logging at module level would be better, but keeping here for now
        import logging
        logger = logging.getLogger(__name__)
        
        # Extract each section with error isolation
        # If one extractor fails, others continue (graceful degradation)
        # This ensures partial results are still returned even if some sections fail
        try:
            executive_summary = self.executive_summary_extractor.extract(transcript)
        except Exception as e:
            # Log error but continue - don't fail entire extraction
            logger.warning(f"Executive summary extraction failed: {e}", exc_info=True)
            executive_summary = []
        
        try:
            topics = self.topic_extractor.extract(transcript)
        except Exception as e:
            logger.warning(f"Topic extraction failed: {e}", exc_info=True)
            topics = []
        
        try:
            decisions_made = self.decision_extractor.extract(transcript)
        except Exception as e:
            logger.warning(f"Decision extraction failed: {e}", exc_info=True)
            decisions_made = []
        
        try:
            deferred_items = self.deferred_extractor.extract(transcript)
        except Exception as e:
            logger.warning(f"Deferred items extraction failed: {e}", exc_info=True)
            deferred_items = []
        
        try:
            action_items = self.action_item_extractor.extract(transcript)
        except Exception as e:
            logger.warning(f"Action items extraction failed: {e}", exc_info=True)
            action_items = []
        
        return MeetingSummary(
            executive_summary=executive_summary,
            topics=topics,
            decisions_made=decisions_made,
            deferred_items=deferred_items,
            action_items=action_items
        )
    
    def extract_topics(self, transcript: str) -> List[Topic]:
        """
        Extract only topics. Used for partial regeneration.
        
        Benefits:
        - Cost: Only one API call instead of three
        - Control: User can regenerate just topics without affecting decisions/actions
        - Speed: Faster response time
        
        Args:
            transcript: Raw meeting transcript text
            
        Returns:
            List of Topic objects
        """
        return self.topic_extractor.extract(transcript)
    
    def extract_decisions(self, transcript: str) -> List[Decision]:
        """
        Extract only decisions. Used for partial regeneration.
        
        Args:
            transcript: Raw meeting transcript text
            
        Returns:
            List of Decision objects with evidence
        """
        return self.decision_extractor.extract(transcript)
    
    def extract_action_items(self, transcript: str) -> List[ActionItem]:
        """
        Extract only action items. Used for partial regeneration.
        
        Args:
            transcript: Raw meeting transcript text
            
        Returns:
            List of ActionItem objects with evidence
        """
        return self.action_item_extractor.extract(transcript)
    
    def extract_deferred_items(self, transcript: str) -> List[DeferredItem]:
        """
        Extract only deferred items. Used for partial regeneration.
        
        Args:
            transcript: Raw meeting transcript text
            
        Returns:
            List of DeferredItem objects with evidence
        """
        return self.deferred_extractor.extract(transcript)
