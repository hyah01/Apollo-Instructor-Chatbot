# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""Chat endpoint - handles streaming chat requests with RAG."""

from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
import json
from services.llm_service import LLMService
from services.session_service import SessionService
from core.dependencies import get_llm_service, get_session_service
from core.settings import settings

router = APIRouter()

# Single user-facing message for API key / auth errors so the frontend can show it as-is.
_API_KEY_MESSAGE = (
    "Your OpenAI API key looks invalid or is missing. Check your .env and restart: docker compose up"
)


def _user_facing_message(exc: Exception) -> str:
    """Return a clean message for the client; normalize API key / auth noise."""
    msg = str(exc).strip() or "An error occurred"
    lower = msg.lower()
    if (
        "api_key" in lower
        or "api key" in lower
        or "invalid_api_key" in lower
        or "incorrect api key" in lower
        or "authentication" in lower
        or "openai_api_key" in lower
        or "not set" in lower
    ):
        return _API_KEY_MESSAGE
    return msg


class ChatRequest(BaseModel):
    """Chat request payload."""
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field(None, description="Session ID for conversation history")


@router.post("/chat")
async def chat(
    request: ChatRequest,
    req: Request,
    llm_service: LLMService = Depends(get_llm_service),
    session_service: SessionService = Depends(get_session_service)
) -> StreamingResponse:
    """
    Stream chat response with RAG retrieval and session management.
    
    :param request: Chat request with message and optional session_id
    :param req: FastAPI request object for session state
    :param llm_service: Injected LLM service dependency
    :param session_service: Injected session service dependency
    :return: StreamingResponse with Server-Sent Events (SSE) format
    :raises HTTPException: If message is empty or service errors occur
    """
    session_id = request.session_id or req.state.session_id
    
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is not set. Add it to your .env and restart `docker compose up`.",
        )
    
    try:
        async def stream_llm_response():
            try:
                async for chunk in llm_service.handle_llm_request(request.message, session_id):
                    yield f"data: {json.dumps(chunk)}\n\n"
            except Exception as e:
                err = {"type": "error", "message": _user_facing_message(e)}
                yield f"data: {json.dumps(err)}\n\n"

        return StreamingResponse(stream_llm_response(), media_type="text/event-stream")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=_user_facing_message(e))


@router.delete("/chat")
async def clear_session(
    req: Request,
    session_service: SessionService = Depends(get_session_service)
) -> Dict[str, str]:
    """
    Clear conversation history for current session.
    
    :param req: FastAPI request object for session state
    :param session_service: Injected session service dependency
    :return: Success message
    :raises HTTPException: If session clearing fails
    """
    try:
        session_id = req.state.session_id
        session_service.clear_session(session_id)
        return {"message": "Session cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing session: {str(e)}")


@router.get("/chat/history")
async def get_history(
    req: Request,
    session_service: SessionService = Depends(get_session_service)
) -> Dict[str, List[Dict[str, str]]]:
    """
    Get conversation history for current session.
    
    :param req: FastAPI request object for session state
    :param session_service: Injected session service dependency
    :return: Dictionary with 'messages' key containing conversation history
    :raises HTTPException: If history retrieval fails
    """
    try:
        session_id = req.state.session_id
        history = session_service.get_conversation_history(session_id)
        return {"messages": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting history: {str(e)}")