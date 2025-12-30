"""
Direct test to see the actual error.
"""
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Load environment
from dotenv import load_dotenv
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

print("=" * 60)
print("DIRECT ERROR TEST")
print("=" * 60)

# Check API key
api_key = os.getenv("OPENAI_API_KEY", "")
print(f"\n1. API Key Check:")
print(f"   Set: {'Yes' if api_key else 'No'}")
print(f"   Value: {api_key[:20] + '...' if len(api_key) > 20 else api_key}")
print(f"   Is placeholder: {api_key == 'your_openai_api_key_here'}")

# Try to initialize AIService
print(f"\n2. Testing AIService initialization...")
try:
    from app.services.ai_service import AIService
    service = AIService()
    print("   [OK] AIService initialized successfully")
except Exception as e:
    print(f"   [ERROR] Failed to initialize: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Try to extract summary
print(f"\n3. Testing summary extraction...")
sample = "John: We decided to approve the Q4 budget of $500,000."

try:
    summary = service.extract_summary(sample, use_rag=False)
    print("   [OK] Summary extraction successful")
    print(f"   Topics: {len(summary.topics)}")
    print(f"   Decisions: {len(summary.decisions_made)}")
    print(f"   Action Items: {len(summary.action_items)}")
except Exception as e:
    print(f"   [ERROR] Extraction failed: {type(e).__name__}: {e}")
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("[SUCCESS] All tests passed!")
print("=" * 60)

