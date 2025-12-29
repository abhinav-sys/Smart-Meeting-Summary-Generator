# Quick Start Guide

## Prerequisites
- Python 3.9+
- Node.js 16+
- OpenAI API key

## Setup Steps

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
# Copy .env.example to .env and add your OPENAI_API_KEY
cp .env.example .env
# Edit .env file and add: OPENAI_API_KEY=your_key_here

# Run the server
uvicorn app.main:app --reload --port 8000
```

Backend will be available at: http://localhost:8000
API docs at: http://localhost:8000/docs

### 2. Frontend Setup

Open a new terminal:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:5173

### 3. Test the Application

1. Open http://localhost:5173 in your browser
2. Click "Load Sample" to load a sample transcript
3. Click "Generate Summary" to see the AI-generated summary
4. Try the "Regenerate" buttons to regenerate specific sections

## Troubleshooting

### Backend Issues
- **API Key Error**: Make sure `OPENAI_API_KEY` is set in `.env` file
- **Port Already in Use**: Change port in uvicorn command: `--port 8001`

### Frontend Issues
- **Cannot connect to backend**: Make sure backend is running on port 8000
- **CORS errors**: Check that backend CORS settings include frontend URL

## Sample API Call

```bash
curl -X POST "http://localhost:8000/api/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "transcript": "Meeting started. We decided to approve the budget. John will review the proposal by Friday."
  }'
```

