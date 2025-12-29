# Troubleshooting: Network Error "Failed to fetch"

## Problem
You're seeing: `Error: Network error: Failed to fetch`

## Root Cause
The backend server is running, but it's failing when trying to process requests because:
- **Missing `.env` file** with OpenAI API key
- The AI service can't initialize without the API key

## Solution

### Step 1: Create `.env` File

1. Navigate to: `C:\Users\Aspire7\Desktop\Entrata\backend`
2. Create a file named `.env` (with the dot!)
3. Add this line:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
4. Replace `sk-your-actual-key-here` with your real OpenAI API key

### Step 2: Get Your OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Sign in or create account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)

### Step 3: Restart Backend

After creating the `.env` file:

1. Stop the backend server (if running)
2. Restart it:
   ```powershell
   cd C:\Users\Aspire7\Desktop\Entrata\backend
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --port 8000
   ```

## Quick Test

After adding the API key, test the backend:

```powershell
# Test health endpoint
Invoke-WebRequest -Uri "http://localhost:8000/api/health" -UseBasicParsing

# Test summarize endpoint (will work with API key)
$body = @{transcript="We decided to approve the budget."} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:8000/api/summarize" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
```

## Verification Checklist

- [ ] `.env` file exists in `backend` folder
- [ ] `.env` contains `OPENAI_API_KEY=sk-...`
- [ ] API key is valid (has credits in OpenAI account)
- [ ] Backend server restarted after creating `.env`
- [ ] Backend shows no errors in terminal
- [ ] Frontend can now connect successfully

## Alternative: Test Without API Key

If you want to test the UI without an API key first, you can modify the backend to return mock data. But for full functionality, you need the API key.

