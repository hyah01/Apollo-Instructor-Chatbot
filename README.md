# Instructor Chatbot - Phase 1

## Quick Start

```bash
# 1. Create .env file with your OpenAI API key
echo "OPENAI_API_KEY=sk-your-key-here" > .env

# 2. Start services (backend + redis)
docker compose up

# 3. Test the API
curl http://localhost:8112/health
```

**Note:** Frontend (M3) is not included yet. Use the API directly or curl for testing.

## Architecture

- **Backend**: FastAPI with OpenAI integration (M1: direct LLM, M2: will add RAG/ChromaDB)
- **Frontend**: React + TypeScript chat interface (M3)
- **Redis**: Session management for conversation history

## Development

See [DEVELOPMENT.md](./DEVELOPMENT.md) for setup instructions.

## Features

### M1: Backend Foundation ✅
- ✅ FastAPI app with health check
- ✅ OpenAI LLM service with Socratic system prompt
- ✅ Direct LLM responses (no RAG yet)
- ✅ Session-based conversation history (Redis)
- ✅ Basic /api/v1/chat endpoint

### M2: RAG Pipeline (Next)
- Document ingestion and ChromaDB integration
- Answers questions about all 6 courses (LDB-001 through LDB-006)
- Source citations (which course/section)
- Course document updates without rebuild (volume mount)

### M3: Frontend (Future)
- React chat interface
- Markdown rendering
- Course selector

## Phase 2 (Future)

- Student code analysis
- Test result awareness
- Targeted hints based on progress
