"""
Quick API test script to verify RAG and extraction functionality.
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code == 200:
            print(f"✅ Health check passed: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_summarize_without_rag():
    """Test summarize endpoint without RAG."""
    print("\nTesting summarize endpoint (without RAG)...")
    
    sample_transcript = """John: Hello everyone. Let's start the meeting.
Sarah: I agree. We need to discuss the Q4 budget.
Mike: The budget is $500,000 for Q4. I think we should approve it.
John: That sounds good. Let's approve the Q4 budget of $500,000.
Sarah: Can you finalize the hiring plan by December 20th?
Mike: Yes, I'll handle that."""
    
    payload = {
        "transcript": sample_transcript,
        "use_rag": False
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/summarize",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("✅ Summarize (without RAG) passed")
                print(f"   Processing time: {data.get('processing_time_ms', 0):.2f}ms")
                summary = data.get("summary", {})
                print(f"   Topics: {len(summary.get('topics', []))}")
                print(f"   Decisions: {len(summary.get('decisions_made', []))}")
                print(f"   Action Items: {len(summary.get('action_items', []))}")
                return True
            else:
                print(f"❌ Summarize failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Summarize failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Summarize error: {e}")
        return False

def test_summarize_with_rag():
    """Test summarize endpoint with RAG."""
    print("\nTesting summarize endpoint (with RAG)...")
    
    sample_transcript = """John: Hello everyone. Let's start the meeting.
Sarah: I agree. We need to discuss the Q4 budget.
Mike: The budget is $500,000 for Q4. I think we should approve it.
John: That sounds good. Let's approve the Q4 budget of $500,000.
Sarah: Can you finalize the hiring plan by December 20th?
Mike: Yes, I'll handle that."""
    
    payload = {
        "transcript": sample_transcript,
        "use_rag": True
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/summarize",
            json=payload,
            timeout=60  # RAG takes longer
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("✅ Summarize (with RAG) passed")
                print(f"   Processing time: {data.get('processing_time_ms', 0):.2f}ms")
                summary = data.get("summary", {})
                print(f"   Topics: {len(summary.get('topics', []))}")
                print(f"   Decisions: {len(summary.get('decisions_made', []))}")
                print(f"   Action Items: {len(summary.get('action_items', []))}")
                
                # Check for RAG metadata
                decisions = summary.get('decisions_made', [])
                if decisions:
                    first_decision = decisions[0]
                    if first_decision.get('chunk_id') or first_decision.get('speaker'):
                        print("   ✅ RAG metadata found in decisions")
                
                return True
            else:
                print(f"❌ Summarize failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Summarize failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Summarize error: {e}")
        print("   Note: This might fail if sentence-transformers/faiss-cpu are not installed")
        return False

def test_debug_chunks():
    """Test debug endpoint for retrieved chunks."""
    print("\nTesting debug/retrieved-chunks endpoint...")
    
    sample_transcript = """John: Hello everyone. Let's start the meeting.
Sarah: I agree. We need to discuss the Q4 budget.
Mike: The budget is $500,000 for Q4. I think we should approve it.
John: That sounds good. Let's approve the Q4 budget of $500,000."""
    
    payload = {
        "transcript": sample_transcript,
        "use_rag": True
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/debug/retrieved-chunks",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Debug chunks endpoint passed")
            print(f"   Total chunks: {data.get('total_chunks', 0)}")
            print(f"   Transcript length: {data.get('transcript_length', 0)}")
            
            retrieved = data.get('retrieved_chunks', {})
            for extraction_type, chunks in retrieved.items():
                print(f"   {extraction_type}: {len(chunks)} chunks")
            
            return True
        else:
            print(f"❌ Debug chunks failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Debug chunks error: {e}")
        print("   Note: This might fail if sentence-transformers/faiss-cpu are not installed")
        return False

def test_regenerate_section():
    """Test regenerate section endpoint."""
    print("\nTesting regenerate-section endpoint...")
    
    sample_transcript = """John: We decided to approve the Q4 budget.
Sarah: Can you finalize the hiring plan by December 20th?"""
    
    payload = {
        "transcript": sample_transcript,
        "section": "decisions_made",
        "use_rag": False
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/summarize/regenerate-section",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Regenerate section passed")
            print(f"   Section: {data.get('section')}")
            print(f"   Items: {len(data.get('data', []))}")
            return True
        else:
            print(f"❌ Regenerate section failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Regenerate section error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("API TEST SUITE")
    print("=" * 60)
    print(f"Testing API at: {BASE_URL}")
    print()
    
    # Wait for server to be ready
    print("Waiting for server to start...")
    for i in range(10):
        try:
            response = requests.get(f"{BASE_URL}/api/health", timeout=2)
            if response.status_code == 200:
                print("✅ Server is ready!\n")
                break
        except:
            time.sleep(1)
            if i == 9:
                print("❌ Server not responding. Make sure it's running on port 8000.")
                exit(1)
    
    all_passed = True
    
    try:
        all_passed &= test_health()
        all_passed &= test_summarize_without_rag()
        all_passed &= test_regenerate_section()
        
        # RAG tests (may fail if dependencies not installed)
        try:
            all_passed &= test_summarize_with_rag()
            all_passed &= test_debug_chunks()
        except Exception as e:
            print(f"\n⚠️  RAG tests skipped: {e}")
            print("   Install dependencies: pip install sentence-transformers faiss-cpu")
        
        print("\n" + "=" * 60)
        if all_passed:
            print("✅ ALL TESTS PASSED")
        else:
            print("⚠️  SOME TESTS FAILED (check output above)")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()

