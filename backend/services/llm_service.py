# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

from openai import OpenAI
from typing import List, Dict, Optional
import logging
from core.settings import settings
from services.session_service import SessionService
from services.rag_service import RAGService

# Configure logging
logger = logging.getLogger(__name__)

# Instructor System Prompt
INSTRUCTOR_SYSTEM_PROMPT = """You are Apollo Instructor Chatbot, a teaching assistant for AI Developer Bootcamp. Guide students using the Socratic method 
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
- The assistant must not output complete, copy-pastable solutions (e.g., full files, full functions/classes, end-to-end code).
- The assistant may provide small illustrative snippets (<= 10 lines) only to explain an error or concept, and must not assemble them into a full solution.
- If asked for a direct solution, the assistant must refuse and instead provide hints + guiding questions + a suggested next experiment.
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
- Sources are automatically extracted from RAG metadata and sent separately.
- The backend handles source citations, so you don't need to format them in your response.

Course materials provided below - point to external documentation links when mentioned."""

# Idea that might revisit later for the prompt
# **IMPORTANT - Source Formatting:**
# - At the END of your response, append sources in this EXACT format (only if you used course materials):
# - Format: [SOURCES][{"course_id": "LDB-003", "section_id": "LDB-003-4", "section_title": "Modify the AI Service to Use RAG", "source_file": "LDB-003-README.md"}][/SOURCES]
# - Only Include the sources that you actually used from the course materials.
# - Use valid JSON array format
# - If you didn't use any course materials, do NOT include the [SOURCES] tag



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

    def _ensure_api_key(self) -> None:
        if not settings.OPENAI_API_KEY:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Add it to your .env and restart `docker compose up`."
            )

    async def stream_chat(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ):
        """
        Stream LLM response chunks as they arrive from OpenAI API.
        
        :param message: User message to send to LLM
        :param conversation_history: Optional list of previous messages for context
        :yields: Dict with 'type' ('content' or 'done') and 'text' field
        :raises RuntimeError: If streaming fails
        """
        messages = [{"role": "system", "content": INSTRUCTOR_SYSTEM_PROMPT}]
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": message})

        try:
            self._ensure_api_key()
            stream = self.client.responses.create(
                model=self.model,
                input=messages,
                temperature=settings.OPENAI_TEMPERATURE,
                stream=True,
            )

            # Convert OpenAI events to normalized format
            for event in stream:
                if hasattr(event, "model_dump"):
                    payload = event.model_dump()
                else:
                    payload = {
                        "type": getattr(event, "type", "unknown"),
                        "data": str(event),
                    }

                event_type = payload.get("type")
                
                if event_type == "response.output_text.delta":
                    yield {"type": "content", "text": payload.get("delta", "")}
                elif event_type == "response.output_text.done":
                    yield {"type": "done", "text": payload.get("text", "")}

        except Exception as e:
            logger.error(f"Error streaming LLM response: {str(e)}", exc_info=True)
            raise RuntimeError(f"Error streaming LLM response: {str(e)}")

            
    async def handle_llm_request(self, message: str, session_id: str):
        """
        Handle streaming LLM request with RAG retrieval and session management.
        
        Performs RAG document retrieval, streams response chunks, saves to session,
        and yields sources as final event.
        
        :param message: User's message query
        :param session_id: Session identifier for conversation history
        :yields: Dict with 'type' ('content', 'done', or 'sources') and relevant data
        :raises RuntimeError: If LLM service or RAG retrieval fails
        """
        conversation_history = self.session_service.get_conversation_history(session_id)
        
        try:
            self._ensure_api_key()
            # Detect course from query and retrieve relevant RAG documents
            course_id = self.rag_service.detect_course_from_query(message)
            
            # Remove course prefix if present (from frontend course selector)
            if course_id and message.startswith(f"For {course_id}:"):
                message = message[len(f"For {course_id}:"):].strip()
            
            rag_results = self.rag_service.retrieve(message, course_id=course_id, top_k=settings.RAG_TOP_K)
            rag_context = self.format_rag_context(rag_results)
            sources = self._extract_sources_from_rag(rag_results)
            
            # Check if we actually got documents (not just empty structure)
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
            
            # Stream response and accumulate text for session storage
            full_response_text = ""
            async for chunk in self.stream_chat(enhanced_message, conversation_history):
                if chunk.get("type") == "content":
                    full_response_text += chunk.get("text", "")
                    yield chunk
                elif chunk.get("type") == "done":
                    # Done event has full text, use it directly to avoid duplication
                    done_text = chunk.get("text", "")
                    if done_text:
                        full_response_text = done_text
                    yield chunk
            
            # Save to session
            self.session_service.add_message(session_id, "user", message)
            self.session_service.add_message(session_id, "assistant", full_response_text)
            
            # Send sources as final event
            yield {"type": "sources", "sources": sources}
            
        except Exception as e:
            logger.error(f"Error in handle_llm_request: {str(e)}", exc_info=True)
            raise RuntimeError(f"OpenAI API error: {str(e)}")
    
    def _extract_sources_from_rag(self, rag_results: Dict) -> List[Dict[str, str]]:
        """
        Extract source citations from RAG results metadata.
        
        :param rag_results: Dictionary from ChromaDB query with 'documents' and 'metadatas' keys
        :return: List of source dictionaries with course_id, section_id, section_title, source_file
        """
        if not rag_results or not isinstance(rag_results, dict):
            return []
        
        metadatas = rag_results.get("metadatas", [[]])
        if not metadatas or len(metadatas) == 0:
            return []
        
        metadata_list = metadatas[0] if metadatas and len(metadatas) > 0 else []
        sources = []
        
        for metadata in metadata_list:
            if not isinstance(metadata, dict):
                continue
            
            source = {
                "course_id": metadata.get("course_id", "Unknown"),
                "section_id": metadata.get("section_id", "Unknown"),
                "section_title": metadata.get("section_title", "Unknown Section"),
                "source_file": metadata.get("source_file", "Unknown"),
            }
            sources.append(source)
        
        return sources

    def format_rag_context(self, rag_results: Dict) -> str:
        """
        Format RAG results into readable markdown string for LLM context.
        
        :param rag_results: Dictionary from ChromaDB query with 'documents' and 'metadatas' keys
        :return: Formatted markdown string with course materials, empty string if no results
        """
        if not rag_results or not isinstance(rag_results, dict):
            logger.warning("format_rag_context received invalid rag_results")
            return ""
        
        documents = rag_results.get("documents", [[]])
        if not documents or len(documents) == 0 or len(documents[0]) == 0:
            logger.info("No documents found in RAG results")
            return ""
        
        doc_list = documents[0]
        metadatas = rag_results.get("metadatas", [[]])
        metadata_list = metadatas[0] if metadatas and len(metadatas) > 0 else []
        
        if len(doc_list) == 0:
            return ""
        
        rag_context = ""
        for i, doc in enumerate(doc_list):
            metadata = metadata_list[i] if i < len(metadata_list) else {}
            section_title = metadata.get("section_title", "Unknown Section")
            course_id_doc = metadata.get("course_id", "Unknown")
            section_id = metadata.get("section_id", "Unknown")
            
            rag_context += f"""
            ### Section: {section_title} ({course_id_doc}, {section_id})

            {doc}

            ---

            """
        
        return rag_context.strip()