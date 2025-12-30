"""
Quick script to test if API key is configured correctly.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("OPENAI_API_KEY", "")

print("=" * 60)
print("API KEY CHECK")
print("=" * 60)

if not api_key:
    print("[ERROR] OPENAI_API_KEY is not set in .env file")
    print("\nPlease add your API key to backend/.env:")
    print("OPENAI_API_KEY=sk-...")
elif api_key == "your_openai_api_key_here":
    print("[ERROR] API key is still set to placeholder value")
    print("\nPlease replace 'your_openai_api_key_here' with your actual OpenAI API key")
    print("in backend/.env file")
elif len(api_key) < 20:
    print(f"[WARNING] API key seems too short: {len(api_key)} characters")
    print("OpenAI API keys are typically 51 characters long")
else:
    print(f"[OK] API key is set (length: {len(api_key)} characters)")
    print(f"First 10 chars: {api_key[:10]}...")
    print("\nTesting API key validity...")
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        # Try a simple API call
        response = client.models.list()
        print("[OK] API key is valid and working!")
    except Exception as e:
        print(f"[ERROR] API key test failed: {e}")
        print("\nPossible issues:")
        print("- API key is invalid")
        print("- API key has insufficient permissions")
        print("- Network connection issue")

print("=" * 60)

