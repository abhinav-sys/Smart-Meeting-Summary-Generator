"""
RAG (Retrieval-Augmented Generation) module for evidence-based extraction.

This module provides:
- Transcript chunking by speaker turns
- Local embeddings using sentence-transformers
- FAISS-based retrieval for relevant chunks
- RAG pipeline for grounding extractions in transcript chunks

RAG is used for:
- Evidence retrieval
- Traceability
- Hallucination prevention

NOT for:
- Generating more content
- Creative summarization
"""

from app.services.rag.chunker import TranscriptChunker
from app.services.rag.embedder import Embedder
from app.services.rag.retriever import Retriever
from app.services.rag.rag_pipeline import RAGPipeline

__all__ = [
    "TranscriptChunker",
    "Embedder",
    "Retriever",
    "RAGPipeline"
]

