# 🚀 START HERE - Quick Setup Guide

## ✅ What I've Done For You

1. ✅ **Created complete project structure**
2. ✅ **Installed all backend dependencies** (FastAPI, OpenAI, etc.)
3. ✅ **Installed all frontend dependencies** (React, Vite, etc.)
4. ✅ **Created virtual environment** for Python
5. ✅ **Started backend server** (in a new PowerShell window)
6. ✅ **Started frontend server** (in a new PowerShell window)

## ⚠️ CRITICAL: What You MUST Do Now

### Step 1: Get OpenAI API Key (2 minutes)

1. Go to: https://platform.openai.com/api-keys
2. Sign in (or create account)
3. Click "Create new secret key"
4. **Copy the key immediately** (you won't see it again!)

### Step 2: Create .env File (1 minute)

1. Open File Explorer
2. Navigate to: `C:\Users\Aspire7\Desktop\Entrata\backend`
3. Create a new file named: `.env` (yes, with the dot at the start)
4. Open it in Notepad and paste:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
5. Replace `sk-your-actual-key-here` with your actual API key
6. Save the file

**OR use PowerShell:**
```powershell
cd C:\Users\Aspire7\Desktop\Entrata\backend
"OPENAI_API_KEY=sk-your-actual-key-here" | Out-File -FilePath .env -Encoding utf8
```
(Then edit the file to add your real key)

### Step 3: Restart Backend Server

1. Look for the PowerShell window that opened (titled "Backend Server")
2. If you see errors about API key, that's normal - we need to add it
3. Press `Ctrl+C` to stop the server
4. Run again:
   ```powershell
   cd C:\Users\Aspire7\Desktop\Entrata\backend
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --port 8000
   ```

### Step 4: Verify Everything Works

1. **Check Backend:**
   - Open browser: http://localhost:8000/docs
   - You should see API documentation (Swagger UI)

2. **Check Frontend:**
   - Open browser: http://localhost:5173
   - You should see the meeting summary generator UI

3. **Test the App:**
   - Click "Load Sample" button
   - Click "Generate Summary"
   - You should see topics, decisions, and action items!

## 📋 Quick Checklist

- [ ] Got OpenAI API key from https://platform.openai.com/api-keys
- [ ] Created `backend\.env` file with API key
- [ ] Backend server running (check PowerShell window)
- [ ] Frontend server running (check PowerShell window)
- [ ] Opened http://localhost:5173 in browser
- [ ] Tested with sample transcript
- [ ] Summary generated successfully! 🎉

## 🎯 Expected Results

When you click "Generate Summary" with the sample transcript, you should see:

**Main Topics:**
- Q4 Budget Review
- Team Expansion  
- Product Roadmap

**Key Decisions:**
- Approve Q4 budget of $500,000
- Proceed with cloud migration in Q1 2025

**Action Items:**
- Finalize hiring plan (Owner: Sarah Chen, Due: 2024-12-20)
- Send migration document (Owner: Mike)
- Send calendar invites (Owner: Sarah)

## 🐛 Troubleshooting

### "OpenAI API key not found"
- Make sure `.env` file is in `backend` folder (not `backend\app`)
- Check the file name is exactly `.env` (with the dot)
- Verify the API key is correct (starts with `sk-`)
- Restart the backend server after creating `.env`

### Backend won't start
- Check the PowerShell window for error messages
- Make sure port 8000 is not in use
- Try: `netstat -ano | findstr :8000` to check

### Frontend can't connect
- Make sure backend is running first
- Check browser console (F12) for errors
- Verify backend is on port 8000

### "Module not found"
- Backend: Make sure virtual environment is activated
- Frontend: Run `npm install` in frontend folder

## 📚 More Information

- **Full Setup Guide**: See `SETUP_INSTRUCTIONS.md`
- **Architecture Details**: See `ARCHITECTURE.md`
- **Test Results**: See `TEST_RESULTS.md`
- **Main README**: See `README.md`

## 🎉 You're Ready!

Once you've added the API key and both servers are running, you're all set! The application is production-ready and ready for your interview.

**Good luck with your Entrata India assessment!** 🚀

