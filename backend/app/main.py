"""
FastAPI application entry point.
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables from .env file
# Get the backend directory (parent of app directory)
backend_dir = Path(__file__).parent.parent
env_path = backend_dir / ".env"
load_dotenv(dotenv_path=env_path)

from app.api.routes import router

app = FastAPI(
    title="Smart Meeting Summary Generator",
    description="AI-powered meeting transcript summarization with hallucination control",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["meeting-summary"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Smart Meeting Summary Generator API",
        "docs": "/docs",
        "health": "/api/health"
    }

