"""
Embedding service using sentence-transformers for local embeddings.

Uses all-MiniLM-L6-v2 model for efficient, local embeddings.
No external API calls required.
"""

from typing import List, Optional
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    # Try loading from alternative venv location
    import sys
    import os
    venv_path = r"C:\rag_venv\Lib\site-packages"
    if os.path.exists(venv_path) and venv_path not in sys.path:
        sys.path.insert(0, venv_path)
        try:
            from sentence_transformers import SentenceTransformer
            SENTENCE_TRANSFORMERS_AVAILABLE = True
        except ImportError:
            SENTENCE_TRANSFORMERS_AVAILABLE = False
            SentenceTransformer = None
    else:
        SENTENCE_TRANSFORMERS_AVAILABLE = False
        SentenceTransformer = None


class Embedder:
    """
    Generates embeddings for transcript chunks using sentence-transformers.
    
    Uses all-MiniLM-L6-v2 model:
    - Fast and efficient
    - Good quality for semantic search
    - Runs locally (no API calls)
    - 384-dimensional embeddings
    """
    
    DEFAULT_MODEL = "all-MiniLM-L6-v2"
    
    def __init__(self, model_name: str = DEFAULT_MODEL):
        """
        Initialize embedder.
        
        Args:
            model_name: Sentence transformer model name
            
        Raises:
            ImportError: If sentence-transformers is not installed
        """
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            error_msg = (
                "sentence-transformers is required for RAG.\n"
                "Install with: pip install sentence-transformers faiss-cpu\n\n"
                "NOTE: On Windows, you may need to enable Long Path Support first:\n"
                "1. Open PowerShell as Administrator\n"
                "2. Run: New-ItemProperty -Path \"HKLM:\\SYSTEM\\CurrentControlSet\\Control\\FileSystem\" -Name \"LongPathsEnabled\" -Value 1 -PropertyType DWORD -Force\n"
                "3. Restart your computer\n"
                "4. Then install: pip install sentence-transformers faiss-cpu"
            )
            raise ImportError(error_msg)
        
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None
        self._load_model()
    
    def _load_model(self):
        """Lazy load the model (loads on first use)."""
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
    
    def embed(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            numpy array of shape (len(texts), embedding_dim)
        """
        if not texts:
            return np.array([])
        
        self._load_model()
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=True  # Normalize for cosine similarity
        )
        return embeddings
    
    def embed_single(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text string to embed
            
        Returns:
            numpy array of shape (embedding_dim,)
        """
        return self.embed([text])[0]

