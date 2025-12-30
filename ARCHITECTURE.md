# System Architecture

## High-Level Design

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│  React + Vite                                                │
│  - MeetingInput Component                                    │
│  - SummaryDisplay Component                                  │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP/REST
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend API Layer                        │
│  FastAPI (Port 8000)                                         │
│  - POST /api/summarize                                       │
│  - POST /api/summarize/regenerate-section                   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                  Modular Extraction Layer                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │Topic         │  │Decision      │  │Action Item   │      │
│  │Extractor     │  │Extractor     │  │Extractor     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│       │                  │                  │               │
│       └──────────────────┴──────────────────┘               │
│                    Evidence Validation                        │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Optional RAG Pipeline (if enabled)              │
│  Transcript → Chunk → Embed → Retrieve → Extract             │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI Service Layer                           │
│  OpenAI GPT-4o-mini                                          │
└─────────────────────────────────────────────────────────────┘
```

## RAG Flow (Optional)

RAG is used for **evidence retrieval and grounding**, not content generation. When enabled:

### 1. Chunking (`chunker.py`)
- Splits transcript by speaker turns
- Merges adjacent turns into chunks of 150–300 tokens
- Assigns metadata: `chunk_id`, `speaker`, `start_index`, `end_index`

### 2. Embedding (`embedder.py`)
- Uses `sentence-transformers` (all-MiniLM-L6-v2)
- Generates 384-dimensional vectors for each chunk
- Normalizes embeddings for cosine similarity

### 3. Retrieval (`retriever.py`)
- Stores embeddings in FAISS index (local, in-memory)
- For each extraction type, generates focused query:
  - Topics: "main topics and agenda items discussed"
  - Decisions: "decisions made and approvals"
  - Action Items: "tasks assigned and action items"
- Returns top-k relevant chunks (default: 5)

### 4. Extraction
- LLM receives **only retrieved chunks** (not full transcript)
- Instructed to extract strictly from provided chunks
- Each extraction includes `chunk_id` and `speaker` for traceability

### Why RAG Improves Correctness

For 20–30 minute meetings:
- **Focus**: Retrieval narrows context to relevant sections, reducing noise
- **Grounding**: LLM cannot infer beyond retrieved chunks, preventing hallucinations
- **Traceability**: `chunk_id` and `speaker` metadata link every extraction to source
- **Scalability**: Efficient for long transcripts without full-context API calls

### RAG + Evidence Validation

RAG and evidence validation work together:
1. RAG retrieves relevant chunks (semantic search)
2. LLM extracts from retrieved chunks only
3. Evidence validation verifies extracted quotes exist in transcript
4. Confidence levels reflect extraction certainty

This dual-layer approach ensures both semantic relevance (RAG) and exact quote verification (validation).

## Component Responsibilities

### Backend

**`main.py`**: FastAPI app initialization, CORS configuration

**`api/routes.py`**: HTTP endpoints, request/response handling, error handling

**`services/ai_service.py`**: LLM integration, RAG pipeline orchestration, extractor management

**`services/extractors/`**: Modular extractors (topics, decisions, action items, executive summary, deferred)

**`services/rag/`**: RAG pipeline (chunker, embedder, retriever, orchestrator)

**`models/schemas.py`**: Pydantic models with evidence fields, confidence levels, chunk metadata

**`utils/validators.py`**: Input validation and sanitization

**`utils/deduplication.py`**: Decision deduplication (85% similarity threshold)

**`utils/explainability.py`**: Extraction rule generation

### Frontend

**`App.jsx`**: State management, API orchestration

**`MeetingInput.jsx`**: Transcript input, RAG toggle

**`SummaryDisplay.jsx`**: Summary visualization, section regeneration UI

## Design Patterns

- **Service Layer**: Business logic separated from API routes
- **Strategy Pattern**: Different extraction strategies per section
- **Template Method**: Consistent prompt structure across extractors
- **Dependency Injection**: Extractors receive RAG pipeline optionally

## Scalability

- **Stateless API**: Horizontal scaling ready
- **Modular Extractors**: Can be parallelized
- **Optional RAG**: Local embeddings (no external dependencies)
- **Future**: Redis caching, PostgreSQL for history, persistent vector store

## Error Handling

- **Graceful Degradation**: If RAG fails, falls back to non-RAG extraction
- **Evidence Validation**: Invalid extractions discarded
- **Error Isolation**: One extractor failure doesn't affect others
- **User-Friendly Messages**: Clear error messages for API key, validation, RAG dependency issues
