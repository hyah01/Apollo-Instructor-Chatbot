# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

# Imports
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from core.settings import settings
from core.middleware import SessionMiddleware
from core.dependencies import get_rag_service

# Load environment variables
load_dotenv()


# Startup and shutdown events for the application
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events for the application.
    
    On startup: Initialize RAG service (indexes documents if needed)
    On shutdown: Cleanup resources
    """
    # Startup: Initialize RAG service (indexes documents if needed)
    rag_service = get_rag_service()
    rag_service.initialize()
    
    # Yield to the application
    yield
    
    # Shutdown (cleanup if needed)
    pass


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Interactive chatbot for AI Developer Bootcamp course guidance",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Add session middleware
app.add_middleware(SessionMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "instructor-chatbot-backend"}

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "endpoints": {
            "health": "/health",
            "chat": "/api/v1/chat",
            "version": "/api/v1/version"
        }
    }

# Include API router
from api.v1.api import api_router
app.include_router(api_router, prefix="/api/v1")

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
