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
    
    def __init__(self, ai_service: "AIService", rag_pipeline=None):
        super().__init__(rag_pipeline=rag_pipeline)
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
        # Get RAG context if enabled
        rag_context = self._get_rag_context("topics", top_k=5)
        
        # Use RAG context if available, otherwise use full transcript
        context_for_prompt = rag_context if rag_context else transcript
        
        prompt = self.prompt_service.get_topics_prompt(context_for_prompt)
        
        # Add RAG instruction if using RAG
        if rag_context:
            prompt = f"""IMPORTANT: You are working with RETRIEVED CHUNKS from the transcript, not the full transcript.
            
Retrieved chunks (use ONLY these):
{rag_context}

CRITICAL: Only extract topics that are mentioned in the retrieved chunks above.
Do not infer or combine information from different chunks unless they are clearly related.

{prompt}"""
        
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
                
                # Find chunk metadata if RAG enabled and evidence exists
                chunk_metadata = None
                evidence = topic_data.get("evidence")
                if evidence:
                    chunk_metadata = self._find_chunk_for_evidence(evidence)
                
                topic = Topic(
                    topic=topic_data.get("topic", ""),
                    subtopics=subtopics,
                    evidence=evidence,
                    chunk_id=chunk_metadata['chunk_id'] if chunk_metadata else None,
                    speaker=chunk_metadata['speaker'] if chunk_metadata else None
                )
            else:
                # Simple string topic (backward compatibility)
                topic = Topic(topic=str(topic_data), subtopics=[], evidence=None)
            
            if topic.topic:
                topics.append(topic)
        
        return topics

