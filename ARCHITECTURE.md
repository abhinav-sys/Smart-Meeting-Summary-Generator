# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│  React + Vite (Port 5173)                                    │
│  - MeetingInput Component                                    │
│  - SummaryDisplay Component                                  │
│  - Section Regeneration UI                                   │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP/REST API
                        │ (JSON)
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend API Layer                        │
│  FastAPI (Port 8000)                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  API Routes (routes.py)                              │   │
│  │  - POST /api/summarize                                │   │
│  │  - POST /api/summarize/regenerate-section            │   │
│  │  - GET /api/health                                    │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│  ┌───────────────▼──────────────────────────────────────┐   │
│  │  Validation Layer (validators.py)                   │   │
│  │  - Input sanitization                                │   │
│  │  - Length validation                                 │   │
│  └───────────────┬──────────────────────────────────────┘   │
└──────────────────┼───────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                      Service Layer                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  AI Service (ai_service.py)                          │   │
│  │  - LLM integration                                    │   │
│  │  - Response parsing                                   │   │
│  │  - Error handling                                     │   │
│  └───────────────┬──────────────────────────────────────┘   │
│                  │                                           │
│  ┌───────────────▼──────────────────────────────────────┐   │
│  │  Prompt Service (prompt_service.py)                  │   │
│  │  - Topic extraction prompts                          │   │
│  │  - Decision extraction prompts                       │   │
│  │  - Action item extraction prompts                    │   │
│  │  - Combined prompt for efficiency                   │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────┬───────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                      AI Model Layer                           │
│  OpenAI GPT-4o-mini                                          │
│  - Structured JSON output                                     │
│  - Low temperature (0.1) for consistency                     │
│  - Hallucination prevention                                  │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Summary Generation Flow

```
User Input (Transcript)
    │
    ▼
Frontend: MeetingInput Component
    │
    ▼
POST /api/summarize
    │
    ▼
Backend: Validation (length, format)
    │
    ▼
AI Service: extract_summary()
    │
    ├─► Prompt Service: get_combined_prompt()
    │
    ▼
OpenAI API: GPT-4o-mini
    │
    ▼
AI Service: Parse JSON response
    │
    ▼
Pydantic Models: Validate structure
    │
    ▼
API Response: SummaryResponse
    │
    ▼
Frontend: SummaryDisplay Component
    │
    ▼
User: View structured summary
```

### 2. Section Regeneration Flow

```
User: Click "Regenerate" on a section
    │
    ▼
Frontend: SummaryDisplay Component
    │
    ▼
POST /api/summarize/regenerate-section
    │
    ├─► Body: {transcript, section}
    │
    ▼
Backend: Validate section type
    │
    ▼
AI Service: Targeted extraction
    │
    ├─► Prompt Service: get_{section}_prompt()
    │
    ▼
OpenAI API: Single section extraction
    │
    ▼
API Response: {section, data}
    │
    ▼
Frontend: Update specific section
```

## Component Responsibilities

### Backend Components

#### `main.py`
- FastAPI application initialization
- CORS middleware configuration
- Route registration

#### `api/routes.py`
- HTTP endpoint definitions
- Request/response handling
- Error handling and status codes

#### `services/ai_service.py`
- LLM API integration (OpenAI)
- Response parsing and validation
- Error handling for AI calls
- Temperature and parameter management

#### `services/prompt_service.py`
- Prompt template generation
- Hallucination prevention instructions
- Section-specific prompts
- Combined prompt for efficiency

#### `models/schemas.py`
- Pydantic data models
- Input validation
- Output structure definition
- Type safety

#### `utils/validators.py`
- Input sanitization
- Length validation
- Format checking

### Frontend Components

#### `App.jsx`
- Main application component
- State management (summary, loading, error)
- API call orchestration
- Transcript storage

#### `MeetingInput.jsx`
- Text input for transcripts
- Sample data loading
- Form submission handling

#### `SummaryDisplay.jsx`
- Summary visualization
- Section-level regeneration UI
- JSON output display
- Edit workflow support

## Design Patterns

### 1. Service Layer Pattern
- Business logic separated from API routes
- Easy to test and mock
- Clear separation of concerns

### 2. Dependency Injection (Future)
- Currently using singleton pattern
- Can be upgraded to proper DI for testing

### 3. Strategy Pattern (Implicit)
- Different prompt strategies for different sections
- Easy to add new extraction types

### 4. Template Method Pattern
- Prompt templates with consistent structure
- Reusable across different extraction types

## Scalability Considerations

### Horizontal Scaling
- Stateless API design
- No session storage
- Can run multiple instances behind load balancer

### Vertical Scaling
- Async FastAPI for concurrent requests
- Efficient prompt design (single API call for full summary)

### Future Enhancements
- **Caching**: Redis for transcript/summary caching
- **Queue System**: Celery for async processing of long transcripts
- **Database**: PostgreSQL for meeting history and RAG
- **Vector Store**: For semantic search in past meetings

## Security Considerations

### Current Implementation
- Input validation and sanitization
- Environment variable for API keys
- CORS configuration

### Production Recommendations
- Rate limiting
- Authentication/authorization
- API key rotation
- Input sanitization (XSS prevention)
- HTTPS enforcement
- Request logging and monitoring

## Error Handling Strategy

### Backend
- Try-catch blocks around AI calls
- Validation errors return 400
- AI service errors return 500 with details
- Graceful degradation

### Frontend
- Network error handling
- User-friendly error messages
- Loading states
- Retry mechanisms (future)

## Testing Strategy (Future)

### Unit Tests
- Prompt generation
- Response parsing
- Validation logic

### Integration Tests
- API endpoint testing
- End-to-end flow testing
- Mock AI responses

### Hallucination Tests
- Test with transcripts missing decisions
- Verify null handling
- Test edge cases

