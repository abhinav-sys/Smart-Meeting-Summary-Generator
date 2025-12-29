"""
Topic extractor with evidence-based extraction.
"""
from typing import List, TYPE_CHECKING
from app.models.schemas import Topic
from app.services.extractors.base_extractor import BaseExtractor
from app.services.prompt_service import PromptService

if TYPE_CHECKING:
    from app.services.ai_service import AIService


class TopicExtractor(BaseExtractor):
    """Extracts main topics from meeting transcript with evidence."""
    
    def __init__(self, ai_service: "AIService"):
        self.ai_service = ai_service
        self.prompt_service = PromptService()
    
    def extract(self, transcript: str) -> List[Topic]:
        """
        Extract topics from transcript.
        
        Args:
            transcript: Raw meeting transcript
            
        Returns:
            List of Topic objects with evidence
        """
        prompt = self.prompt_service.get_topics_prompt(transcript)
        
        response_text = self.ai_service._call_llm(
            system_prompt=self.prompt_service.SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.1,
            require_json_object=True
        )
        
        data = self.ai_service._parse_json_response(response_text)
        topics_list = data.get("topics", [])
        
        if not isinstance(topics_list, list):
            return []
        
        # Convert to Topic objects with evidence and subtopics
        topics = []
        for topic_data in topics_list:
            if isinstance(topic_data, dict):
                # Extract subtopics (consolidated technical points)
                subtopics = topic_data.get("subtopics", [])
                if isinstance(subtopics, str):
                    subtopics = [subtopics]
                elif not isinstance(subtopics, list):
                    subtopics = []
                
                topic = Topic(
                    topic=topic_data.get("topic", ""),
                    subtopics=subtopics,
                    evidence=topic_data.get("evidence")
                )
            else:
                # Simple string topic (backward compatibility)
                topic = Topic(topic=str(topic_data), subtopics=[], evidence=None)
            
            if topic.topic:
                topics.append(topic)
        
        return topics

