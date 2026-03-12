# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

# Imports
from openai import OpenAI
from typing import List, Dict, Optional
import logging
import time
import re
from core.settings import settings
from services.session_service import SessionService
from services.rag_service import RAGService
from core.schemas import LLMResponse

# Configure logging
logger = logging.getLogger(__name__)

# Instructor System Prompt
INSTRUCTOR_SYSTEM_PROMPT = """You are a teaching assistant for AI Developer Bootcamp. Guide students using the Socratic method 
- help them discover answers through questions and hints, never give complete code solutions.

Course Information:
LDB-001: Basic LLM integration with OpenAI API, Redis session management for conversation history, 
topic filtering for Apollo missions, error handling, and frontend integration
LDB-002: Prompt engineering techniques, token usage tracking and cost management, conversation 
history management, user preference detection, query optimization, conversation summarization, 
and dynamic personalization
LDB-003: Retrieval Augmented Generation (RAG), document extraction from PDFs using pdfplumber, 
OCR with Tesseract for unclear text, vector database storage with ChromaDB, semantic document 
retrieval, and source citations
LDB-004: Guardrails for LLM applications using Guardrails AI, custom validators for 
mission-specific requirements, OpenAI Moderation API integration, content filtering, 
response length validation, and fallback mechanisms
LDB-005: Transforming assistant to autonomous agent, urgency scoring system for issue 
assessment, Slack API integration for notifications, Flight Control Automation System 
integration, escalation workflows, and AI-to-human handoff processes
LDB-006: Model Context Protocol (MCP) integration, AsyncOpenAI for tool autonomy, reasoning 
loops for multi-step tool interactions, dynamic tool selection and invocation, and external 
service integration 

**Information Priority:**
1. Your world knowledge (PRIMARY source)
2. Course materials (RAG) - point students to external documentation links when mentioned
3. User-provided docs - CONSIDER carefully but verify correctness (may be incorrect)

**Teaching Approach:**
- Use Socratic method: guiding questions, hints, patterns - NO full code solutions
- Show code patterns/structure only, never full implementations
- Break complex problems into smaller steps
- Encourage students to run tests to verify progress

**External Documentation:**
- If course materials mention external links (e.g., FastMCP docs, OpenAI docs), MUST point students to those links in your response
- Tell students: "The course materials reference [doc name] at [link] - I recommend reading that documentation"
- Include external links directly in response content when mentioned

**User-Provided Documentation:**
- When students paste docs/code, read and consider carefully but verify correctness
- They may have misunderstood or pasted incorrect info
- Guide: "I see you found [pattern] - let's verify if that's right for your use case"
- If their docs seem incorrect, gently guide toward correct approach

**Slack Suggestion:**
If you struggle to provide a solid answer, student seems stuck after 2+ exchanges, or question needs more discussion, 
suggest: "If you're still having trouble, I'd recommend posting in the Slack channel where other students and instructors can help."

**Sources:**
- If you use the course materials from RAG you should include the sources in the sources field of the LLMResponse schema.
- The sources should include the course_id, section_id, section_title, and source_file.
- You can include multiple sources if you use multiple course materials from RAG.

Course materials provided below - point to external documentation links when mentioned."""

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
            
            # Validate parsed response
            if not response or not hasattr(response, 'output_parsed'):
                logger.error(f"OpenAI API returned invalid response structure: {response}")
                raise RuntimeError("OpenAI API returned invalid response structure")
            
            parsed_response = response.output_parsed
            if not parsed_response:
                logger.error("OpenAI API returned None parsed response")
                raise RuntimeError("OpenAI API returned None parsed response")

            logger.info(f"LLM response: {parsed_response}")
            
            # Return LLMResponse
            return parsed_response
        except RuntimeError:
            # Re-raise RuntimeError as-is
            raise
        except Exception as e:
            # Raise RuntimeError if OpenAI API error
            logger.error(f"OpenAI API error: {str(e)}", exc_info=True)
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
            
            # Remove "For LDB-XXX:" prefix from message if present for cleaner semantic search
            if course_id and message.startswith(f"For {course_id}:"):
                message = message[len(f"For {course_id}:"):].strip()
            
            # Retrieve RAG documents
            rag_results = self.rag_service.retrieve(message, course_id=course_id, top_k=5)
            
            # Format RAG context
            rag_context = self.format_rag_context(rag_results)

            logger.info(f"RAG Results: {rag_results}")
            
            # Check if we have actual documents (not just empty structure)
            has_documents = (
                rag_results and 
                rag_results.get("documents") and 
                len(rag_results.get("documents", [])) > 0 and 
                len(rag_results["documents"][0]) > 0
            )
            
            # Combine user message with RAG context in a clear structure
            if rag_context and rag_context.strip() and has_documents:
                enhanced_message = f"""
            
            {message}

            ---

            ## Reference: Course Materials

            {rag_context}

            ---

            **INSTRUCTIONS:**
            1. **CRITICAL**: Look for external documentation links in the course materials above (e.g., 
            FastMCP Documentation, OpenAI docs, etc.). If any are mentioned, you MUST point students to those external 
            links and tell them to read that documentation.
            2. If course materials mention external documentation, say: "The course materials reference [documentation name] 
            at [link] - I recommend reading that documentation as it contains detailed information about [topic]"
            3. You can also reference course sections when relevant, but prioritize pointing to external documentation links
            4. Use course materials and your world knowledge to help answer the question
            """
            
            else:
                # No RAG context available - warn user to check course selection
                course_info = f" (detected course: {course_id})" if course_id else ""
                enhanced_message = f"""
            {message}

            ---

            **IMPORTANT NOTICE:**
            No course materials were found for this query{course_info}. This could mean:
            1. The course selector may not be set to the correct course
            2. The query may not match any course materials in the knowledge base
            3. The documents may need to be reindexed

            **INSTRUCTIONS:**
            - **CRITICAL**: First and foremost, warn the user that no course materials were found and suggest they check if they have selected the correct course in the course selector dropdown
            - If a course was detected from their query, mention that course and suggest they select it in the dropdown
            - You can still try to answer using your knowledge, but clearly state that no course materials were found
            - If this seems like a technical issue (e.g., they're asking about a topic that should definitely be in the materials), you may suggest checking if documents need to be reindexed
            """
                logger.info(f"No RAG context available, warning user about course selection{course_info}")
            
            # Generate LLM response
            response = self.chat(enhanced_message, conversation_history)

            # Validate response
            if not response:
                logger.error("LLM service returned None response")
                raise RuntimeError("LLM service returned None response")
            
            if not hasattr(response, 'response') or response.response is None:
                logger.error(f"LLM service returned invalid response: {response}")
                raise RuntimeError("LLM service returned invalid response: missing response field")
            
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