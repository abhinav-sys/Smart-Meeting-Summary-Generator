# Setup Instructions - Manual Steps Required

## ✅ What's Already Done

- ✅ Project structure created
- ✅ All code files generated
- ✅ Dependencies installed (backend & frontend)
- ✅ Virtual environment created

## 🔧 What You Need to Do Manually

### Step 1: Create OpenAI API Key (If you don't have one)

1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (you won't see it again!)

### Step 2: Create .env File

1. Navigate to the `backend` folder
2. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item backend\.env.example backend\.env
   ```
3. Open `backend\.env` in a text editor
4. Replace `your_openai_api_key_here` with your actual OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

### Step 3: Start the Backend Server

Open a **new terminal/PowerShell window**:

```powershell
cd C:\Users\Aspire7\Desktop\Entrata\backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**Keep this terminal open!**

### Step 4: Start the Frontend Server

Open **another new terminal/PowerShell window**:

```powershell
cd C:\Users\Aspire7\Desktop\Entrata\frontend
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
```

**Keep this terminal open too!**

### Step 5: Test the Application

1. Open your browser and go to: **http://localhost:5173**
2. Click "Load Sample" button to load a sample transcript
3. Click "Generate Summary" button
4. You should see:
   - Main Topics
   - Key Decisions (if any)
   - Action Items (if any)
   - Processing time

### Step 6: Test API Directly (Optional)

Open a third terminal and test the API:

```powershell
# Test health endpoint
curl http://localhost:8000/api/health

# Test summarize endpoint (replace with your actual transcript)
curl -X POST "http://localhost:8000/api/summarize" `
  -H "Content-Type: application/json" `
  -d '{\"transcript\": \"Meeting started. We decided to approve the budget. John will review by Friday.\"}'
```

Or visit: **http://localhost:8000/docs** for interactive API documentation

## 🐛 Troubleshooting

### Backend Issues

**Error: "OpenAI API key not found"**
- Make sure you created the `.env` file in the `backend` folder
- Check that `OPENAI_API_KEY` is set correctly
- Restart the backend server after creating `.env`

**Error: "Module not found"**
- Make sure virtual environment is activated
- Run: `pip install -r requirements.txt`

**Port 8000 already in use**
- Change port: `uvicorn app.main:app --reload --port 8001`
- Update frontend `vite.config.js` proxy target to `http://localhost:8001`

### Frontend Issues

**Error: "Cannot connect to backend"**
- Make sure backend is running on port 8000
- Check browser console for CORS errors
- Verify `vite.config.js` proxy settings

**Error: "npm command not found"**
- Install Node.js from https://nodejs.org/
- Restart terminal after installation

### API Key Issues

**Error: "Invalid API key"**
- Verify your API key is correct
- Check you have credits in your OpenAI account
- Make sure there are no extra spaces in the `.env` file

## 📋 Quick Checklist

- [ ] Created OpenAI API key
- [ ] Created `backend\.env` file with API key
- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 5173
- [ ] Browser opened to http://localhost:5173
- [ ] Tested with sample transcript
- [ ] Summary generated successfully

## 🎯 Expected Results

When you submit a transcript like:
```
Meeting started. We decided to approve the Q4 budget. 
Sarah will finalize the hiring plan by December 20th.
```

You should get:
- **Topics**: ["Q4 Budget", "Hiring Plan"]
- **Decisions**: [{"decision": "Approve Q4 budget"}]
- **Action Items**: [{"description": "Finalize hiring plan", "owner": "Sarah", "due_date": "2024-12-20"}]

## 💡 Tips

1. **Keep both servers running** - Backend and frontend need to run simultaneously
2. **Check terminal output** - Errors will show in the terminal windows
3. **Use browser console** - Press F12 to see frontend errors
4. **API docs are helpful** - Visit http://localhost:8000/docs for API testing

## 🚀 Next Steps After Setup

1. Try different transcripts
2. Test the "Regenerate" feature for individual sections
3. Check the JSON output format
4. Review the code structure for interview prep

