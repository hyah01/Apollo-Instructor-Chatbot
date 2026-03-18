# Apollo Instructor Chatbot

A streaming AI-powered teaching assistant chatbot that helps students learn through the Socratic method. Built with FastAPI, React, and OpenAI, featuring RAG (Retrieval Augmented Generation) for course material retrieval and real-time streaming responses.

## Features

- ✅ **Streaming Responses**: Real-time text streaming for better user experience
- ✅ **RAG Integration**: Retrieves relevant course materials from ChromaDB vector database
- ✅ **Source Citations**: Displays which course sections were used to answer questions
- ✅ **Session Management**: Redis-based conversation history with TTL
- ✅ **Course Filtering**: Filter questions by specific course (LDB-001 through LDB-006)
- ✅ **Markdown Support**: Assistant responses render with GitHub Flavored Markdown
- ✅ **Socratic Method**: Guides students with questions and hints, not full solutions

## Prerequisites

- Docker and Docker Compose
- OpenAI API key
- (Optional) Node.js 18+ and Python 3.11+ for local development

## Quick Start

1. **Clone the repository**
   ```bash
   git clone https://gitlab.techempower.com/ai-bootcamp/apollo-instructor.git
   cd apollo-instructor
   ```

   **Or if you have an existing repository:**
   ```bash
   cd existing_repo
   git remote add origin https://gitlab.techempower.com/ai-bootcamp/apollo-instructor.git
   git branch -M main
   git push -uf origin main
   ```

2. **Create `.env` file**
   ```bash
   echo "OPENAI_API_KEY=sk-your-key-here" > .env
   ```

3. **Start services**
   ```bash
   docker compose up
   ```

4. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8112
   - API Docs: http://localhost:8112/docs
   - Redis Insight: http://localhost:5550

## Detailed Setup

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```bash
# Required
OPENAI_API_KEY=sk-your-openai-api-key

# Optional (defaults shown)
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.7
REDIS_URL=redis://redis:6379
SESSION_TTL=86400  # 24 hours in seconds
DOCS_PATH=/app/docs
CHROMA_DB_PATH=/app/chroma_db
FRONTEND_URL=http://localhost:5173
```

### Docker Services

The application consists of 4 services:

- **backend**: FastAPI application (port 8112)
- **frontend**: React + Vite development server (port 5173)
- **redis**: Session storage (port 6380)
- **insight**: Redis Insight UI (port 5550)

### First Run

On first startup, the backend will:
1. Check for course documents in `./docs/`
2. Index documents into ChromaDB if needed
3. Create vector embeddings for semantic search

Documents are automatically reindexed if they change (based on file hash).

## Development

### Running Locally (Without Docker)

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export OPENAI_API_KEY=sk-your-key
export REDIS_URL=redis://localhost:6379
export DOCS_PATH=./docs
export CHROMA_DB_PATH=./chroma_db

# Run Redis (if not using Docker)
redis-server

# Start backend
uvicorn main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend
npm install

# Generate API client from OpenAPI spec
npm run generate-api

# Start dev server
npm run dev
```

### Project Structure

```
instructor-chatbot/
├── backend/
│   ├── api/v1/endpoints/    # API endpoints
│   ├── core/                # Settings, schemas, dependencies
│   ├── services/             # Business logic (LLM, RAG, Session)
│   └── main.py              # FastAPI app entry point
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── api/generated/   # Auto-generated API client
│   │   └── types/           # TypeScript types
│   └── package.json
├── docs/                    # Course markdown files
└── docker-compose.yml
```

## Architecture

### Backend

- **FastAPI**: REST API with Server-Sent Events (SSE) for streaming
- **OpenAI API**: LLM responses with streaming support
- **ChromaDB**: Vector database for semantic document search
- **Redis**: Session storage for conversation history

### Frontend

- **React + TypeScript**: Component-based UI
- **Vite**: Fast development server
- **ReactMarkdown**: Markdown rendering for assistant responses
- **SSE Client**: Real-time streaming message updates

### Data Flow

1. User sends message → Frontend
2. Frontend → Backend API (`/api/v1/chat`)
3. Backend performs RAG retrieval from ChromaDB
4. Backend streams LLM response chunks via SSE
5. Backend sends sources as final SSE event
6. Frontend updates UI in real-time
7. Messages saved to Redis session

## API Endpoints

### Chat

- `POST /api/v1/chat` - Stream chat response with RAG
  - Request: `{ "message": "What is RAG?", "session_id": "optional" }`
  - Response: Server-Sent Events stream

- `GET /api/v1/chat/history` - Get conversation history
- `DELETE /api/v1/chat` - Clear conversation history

### RAG Debug (Development)

- `GET /api/v1/rag/status` - Check RAG service status
- `POST /api/v1/rag/reindex` - Force reindex documents
- `GET /api/v1/rag/search?query=...` - Search documents
- `GET /api/v1/rag/chunks` - List indexed chunks

### Health

- `GET /health` - Health check endpoint
- `GET /version` - Application version

## Course Documents

Place course markdown files in the `./docs/` directory:

- `README.md` - LDB-001 course (default)
- `LDB-002-README.md` - Course 2
- `LDB-003-README.md` - Course 3
- etc.

Documents are automatically chunked by section headers matching the pattern:
```
## Section LDB-XXX-N: Section Title
```

## Troubleshooting

### Backend won't start

- Check that `.env` file exists with `OPENAI_API_KEY`
- Verify Redis is running: `docker compose ps`
- Check logs: `docker compose logs backend`

### Frontend can't connect to backend

- Verify backend is running on port 8112
- Check `VITE_API_BASE_URL` in frontend environment
- Check CORS settings in backend

### Documents not indexing

- Verify files exist in `./docs/` directory
- Check backend logs for indexing errors
- Force reindex: `POST /api/v1/rag/reindex`

### No sources appearing

- Ensure RAG documents are indexed
- Check that course selector matches document course IDs
- Verify ChromaDB collection has documents: `GET /api/v1/rag/status`

## Contributing

1. Create a feature branch
2. Make your changes
3. Ensure code follows existing style (reStructuredText docstrings for Python, JSDoc for TypeScript)
4. Test locally with Docker Compose
5. Submit a pull request

## License

© 2026 TechEmpower. All rights reserved.
