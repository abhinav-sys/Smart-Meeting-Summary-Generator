"""
FAISS-based retriever for semantic search over transcript chunks.

Uses cosine similarity to find relevant chunks for a given query.
All processing is local (no external dependencies).
"""

from typing import List, Dict, Optional, Tuple
import numpy as np

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    # Try loading from alternative venv location
    import sys
    import os
    venv_path = r"C:\rag_venv\Lib\site-packages"
    if os.path.exists(venv_path) and venv_path not in sys.path:
        sys.path.insert(0, venv_path)
        try:
            import faiss
            FAISS_AVAILABLE = True
        except ImportError:
            FAISS_AVAILABLE = False
            faiss = None
    else:
        FAISS_AVAILABLE = False
        faiss = None

from app.services.rag.chunker import TranscriptChunk


class Retriever:
    """
    Retrieves relevant transcript chunks using FAISS vector search.
    
    Uses cosine similarity for semantic search.
    All processing is local - no external API calls.
    """
    
    def __init__(self, dimension: int = 384):
        """
        Initialize retriever.
        
        Args:
            dimension: Embedding dimension (384 for all-MiniLM-L6-v2)
            
        Raises:
            ImportError: If faiss-cpu is not installed
        """
        if not FAISS_AVAILABLE:
            raise ImportError(
                "faiss-cpu is required for RAG. "
                "Install with: pip install faiss-cpu"
            )
        
        self.dimension = dimension
        self.index: Optional[faiss.Index] = None
        self.chunks: List[TranscriptChunk] = []
        self._build_index()
    
    def _build_index(self):
        """Build empty FAISS index."""
        # Use InnerProduct index with normalized embeddings (equivalent to cosine similarity)
        self.index = faiss.IndexFlatIP(self.dimension)
    
    def add_chunks(self, chunks: List[TranscriptChunk], embeddings: np.ndarray):
        """
        Add chunks and their embeddings to the index.
        
        Args:
            chunks: List of TranscriptChunk objects
            embeddings: numpy array of embeddings (shape: [len(chunks), dimension])
        """
        if len(chunks) != len(embeddings):
            raise ValueError(f"Chunks ({len(chunks)}) and embeddings ({len(embeddings)}) must have same length")
        
        if embeddings.shape[1] != self.dimension:
            raise ValueError(
                f"Embedding dimension ({embeddings.shape[1]}) must match index dimension ({self.dimension})"
            )
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Add to index
        self.index.add(embeddings.astype('float32'))
        self.chunks.extend(chunks)
    
    def retrieve(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict]:
        """
        Retrieve top-k most relevant chunks for a query.
        
        Args:
            query_embedding: Query embedding (shape: [dimension,])
            top_k: Number of chunks to retrieve
            
        Returns:
            List of dicts with 'chunk', 'score', and 'metadata' keys
        """
        if self.index is None or len(self.chunks) == 0:
            return []
        
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        # Normalize query embedding
        faiss.normalize_L2(query_embedding)
        
        # Search
        top_k = min(top_k, len(self.chunks))
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            # FAISS may return -1 for invalid indices
            if idx >= 0 and idx < len(self.chunks):
                chunk = self.chunks[idx]
                results.append({
                    'chunk': chunk,
                    'score': float(score),
                    'metadata': {
                        'chunk_id': chunk.chunk_id,
                        'speaker': chunk.speaker,
                        'start_index': chunk.start_index,
                        'end_index': chunk.end_index
                    }
                })
        
        return results
    
    def clear(self):
        """Clear all chunks and reset index."""
        self.chunks = []
        self._build_index()

