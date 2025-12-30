"""
Test suite for RAG (Retrieval-Augmented Generation) functionality.
Tests chunking, embedding, retrieval, and integration.
"""
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

def test_rag_imports():
    """Test that RAG modules can be imported."""
    print("Testing RAG imports...")
    
    try:
        from app.services.rag.chunker import TranscriptChunker, TranscriptChunk
        from app.services.rag.embedder import Embedder
        from app.services.rag.retriever import Retriever
        from app.services.rag.rag_pipeline import RAGPipeline
        print("[OK] RAG modules imported successfully")
        return True
    except ImportError as e:
        print(f"[FAIL] RAG import error: {e}")
        return False

def test_chunker():
    """Test transcript chunking functionality."""
    print("\nTesting chunker...")
    
    try:
        from app.services.rag.chunker import TranscriptChunker
        
        chunker = TranscriptChunker()
        
        # Test with simple transcript
        transcript = """John: Hello everyone. Let's start the meeting.
Sarah: I agree. We need to discuss the budget.
Mike: The budget is $500,000 for Q4.
John: That sounds good. Let's approve it."""
        
        chunks = chunker.chunk(transcript)
        
        assert len(chunks) > 0, "Should create at least one chunk"
        assert all(hasattr(chunk, 'chunk_id') for chunk in chunks), "Chunks should have chunk_id"
        assert all(hasattr(chunk, 'speaker') for chunk in chunks), "Chunks should have speaker"
        assert all(hasattr(chunk, 'text') for chunk in chunks), "Chunks should have text"
        
        # Verify chunk text is not empty
        assert all(chunk.text.strip() for chunk in chunks), "Chunk text should not be empty"
        
        print(f"[OK] Chunker created {len(chunks)} chunks")
        print(f"  - Sample chunk: {chunks[0].chunk_id}, speaker: {chunks[0].speaker}")
        return True
    except Exception as e:
        print(f"[FAIL] Chunker test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_chunker_no_speakers():
    """Test chunker with transcript without speaker patterns."""
    print("\nTesting chunker (no speaker patterns)...")
    
    try:
        from app.services.rag.chunker import TranscriptChunker
        
        chunker = TranscriptChunker()
        
        # Test with transcript without speaker patterns
        transcript = """This is a meeting transcript without speaker labels.
It should still be chunked properly.
The chunker should fall back to sentence-based chunking."""
        
        chunks = chunker.chunk(transcript)
        
        assert len(chunks) > 0, "Should create at least one chunk"
        print(f"[OK] Chunker handled no-speaker transcript: {len(chunks)} chunks")
        return True
    except Exception as e:
        print(f"[FAIL] Chunker (no speakers) test error: {e}")
        return False

def test_embedder():
    """Test embedding functionality."""
    print("\nTesting embedder...")
    
    try:
        from app.services.rag.embedder import Embedder
        
        embedder = Embedder()
        
        # Test embedding
        texts = ["This is a test sentence.", "Another test sentence."]
        embeddings = embedder.embed(texts)
        
        assert embeddings.shape[0] == len(texts), "Should return one embedding per text"
        assert embeddings.shape[1] == 384, "Embeddings should be 384-dimensional (all-MiniLM-L6-v2)"
        
        # Test single embedding
        single_embedding = embedder.embed_single("Test")
        assert single_embedding.shape == (384,), "Single embedding should be 1D array"
        
        print("[OK] Embedder working correctly")
        return True
    except ImportError as e:
        if "sentence-transformers" in str(e):
            print("[SKIP] sentence-transformers not installed - skipping embedder test")
            print("  Install with: pip install sentence-transformers")
            return True
        raise
    except Exception as e:
        print(f"[FAIL] Embedder test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_retriever():
    """Test retrieval functionality."""
    print("\nTesting retriever...")
    
    try:
        from app.services.rag.chunker import TranscriptChunker, TranscriptChunk
        from app.services.rag.embedder import Embedder
        from app.services.rag.retriever import Retriever
        import numpy as np
        
        # Create test chunks
        chunks = [
            TranscriptChunk(chunk_id="chunk_0", speaker="John", text="We decided to approve the budget.", start_index=0, end_index=40),
            TranscriptChunk(chunk_id="chunk_1", speaker="Sarah", text="The action item is to finalize the plan.", start_index=41, end_index=80),
            TranscriptChunk(chunk_id="chunk_2", speaker="Mike", text="We discussed infrastructure improvements.", start_index=81, end_index=120),
        ]
        
        # Generate embeddings
        embedder = Embedder()
        chunk_texts = [chunk.text for chunk in chunks]
        embeddings = embedder.embed(chunk_texts)
        
        # Test retriever
        retriever = Retriever()
        retriever.add_chunks(chunks, embeddings)
        
        # Test retrieval
        query = "What decisions were made?"
        query_embedding = embedder.embed_single(query)
        results = retriever.retrieve(query_embedding, top_k=2)
        
        assert len(results) > 0, "Should retrieve at least one result"
        assert all('chunk' in result for result in results), "Results should contain chunk"
        assert all('score' in result for result in results), "Results should contain score"
        assert all('metadata' in result for result in results), "Results should contain metadata"
        
        print(f"[OK] Retriever working correctly (retrieved {len(results)} chunks)")
        return True
    except ImportError as e:
        if "faiss" in str(e) or "sentence-transformers" in str(e):
            print("[SKIP] Required dependencies not installed - skipping retriever test")
            return True
        raise
    except Exception as e:
        print(f"[FAIL] Retriever test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_rag_pipeline():
    """Test full RAG pipeline."""
    print("\nTesting RAG pipeline...")
    
    try:
        from app.services.rag.rag_pipeline import RAGPipeline
        
        pipeline = RAGPipeline()
        
        # Test transcript
        transcript = """John: Hello everyone. Let's start the meeting.
Sarah: I agree. We need to discuss the budget.
Mike: The budget is $500,000 for Q4.
John: That sounds good. Let's approve it.
Sarah: Can you finalize the hiring plan by December 20th?"""
        
        # Initialize pipeline
        pipeline.initialize(transcript)
        
        # Test retrieval for different extraction types
        for extraction_type in ["topics", "decisions", "action_items", "deferred_items"]:
            chunks = pipeline.get_chunks_for_extraction(extraction_type, top_k=3)
            assert isinstance(chunks, list), f"Should return list for {extraction_type}"
            print(f"  - {extraction_type}: {len(chunks)} chunks retrieved")
        
        # Test get_all_chunks
        all_chunks = pipeline.get_all_chunks()
        assert len(all_chunks) > 0, "Should have chunks"
        
        # Test get_chunk_by_id
        if all_chunks:
            chunk = pipeline.get_chunk_by_id(all_chunks[0].chunk_id)
            assert chunk is not None, "Should find chunk by ID"
        
        print("[OK] RAG pipeline working correctly")
        return True
    except ImportError as e:
        if "faiss" in str(e) or "sentence-transformers" in str(e):
            print("[SKIP] Required dependencies not installed - skipping pipeline test")
            return True
        raise
    except Exception as e:
        print(f"[FAIL] RAG pipeline test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_rag_integration():
    """Test RAG integration with extractors."""
    print("\nTesting RAG integration with extractors...")
    
    try:
        from app.services.rag.rag_pipeline import RAGPipeline
        from app.services.extractors.base_extractor import BaseExtractor
        from app.services.extractors.decision_extractor import DecisionExtractor
        from app.services.ai_service import AIService
        
        # Check if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("[SKIP] OPENAI_API_KEY not set - skipping integration test")
            return True
        
        # Create RAG pipeline
        pipeline = RAGPipeline()
        transcript = """John: We decided to approve the Q4 budget of $500,000.
Sarah: I agree. Let's move forward with this decision."""
        
        pipeline.initialize(transcript)
        
        # Test that extractor can use RAG
        service = AIService()
        service._initialize_rag_if_needed(transcript, use_rag=True)
        
        assert service.rag_pipeline is not None, "RAG pipeline should be initialized"
        assert service.decision_extractor.rag_pipeline is not None, "Extractor should have RAG pipeline"
        
        print("[OK] RAG integration working correctly")
        return True
    except ImportError as e:
        if "faiss" in str(e) or "sentence-transformers" in str(e):
            print("[SKIP] Required dependencies not installed - skipping integration test")
            return True
        raise
    except ValueError as e:
        if "API key" in str(e):
            print("[SKIP] API key not configured - skipping integration test")
            return True
        raise
    except Exception as e:
        print(f"[FAIL] RAG integration test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_schemas_with_rag():
    """Test that schemas support RAG metadata."""
    print("\nTesting schemas with RAG metadata...")
    
    try:
        from app.models.schemas import Decision, ActionItem, Topic, DeferredItem
        
        # Test Decision with RAG metadata
        decision = Decision(
            decision="Test decision",
            evidence="Evidence quote",
            chunk_id="chunk_0",
            speaker="John"
        )
        assert decision.chunk_id == "chunk_0"
        assert decision.speaker == "John"
        print("[OK] Decision schema supports RAG metadata")
        
        # Test ActionItem with RAG metadata
        action = ActionItem(
            description="Test action",
            owner="Sarah",
            evidence="Evidence quote",
            chunk_id="chunk_1",
            speaker="Mike"
        )
        assert action.chunk_id == "chunk_1"
        assert action.speaker == "Mike"
        print("[OK] ActionItem schema supports RAG metadata")
        
        # Test Topic with RAG metadata
        topic = Topic(
            topic="Test topic",
            chunk_id="chunk_2",
            speaker="John"
        )
        assert topic.chunk_id == "chunk_2"
        print("[OK] Topic schema supports RAG metadata")
        
        # Test DeferredItem with RAG metadata
        deferred = DeferredItem(
            item="Test deferred",
            evidence="Evidence quote",
            chunk_id="chunk_3",
            speaker="Sarah"
        )
        assert deferred.chunk_id == "chunk_3"
        print("[OK] DeferredItem schema supports RAG metadata")
        
        return True
    except Exception as e:
        print(f"[FAIL] Schema RAG metadata test error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("RAG TEST SUITE")
    print("=" * 60)
    
    all_passed = True
    
    try:
        all_passed &= test_rag_imports()
        all_passed &= test_chunker()
        all_passed &= test_chunker_no_speakers()
        all_passed &= test_embedder()
        all_passed &= test_retriever()
        all_passed &= test_rag_pipeline()
        all_passed &= test_schemas_with_rag()
        all_passed &= test_rag_integration()
        
        print("\n" + "=" * 60)
        if all_passed:
            print("[SUCCESS] ALL RAG TESTS PASSED")
            print("=" * 60)
            sys.exit(0)
        else:
            print("[FAILURE] SOME RAG TESTS FAILED")
            print("=" * 60)
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] TEST ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

