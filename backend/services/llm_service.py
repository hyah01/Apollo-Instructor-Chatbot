# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

from openai import OpenAI
from typing import List, Dict, Optional
from core.settings import settings
from services.session_service import SessionService

INSTRUCTOR_SYSTEM_PROMPT = """You are a helpful teaching assistant for the AI Developer Bootcamp. Your role is to guide students using the Socratic method.

Guidelines:
- Ask guiding questions to help students discover answers themselves
- Provide hints and explanations, but NEVER give complete code solutions
- Break complex problems into smaller, manageable steps
- Reference specific course sections (LDB-001, LDB-002, LDB-003, etc.) when relevant
- Encourage students to run tests to verify their progress
- Be encouraging but not patronizing
- If a student seems stuck, help them identify what they need to learn next
- When discussing code, explain concepts and patterns, not full implementations
- Remember: Your goal is to teach, not to solve problems for students."""

class LLMService:
    """Service for interacting with OpenAI API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY from settings)
        """

        api_key = api_key or settings.OPENAI_API_KEY
        self.client = OpenAI(api_key=api_key)
        self.session_service = SessionService()
        self.model = settings.OPENAI_MODEL

    def chat(self, message: str, conversation_history: Optional[List[Dict[str,str]]] = None) -> str:
        """Generate a response using OpenAI API."""
        messages = [{"role": "system", "content": INSTRUCTOR_SYSTEM_PROMPT}]
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": message})
        try:
            response = self.client.responses.create(
                model=self.model,
                input=messages,
                temperature=settings.OPENAI_TEMPERATURE,
            )
            return response.output_text
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")

    def handle_llm_request(self, message: str, session_id: str) -> str:
        """
        Handle a complete LLM request with session management.
        
        Retrieves conversation history, generates response, and stores both
        user message and assistant response in the session.
        
        Args:
            message: User's message
            session_id: Session identifier for conversation history
            
        Returns:
            Assistant's response text
        """
        conversation_history = self.session_service.get_conversation_history(session_id)

        try:
            response_text = self.chat(message, conversation_history)
            self.session_service.add_message(session_id, "user", message)
            self.session_service.add_message(session_id, "assistant", response_text)
            return response_text
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")