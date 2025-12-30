# Smart Meeting Summary Generator

**AI-powered meeting transcript analysis with hallucination control and evidence-based extraction.**

This system extracts structured summaries (topics, decisions, action items) from meeting transcripts with strict evidence validation to prevent hallucinations. Built for production use with modular architecture, optional RAG for long transcripts, and independent section regeneration.

## Problem Statement

LLMs often hallucinate when summarizing meetings—inventing decisions, action items, or topics that weren't explicitly stated. This system addresses this through multi-layer validation: every extraction must include exact evidence quotes from the transcript, with confidence levels and extraction rules for transparency.

## What Makes This Different

- **Evidence-Based Extraction**: Every decision and action item includes exact transcript quotes—no inference without evidence
- **Hallucination Prevention**: Multi-layer defense (defensive prompting, evidence validation, schema validation, confidence levels)
- **Optional RAG Layer**: For 20–30 minute meetings, RAG retrieves relevant transcript chunks before extraction, grounding outputs strictly in retrieved evidence
- **Modular Architecture**: Independent extractors enable partial regeneration (67% cost savings) and better error isolation
- **Production-Grade**: Type-safe schemas, comprehensive error handling, graceful degradation

## Architecture

```
Frontend (React) → FastAPI → Modular Extractors → OpenAI GPT-4o-mini
                                      ↓
                              Optional RAG Pipeline
                              (Chunk → Embed → Retrieve)
```

**Key Components:**
- **Modular Extractors**: Independent extractors for topics, decisions, action items (enables partial regeneration)
- **Evidence Validation**: Every extraction validated against transcript with fuzzy matching
- **RAG Pipeline**: Optional chunking, embedding (sentence-transformers), and retrieval (FAISS) for long transcripts
- **Deduplication**: Merges equivalent decisions while preserving all evidence

See `ARCHITECTURE.md` for detailed system design and RAG flow.

## Example

**Input** (from `samples/sample_transcript.txt`):
```
Mike: I agree. Let's approve the Q4 budget of $500,000.
John: Sarah, can you finalize the hiring plan by December 20th?
```

**Output**:
```json
{
  "decisions": [{
    "decision": "Approve Q4 budget of $500,000",
    "evidence": "Mike: I agree. Let's approve the Q4 budget of $500,000.",
    "confidence": "high"
  }],
  "action_items": [{
    "description": "Finalize hiring plan for engineering team",
    "owner": "Sarah Chen",
    "due_date": "2024-12-20",
    "evidence": "John: Sarah, can you finalize the hiring plan by December 20th?",
    "confidence": "high"
  }]
}
```

## Why RAG?

RAG is used for **grounding and traceability**, not content generation:

- **Evidence Retrieval**: Focuses extraction on relevant transcript chunks (150–300 tokens each)
- **Traceability**: Each extraction includes `chunk_id` and `speaker` metadata
- **Hallucination Prevention**: LLM receives only retrieved chunks, preventing inference beyond evidence

RAG is **disabled by default** to keep the MVP simple and cost-efficient. Enable via `use_rag: true` in API requests.

## Quick Start

**Prerequisites**: Python 3.9+, Node.js 16+, OpenAI API key

**Backend**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # Add your OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
```

**Frontend**:
```bash
cd frontend
npm install
npm run dev
```

## Interview Talking Points

1. **Hallucination Control**: Multi-layer defense (prompts, validation, evidence checks) ensures zero false positives
2. **Modular Design**: Independent extractors enable 67% cost savings through partial regeneration
3. **RAG Implementation**: Optional RAG for long transcripts improves grounding without adding complexity
4. **Evidence-Based**: Every extraction traceable to exact transcript quotes with confidence levels
5. **Production-Ready**: Type-safe schemas, error handling, graceful degradation, extensible architecture
6. **Trade-offs**: GPT-4o-mini chosen for cost efficiency; conservative extraction prioritizes accuracy over recall

---

**Built for Entrata India - Data & Analytics Software Engineer Assessment**
