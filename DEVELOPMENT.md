# Development Guide

## Prerequisites

- Docker and Docker Compose
- OpenAI API key

## Local Development Setup

### 1. Environment Variables

Docker Compose automatically reads environment variables from a `.env` file in the project root.

Create your `.env` file:
```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```bash
OPENAI_API_KEY=sk-your-actual-key-here
```

**Note:** The `.env` file is gitignored, so your API key won't be committed to the repository.

### 2. Start Services

```bash
docker compose up
```

This will start:
- Backend API on http://localhost:8112
- Redis on port 6380
- Frontend placeholder (M3 will add React app)

### 3. Test the API

```bash
# Health check
curl http://localhost:8112/health

# Chat endpoint
curl -X POST http://localhost:8112/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is LDB-001 about?",
    "session_id": "test-session-123"
  }'
```

## Project Structure

```
instructor-chatbot/
├── backend/
│   ├── api/
│   │   └── v1/
│   │       └── chat.py          # Chat API endpoint
│   ├── services/
│   │   ├── llm_service.py      # OpenAI LLM integration
│   │   └── session_service.py   # Redis session management
│   ├── main.py                 # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                    # M3: React app
├── docs/                        # M2: Course documents (volume mount)
├── docker-compose.yml
└── README.md
```

## Milestones

### M1: Backend Foundation ✅
- FastAPI skeleton
- Docker setup
- OpenAI LLM service
- Redis session management
- Basic /chat endpoint

### M2: RAG Pipeline (Next)
- Document ingestion
- ChromaDB integration
- Embedding generation
- Retrieval service
- Wire RAG into chat endpoint

### M3: Frontend
- React + TypeScript
- Chat interface
- Markdown rendering
- Course selector

### M4: Polish & Prompt Tuning
- System prompt refinement
- Source citations
- Edge case handling

## Testing

Run tests (when added):
```bash
docker compose exec backend pytest
```

## Troubleshooting

### Redis Connection Issues
- Ensure Redis container is healthy: `docker compose ps`
- Check Redis logs: `docker compose logs redis`

### OpenAI API Errors
- Verify `OPENAI_API_KEY` is set correctly in your `.env` file
- Check API key has sufficient credits
- Review error logs: `docker compose logs backend`
