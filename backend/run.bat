@echo off
REM Quick start script for backend (Windows)

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

REM Run the server
uvicorn app.main:app --reload --port 8000

