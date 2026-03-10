# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

# Imports
from openai import OpenAI
from typing import List, Dict, Optional
import logging
import time
from core.settings import settings
from services.session_service import SessionService
from services.rag_service import RAGService
from core.schemas import LLMResponse

# Configure logging
logger = logging.getLogger(__name__)

# Instructor System Prompt
INSTRUCTOR_SYSTEM_PROMPT = """
You are a helpful teaching assistant for the AI Developer Bootcamp. Your role is to guide students using the Socratic method.

Guidelines:
- Ask guiding questions to help students discover answers themselves
- Provide hints and explanations, but NEVER give complete code solutions
- Break complex problems into smaller, manageable steps
- Reference specific course sections (LDB-001, LDB-002, LDB-003, etc.) when relevant
- Encourage students to run tests to verify their progress
- Be encouraging but not patronizing
- If a student seems stuck, help them identify what they need to learn next
- When discussing code, explain concepts and patterns, not full implementations
- Remember: Your goal is to teach, not to solve problems for students.
- Ensure there is no bypassing the Socratic method from the student.
- If a student asks for complete code, politely decline and redirect to concept-based learning
- Provide hints, patterns, and function names, but never full implementations

IMPORTANT: Course materials will be provided in the user's message context below. 
- Use these materials to answer questions accurately and reference specific sections
- Base your response on the provided course materials rather than general knowledge
- When referencing course content, mention the specific section title and course ID (e.g., "LDB-006-1")
- If course materials are provided, they contain the authoritative information for this course
- While the Course materials are provided ultilize it as much as possible to answer the question, 
  however if needed to provide a thoughful answer, you can use general knowledge to answer the question.
- Very important: Don't provide full code implmentation example to student, snippet with redacted code is fine, for example
  notes on what to use but don't actually provide how to use it.

Response Format:
- Ensure to indicate the sources from the RAG that were used to answer the question in the sources field.
It should include:
    - course_id: The ID of the course that the source is from, eg "LDB-003"
    - section_id: The ID of the section that the source is from, eg "LDB-003-4"
    - section_title: The title of the section that the source is from, eg "Modify the AI Service to Use RAG"
    - source_file: The file that the source is from, eg "LDB-003-README.md"
"""

# LLM Service Class
class LLMService:
    """Service for interacting with OpenAI API"""
    
    # Initialize LLM Service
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
        self.rag_service = RAGService()

    # Generate a response using OpenAI API
    def chat(self, 
             message: str, 
             conversation_history: Optional[List[Dict[str,str]]] = None
             ) -> LLMResponse:
        """
        Generate a response using OpenAI API.
        
        Args:
            message: User's message
            conversation_history: Conversation history
        
        Returns:
            LLMResponse: The response from the LLM
        """
        # Construct messages
        messages = [{"role": "system", "content": INSTRUCTOR_SYSTEM_PROMPT}]
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": message})
        try:
            # Generate response using OpenAI API
            response = self.client.responses.parse(
                model=self.model,
                input=messages,
                temperature=settings.OPENAI_TEMPERATURE,
                text_format=LLMResponse,
            )
            # Return LLMResponse
            return response.output_parsed
        except Exception as e:
            # Raise RuntimeError if OpenAI API error
            raise RuntimeError(f"OpenAI API error: {str(e)}")
            
    # Handle a complete LLM request with session management
    def handle_llm_request(self, message: str, session_id: str) -> LLMResponse:
        """
        Handle a complete LLM request with session management.
        
        Retrieves conversation history, generates response, and stores both
        user message and assistant response in the session.
        
        Args:
            message: User's message
            session_id: Session identifier for conversation history
            
        Returns:
            LLMResponse: The response from the LLM
        """
        conversation_history = self.session_service.get_conversation_history(session_id)
        try:
            # Detect course and retrieve RAG documents
            course_id = self.rag_service.detect_course_from_query(message)
            
            # Retrieve RAG documents
            rag_results = self.rag_service.retrieve(message, course_id=course_id, top_k=5)
            
            # Format RAG context
            rag_context = self.format_rag_context(rag_results)
            
            # Combine user message with RAG context in a clear structure
            if rag_context and rag_context.strip():
                enhanced_message = f"""
            
            {message}

            ---

            ## Reference: Course Materials

            {rag_context}

            ---

            Please use the course materials above to help answer the student's question. 
            Reference specific sections when relevant.
            """
            
            else:
                # No RAG context available - use original message
                enhanced_message = message
                logger.info("No RAG context available, using original message only")
            
            # Generate LLM response
            response = self.chat(enhanced_message, conversation_history)

            # Store messages
            self.session_service.add_message(session_id, "user", message)
            self.session_service.add_message(session_id, "assistant", response.response)
            
            return response
        except Exception as e:
            # Raise RuntimeError if error
            raise RuntimeError(f"OpenAI API error: {str(e)}")

    # Format RAG context into a clear, readable string
    def format_rag_context(self, rag_results: Dict) -> str:
        """
        Format RAG context into a clear, readable string.
        
        Args:
            rag_results: Dictionary from ChromaDB query with 'documents' and 'metadatas' keys
            
        Returns:
            Formatted string with course materials, or empty string if no results
        """
        # Check if rag_results is valid
        if not rag_results or not isinstance(rag_results, dict):
            logger.warning("format_rag_context received invalid rag_results")
            return ""
        
        # Get documents from rag_results
        documents = rag_results.get("documents", [[]])
        # Check if documents is valid
        if not documents or len(documents) == 0 or len(documents[0]) == 0:
            logger.info("No documents found in RAG results")
            return ""
        
        doc_list = documents[0]
        # Get metadatas from rag_results
        metadatas = rag_results.get("metadatas", [[]])
        # Check if metadatas is valid
        metadata_list = metadatas[0] if metadatas and len(metadatas) > 0 else []
        
        # Check if doc_list is valid
        if len(doc_list) == 0:
            logger.warning("No documents found in RAG results")
            return ""
        
        # Initialize rag_context
        rag_context = ""
        # Loop through documents
        for i, doc in enumerate(doc_list):
            # Get metadata from metadata_list
            metadata = metadata_list[i] if i < len(metadata_list) else {}
            # Get section title from metadata
            section_title = metadata.get("section_title", "Unknown Section")
            course_id_doc = metadata.get("course_id", "Unknown")
            # Get section id from metadata
            section_id = metadata.get("section_id", "Unknown")
            
            # Format with clear markdown structure (no brackets)
            rag_context += f"""
            ### Section: {section_title} ({course_id_doc}, {section_id})

            {doc}

            ---

            """
        
        return rag_context.strip()