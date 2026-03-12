# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
LLM Chat Endpoint

Handles chat requests and responses using LLM service and session management.
"""

# Imports
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict

from services.llm_service import LLMService
from services.session_service import SessionService
from core.dependencies import get_llm_service, get_session_service

# Router
router = APIRouter()


# Request Model
class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field(None, description="Session ID for conversation history")

# Response Model
class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str = Field(..., description="Assistant's response")
    session_id: str = Field(..., description="Session ID for this conversation")
    sources: List[Dict[str, str]] = Field(default_factory=list, description="Source citations")


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    req: Request,
    llm_service: LLMService = Depends(get_llm_service),
    session_service: SessionService = Depends(get_session_service)
) -> ChatResponse:
    """
    Chat endpoint - handles student questions with Socratic guidance.
    """
    session_id = request.session_id or req.state.session_id
    
    # Validate message
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        # Handle LLM request
        response = llm_service.handle_llm_request(request.message, session_id)
        
        # Validate response
        if not response:
            raise HTTPException(status_code=500, detail="LLM service returned None response")
        
        if not hasattr(response, 'response') or response.response is None:
            raise HTTPException(status_code=500, detail="LLM service returned invalid response: missing response field")
        
        # Return ChatResponse
        return ChatResponse(
            response=response.response,
            session_id=session_id,
            sources=response.sources if hasattr(response, 'sources') and response.sources else []
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=f"LLM service error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@router.delete("/chat")
async def clear_session(
    req: Request,
    session_service: SessionService = Depends(get_session_service)
) -> Dict[str, str]:
    """
    Clear conversation history for the current session.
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
    Get conversation history for the current session.
    """
    try:
        session_id = req.state.session_id
        history = session_service.get_conversation_history(session_id)
        return {"messages": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting history: {str(e)}")