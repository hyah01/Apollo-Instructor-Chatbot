# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
Tests for RAG Service

Run with: docker compose exec backend pytest tests/test_rag_service.py -v
"""

import pytest
import tempfile
import shutil
from pathlib import Path

from services.rag_service import RAGService
from core.settings import settings


class TestRAGService:
    """Test suite for RAGService"""
    
    @pytest.fixture
    def temp_dirs(self):
        """Create temporary directories for docs and chroma db"""
        # Create temp directories
        temp_docs = tempfile.mkdtemp()
        temp_chroma = tempfile.mkdtemp()
        
        yield {"docs": temp_docs, "chroma": temp_chroma}
        
        # Cleanup after test
        shutil.rmtree(temp_docs, ignore_errors=True)
        shutil.rmtree(temp_chroma, ignore_errors=True)
    
    @pytest.fixture
    def sample_doc_content(self):
        """Sample markdown content for testing"""
        return """# WELCOME TO LDB-005: From Assistant to Agent

        This is the introduction to course LDB-005.
        It covers advanced topics about AI agents.

        ## Learning Objectives

        Your goals are to:
        1. Develop an urgency scoring system
        2. Integrate Slack API

        ## Section LDB-005-1: Configure API Settings

        Set up configurations in `settings.development.toml`.

        ### Implementation Steps:

        1. **Update settings file:**
            ```toml
            [default.slack]
            webhook_url = "your-webhook-url"
            ```

        This section explains how to configure your API settings.

        ## Section LDB-005-2: Implement Urgency Scoring

        This section covers creating a system that calculates the Urgency Score.

        ### Key Concepts:

        - **Keyword scores**: 0-10 based on critical terms
        - **Attempt scores**: 0-10 based on repeated questions
        - **Sentiment scores**: 0-10 based on urgency indicators

        When you're ready, run the test:
        ```sh
        docker exec bootcamp-backend pytest -m 'course_05 and set_01'
        ```

        ## Section LDB-005-3: Implement Slack Integration

        This section covers Slack webhook integration for notifications.

        Use Slack Block Kit for rich formatting.
        """
    
    @pytest.fixture
    def rag_service_with_temp_dirs(self, temp_dirs, sample_doc_content):
        """Create RAGService with temporary directories and sample data"""
        # Override settings temporarily
        original_docs_path = settings.DOCS_PATH
        original_chroma_path = settings.CHROMA_DB_PATH
        
        settings.DOCS_PATH = temp_dirs["docs"]
        settings.CHROMA_DB_PATH = temp_dirs["chroma"]
        
        # Create sample doc file
        doc_path = Path(temp_dirs["docs"]) / "LDB-005-README.md"
        doc_path.write_text(sample_doc_content)
        
        # Create the service
        service = RAGService()
        
        yield service
        
        # Restore original settings
        settings.DOCS_PATH = original_docs_path
        settings.CHROMA_DB_PATH = original_chroma_path
    

    # ===================
    # Chunking Tests
    # ===================
    
    def test_chunk_document_creates_chunks(self, rag_service_with_temp_dirs, sample_doc_content):
        """Test that _chunk_document splits content into sections"""
        service = rag_service_with_temp_dirs
        
        chunks = service._chunk_document(sample_doc_content, "LDB-005", "LDB-005-README.md")
        
        # Should have intro + 3 sections
        assert len(chunks) >= 3, f"Expected at least 3 chunks, got {len(chunks)}"
        
        # Each chunk should have content and metadata
        for chunk in chunks:
            assert "content" in chunk
            assert "metadata" in chunk
            assert chunk["content"], "Chunk content should not be empty"
    
    def test_chunk_document_extracts_metadata(self, rag_service_with_temp_dirs, sample_doc_content):
        """Test that metadata is correctly extracted from section headers"""
        service = rag_service_with_temp_dirs
        
        chunks = service._chunk_document(sample_doc_content, "LDB-005", "LDB-005-README.md")
        
        # Find section 2 chunk
        section_2 = None
        for chunk in chunks:
            if chunk["metadata"].get("section_number") == 2:
                section_2 = chunk
                break
        
        assert section_2 is not None, "Should find section 2"
        assert section_2["metadata"]["course_id"] == "LDB-005"
        assert section_2["metadata"]["section_id"] == "LDB-005-2"
        assert "Urgency Scoring" in section_2["metadata"]["section_title"]
        assert section_2["metadata"]["source_file"] == "LDB-005-README.md"
    
    def test_chunk_document_preserves_content(self, rag_service_with_temp_dirs, sample_doc_content):
        """Test that full section content is preserved in chunks"""
        service = rag_service_with_temp_dirs
        
        chunks = service._chunk_document(sample_doc_content, "LDB-005", "LDB-005-README.md")
        
        # Find section about Slack
        slack_section = None
        for chunk in chunks:
            if "Slack" in chunk["metadata"].get("section_title", ""):
                slack_section = chunk
                break
        
        assert slack_section is not None, "Should find Slack section"
        assert "Slack Block Kit" in slack_section["content"], "Section content should include implementation details"
    
    def test_chunk_document_handles_intro(self, rag_service_with_temp_dirs, sample_doc_content):
        """Test that content before first section is captured as intro"""
        service = rag_service_with_temp_dirs
        
        chunks = service._chunk_document(sample_doc_content, "LDB-005", "LDB-005-README.md")
        
        # First chunk should be intro (section 0)
        intro_chunk = chunks[0]
        assert intro_chunk["metadata"]["section_number"] == 0
        assert intro_chunk["metadata"]["section_title"] == "Introduction"
        assert "WELCOME TO LDB-005" in intro_chunk["content"]
    

    # ===================
    # Indexing Tests
    # ===================
    
    def test_load_and_index_documents(self, rag_service_with_temp_dirs):
        """Test that documents are loaded and indexed into ChromaDB"""
        service = rag_service_with_temp_dirs
        
        # Index documents
        num_chunks = service.load_and_index_documents()
        
        assert num_chunks > 0, "Should index at least one chunk"
        
        # Verify collection has data
        count = service.collection.count()
        assert count == num_chunks, f"Collection should have {num_chunks} documents, got {count}"
    
    def test_should_reindex_first_run(self, rag_service_with_temp_dirs):
        """Test that _should_reindex returns True on first run"""
        service = rag_service_with_temp_dirs
        
        # First run - no hash file exists
        assert service._should_reindex() == True
    
    def test_should_reindex_after_indexing(self, rag_service_with_temp_dirs):
        """Test that _should_reindex returns False after indexing"""
        service = rag_service_with_temp_dirs
        
        # Index documents (saves hash)
        service.load_and_index_documents()
        
        # Should not need reindex now
        assert service._should_reindex() == False
    
    def test_hash_changes_on_doc_update(self, rag_service_with_temp_dirs, temp_dirs):
        """Test that hash changes when documents are modified"""
        service = rag_service_with_temp_dirs
        
        # Get initial hash
        hash1 = service._calculate_docs_hash()
        
        # Modify the document
        doc_path = Path(temp_dirs["docs"]) / "LDB-005-README.md"
        with open(doc_path, "a") as f:
            f.write("\n\n## Section LDB-005-99: New Section\n\nNew content here.")
        
        # Hash should be different
        hash2 = service._calculate_docs_hash()
        assert hash1 != hash2, "Hash should change when document is modified"
    

    # ===================
    # Retrieval Tests
    # ===================
    
    def test_retrieve_returns_results(self, rag_service_with_temp_dirs):
        """Test that retrieve returns relevant chunks"""
        service = rag_service_with_temp_dirs
        
        # Index first
        service.load_and_index_documents()
        
        # Query for urgency scoring
        results = service.retrieve("How do I implement urgency scoring?")
        
        assert results is not None
        assert "documents" in results
        assert len(results["documents"]) > 0, "Should return at least one result"
    
    def test_retrieve_finds_relevant_content(self, rag_service_with_temp_dirs):
        """Test that retrieve returns semantically relevant chunks"""
        service = rag_service_with_temp_dirs
        
        # Index first
        service.load_and_index_documents()
        
        # Query for Slack
        results = service.retrieve("How do I send Slack notifications?")
        
        # Check if any result mentions Slack
        all_docs = results.get("documents", [[]])[0]
        found_slack = any("Slack" in doc for doc in all_docs)
        
        assert found_slack, "Should retrieve content about Slack"
    
    def test_retrieve_with_course_filter(self, rag_service_with_temp_dirs):
        """Test that retrieve filters by course_id"""
        service = rag_service_with_temp_dirs
        
        # Index first
        service.load_and_index_documents()
        
        # Query with course filter
        results = service.retrieve("configuration", course_id="LDB-005")
        
        # All results should be from LDB-005
        all_metadatas = results.get("metadatas", [[]])[0]
        for metadata in all_metadatas:
            assert metadata["course_id"] == "LDB-005", f"Expected LDB-005, got {metadata['course_id']}"
    
    def test_retrieve_top_k_limit(self, rag_service_with_temp_dirs):
        """Test that retrieve respects top_k parameter"""
        service = rag_service_with_temp_dirs
        
        # Index first
        service.load_and_index_documents()
        
        # Query with top_k=2
        results = service.retrieve("section", top_k=2)
        
        all_docs = results.get("documents", [[]])[0]
        assert len(all_docs) <= 2, f"Should return at most 2 results, got {len(all_docs)}"
    

    # ===================
    # Course Detection Tests
    # ===================
    
    def test_detect_course_explicit_mention(self, rag_service_with_temp_dirs):
        """Test detection of explicit course mentions"""
        service = rag_service_with_temp_dirs
        
        # Test various formats
        assert service.detect_course_from_query("How do I do LDB-005 section 2?") == "LDB-005"
        assert service.detect_course_from_query("In ldb-003, how does RAG work?") == "LDB-003"
        assert service.detect_course_from_query("LDB-001 installation") == "LDB-001"
    
    def test_detect_course_no_mention(self, rag_service_with_temp_dirs):
        """Test that None is returned when no course is mentioned"""
        service = rag_service_with_temp_dirs
        
        result = service.detect_course_from_query("How do I implement urgency scoring?")
        assert result is None
    
    def test_detect_course_case_insensitive(self, rag_service_with_temp_dirs):
        """Test that course detection is case insensitive"""
        service = rag_service_with_temp_dirs
        
        assert service.detect_course_from_query("ldb-005") == "LDB-005"
        assert service.detect_course_from_query("LDB-005") == "LDB-005"
        assert service.detect_course_from_query("Ldb-005") == "LDB-005"
    
    def test_detect_course_with_space(self, rag_service_with_temp_dirs):
        """Test that course detection works with space instead of dash"""
        service = rag_service_with_temp_dirs
        
        assert service.detect_course_from_query("ldb 005") == "LDB-005"
        assert service.detect_course_from_query("LDB 005") == "LDB-005"
        assert service.detect_course_from_query("How do I do ldb 003?") == "LDB-003"
    
    def test_detect_course_natural_language(self, rag_service_with_temp_dirs):
        """Test that course detection works with natural language like 'course 5'"""
        service = rag_service_with_temp_dirs
        
        assert service.detect_course_from_query("course 5") == "LDB-005"
        assert service.detect_course_from_query("Course 5") == "LDB-005"
        assert service.detect_course_from_query("course 005") == "LDB-005"
        assert service.detect_course_from_query("course 05") == "LDB-005"
        assert service.detect_course_from_query("What about course 1?") == "LDB-001"
        assert service.detect_course_from_query("In course 6, how do I...") == "LDB-006"


    # ===================
    # Integration Test
    # ===================
    
    def test_full_pipeline(self, rag_service_with_temp_dirs):
        """Test the complete RAG pipeline: index → detect → retrieve"""
        service = rag_service_with_temp_dirs
        
        # 1. Index documents
        num_chunks = service.load_and_index_documents()
        assert num_chunks > 0
        
        # 2. User query with course mention
        query = "How do I configure settings in LDB-005?"
        
        # 3. Detect course
        detected_course = service.detect_course_from_query(query)
        assert detected_course == "LDB-005"
        
        # 4. Retrieve with filter
        results = service.retrieve(query, course_id=detected_course, top_k=3)
        
        # 5. Verify results
        assert results is not None
        all_docs = results.get("documents", [[]])[0]
        assert len(all_docs) > 0
        
        # At least one result should mention settings/configure
        found_relevant = any("settings" in doc.lower() or "configure" in doc.lower() for doc in all_docs)
        assert found_relevant, "Should find relevant content about settings"
