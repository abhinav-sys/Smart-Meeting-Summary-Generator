"""
RAG pipeline that orchestrates chunking, embedding, and retrieval.

This is the main interface for RAG functionality.
Provides evidence retrieval for extraction tasks.
"""

from typing import List, Dict, Optional
import numpy as np

from app.services.rag.chunker import TranscriptChunker, TranscriptChunk
from app.services.rag.embedder import Embedder
from app.services.rag.retriever import Retriever


class RAGPipeline:
    """
    RAG pipeline for evidence retrieval from transcript chunks.
    
    Purpose:
    - Retrieve relevant transcript chunks before extraction
    - Ground extractions strictly in retrieved chunks
    - Provide traceability (chunk_id, speaker, evidence)
    - Prevent hallucinations by limiting LLM to retrieved context
    
    NOT for:
    - Generating more content
    - Creative summarization
    """
    
    def __init__(self,
                 min_chunk_tokens: int = 150,
                 max_chunk_tokens: int = 300,
                 embedding_model: str = "all-MiniLM-L6-v2"):
        """
        Initialize RAG pipeline.
        
        Args:
            min_chunk_tokens: Minimum tokens per chunk
            max_chunk_tokens: Maximum tokens per chunk
            embedding_model: Sentence transformer model name
        """
        self.chunker = TranscriptChunker(
            min_chunk_tokens=min_chunk_tokens,
            max_chunk_tokens=max_chunk_tokens
        )
        
        # Initialize embedder and retriever with error handling
        try:
            self.embedder = Embedder(model_name=embedding_model)
            self.retriever = Retriever(dimension=384)  # all-MiniLM-L6-v2 dimension
            self._rag_available = True
        except ImportError as e:
            self._rag_available = False
            self._rag_error = str(e)
            self.embedder = None
            self.retriever = None
        
        self.chunks: List[TranscriptChunk] = []
        self._initialized = False
    
    def initialize(self, transcript: str):
        """
        Initialize pipeline with a transcript.
        
        This chunks the transcript and builds the retrieval index.
        Must be called before retrieve().
        
        Args:
            transcript: Raw meeting transcript
            
        Raises:
            ValueError: If transcript is empty or too short
            ImportError: If RAG dependencies are not installed
        """
        if not self._rag_available:
            raise ImportError(
                f"RAG dependencies not available: {self._rag_error}\n"
                "Install with: pip install sentence-transformers faiss-cpu"
            )
        
        if not transcript or not transcript.strip():
            raise ValueError("Transcript cannot be empty")
        
        if len(transcript.strip()) < 10:
            raise ValueError("Transcript is too short (minimum 10 characters)")
        
        # Chunk transcript
        self.chunks = self.chunker.chunk(transcript)
        
        if not self.chunks:
            # No chunks created - might be very short transcript
            self._initialized = True
            return
        
        try:
            # Generate embeddings
            chunk_texts = [chunk.text for chunk in self.chunks]
            if not chunk_texts:
                self._initialized = True
                return
            
            embeddings = self.embedder.embed(chunk_texts)
            
            # Build retrieval index
            self.retriever.clear()
            self.retriever.add_chunks(self.chunks, embeddings)
            
            self._initialized = True
        except Exception as e:
            # If embedding fails, mark as initialized but with empty chunks
            # This allows graceful degradation
            import logging
            logging.warning(f"RAG initialization failed: {e}. Continuing without RAG.")
            self.chunks = []
            self._initialized = True
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: Search query (e.g., "decisions made in meeting")
            top_k: Number of chunks to retrieve
            
        Returns:
            List of dicts with:
            - 'chunk': TranscriptChunk object
            - 'score': Relevance score (cosine similarity)
            - 'metadata': Dict with chunk_id, speaker, indices
        """
        if not self._initialized:
            raise RuntimeError("Pipeline not initialized. Call initialize() first.")
        
        if not self.chunks:
            return []
        
        # Embed query
        query_embedding = self.embedder.embed_single(query)
        
        # Retrieve chunks
        results = self.retriever.retrieve(query_embedding, top_k=top_k)
        
        return results
    
    def get_chunks_for_extraction(self, extraction_type: str, top_k: int = 5) -> List[Dict]:
        """
        Get relevant chunks for a specific extraction type.
        
        Generates focused retrieval queries based on extraction type.
        
        Args:
            extraction_type: One of "topics", "decisions", "action_items", "deferred_items"
            top_k: Number of chunks to retrieve
            
        Returns:
            List of retrieved chunks with metadata
        """
        # Generate focused query based on extraction type
        queries = {
            "topics": "main topics and themes discussed in the meeting",
            "decisions": "decisions made and confirmed in the meeting",
            "action_items": "action items and tasks assigned to people",
            "deferred_items": "items discussed but not decided or deferred to later"
        }
        
        query = queries.get(extraction_type, "relevant information from the meeting")
        return self.retrieve(query, top_k=top_k)
    
    def get_all_chunks(self) -> List[TranscriptChunk]:
        """
        Get all chunks (for debugging).
        
        Returns:
            List of all TranscriptChunk objects
        """
        return self.chunks
    
    def get_chunk_by_id(self, chunk_id: str) -> Optional[TranscriptChunk]:
        """
        Get a specific chunk by ID.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            TranscriptChunk if found, None otherwise
        """
        for chunk in self.chunks:
            if chunk.chunk_id == chunk_id:
                return chunk
        return None

