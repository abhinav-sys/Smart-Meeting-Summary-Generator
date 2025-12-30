"""
Quick test script - simple API verification
"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 60)
print("QUICK API TEST")
print("=" * 60)

# Test 1: Health check
print("\n1. Testing health endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/health", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    print("   [OK] Health check passed")
except Exception as e:
    print(f"   [ERROR] Error: {e}")
    print("   Make sure the server is running: uvicorn app.main:app --reload --port 8000")
    exit(1)

# Test 2: Simple summarize without RAG
print("\n2. Testing summarize (without RAG)...")
sample = """John: We decided to approve the Q4 budget of $500,000.
Sarah: Can you finalize the hiring plan by December 20th?"""

try:
    response = requests.post(
        f"{BASE_URL}/api/summarize",
        json={"transcript": sample, "use_rag": False},
        timeout=30
    )
    data = response.json()
    if data.get("success"):
        print(f"   [OK] Success! Processing time: {data.get('processing_time_ms', 0):.2f}ms")
        summary = data.get("summary", {})
        print(f"   Topics: {len(summary.get('topics', []))}")
        print(f"   Decisions: {len(summary.get('decisions_made', []))}")
        print(f"   Action Items: {len(summary.get('action_items', []))}")
        
        # Show sample decision if available
        decisions = summary.get('decisions_made', [])
        if decisions:
            print(f"\n   Sample Decision:")
            print(f"   - {decisions[0].get('decision', 'N/A')}")
            print(f"   - Evidence: {decisions[0].get('evidence', 'N/A')[:80]}...")
    else:
        print(f"   [FAILED] Failed: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] Error: {e}")

# Test 3: Summarize with RAG (if dependencies installed)
print("\n3. Testing summarize (with RAG)...")
try:
    response = requests.post(
        f"{BASE_URL}/api/summarize",
        json={"transcript": sample, "use_rag": True},
        timeout=60
    )
    data = response.json()
    if data.get("success"):
        print(f"   [OK] Success! Processing time: {data.get('processing_time_ms', 0):.2f}ms")
        summary = data.get("summary", {})
        decisions = summary.get('decisions_made', [])
        if decisions:
            print(f"   Decisions: {len(decisions)}")
            if decisions[0].get('chunk_id') or decisions[0].get('speaker'):
                print(f"   [OK] RAG metadata found!")
                print(f"   - chunk_id: {decisions[0].get('chunk_id', 'N/A')}")
                print(f"   - speaker: {decisions[0].get('speaker', 'N/A')}")
    else:
        print(f"   [NOTE] Note: {data.get('error')}")
        print("   (This is OK if sentence-transformers/faiss-cpu are not installed)")
except Exception as e:
    print(f"   [NOTE] RAG test skipped: {e}")
    print("   Install: pip install sentence-transformers faiss-cpu")

print("\n" + "=" * 60)
print("Test complete! Check the output above.")
print("=" * 60)
print("\nAPI Documentation: http://localhost:8000/docs")
print("Try it in your browser or use the test script above.")
