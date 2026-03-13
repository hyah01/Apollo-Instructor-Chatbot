# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""Dependency injection functions for FastAPI endpoints."""

from services.llm_service import LLMService
from services.session_service import SessionService
from services.rag_service import RAGService

_llm_service = None
_session_service = None
_rag_service = None


def get_llm_service() -> LLMService:
    """
    Get or create LLMService singleton instance.
    
    :return: Singleton instance of LLM service
    """
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service


def get_session_service() -> SessionService:
    """
    Get or create SessionService singleton instance.
    
    :return: Singleton instance of session service
    """
    global _session_service
    if _session_service is None:
        _session_service = SessionService()
    return _session_service


def get_rag_service() -> RAGService:
    """
    Get or create RAGService singleton instance.
    
    :return: Singleton instance of RAG service
    """
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
