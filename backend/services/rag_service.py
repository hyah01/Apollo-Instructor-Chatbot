# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""RAG service - handles document ingestion, embedding, and semantic retrieval."""

import re
import json
import hashlib
from typing import List, Dict, Optional
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions
import logging

from core.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


DISTANCE_THRESHOLD = settings.DISTANCE_THRESHOLD


class RAGService:
    """RAG service for course document search and retrieval."""
    
    def __init__(self):
        """
        Initialize ChromaDB and OpenAI clients.
        """
        self.docs_path = Path(settings.DOCS_PATH)
        self.hash_file_path = Path(settings.CHROMA_DB_PATH) / settings.HASH_FILE
        
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
        self.embedding_function = None
        if settings.OPENAI_API_KEY:
            self.embedding_function = embedding_functions.OpenAIEmbeddingFunction(
                api_key=settings.OPENAI_API_KEY,
                model_name=settings.EMBEDDING_MODEL,
            )
        self.collection = self.chroma_client.get_or_create_collection(
            name=settings.COLLECTION_NAME,
            embedding_function=self.embedding_function,
        )
    
    def initialize(self) -> None:
        """
        Initialize RAG service - checks if reindexing is needed and loads documents.
        
        :raises: RuntimeError: If OPENAI_API_KEY is not set
        :raises: FileNotFoundError: If files are not found at the docs path
        :raises: Exception: If an error occurs while initializing the RAG service
        """
        logger.info(f"RAG Service initializing. Docs path: {self.docs_path}")
        logger.info(f"Docs path exists: {self.docs_path.exists()}")
        
        if self.docs_path.exists():
            files = list(self.docs_path.glob("*.md"))
            logger.info(f"Found {len(files)} markdown files: {[f.name for f in files]}")
        
        if not settings.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY is not set; skipping RAG indexing on startup")
            return

        try:
            if self._should_reindex():
                logger.info("Reindexing required, starting document indexing...")
                num_chunks = self.load_and_index_documents()
                logger.info(f"Documents reindexed successfully: {num_chunks} chunks")
            else:
                logger.info("Documents already indexed, skipping reindex")
        except Exception as e:
            logger.error(f"Failed to initialize RAG service: {e}", exc_info=True)
    
    def _should_reindex(self) -> bool:
        """
        Check if documents have changed and need reindexing by comparing hashes.
        
        :returns: True if documents have changed and need reindexing, False otherwise
        :raises: FileNotFoundError: If hash file not found
        :raises: Exception: If an error occurs while checking if documents need reindexing
        """
        try:
            current_hash = self._calculate_docs_hash()
            stored_hash = self._load_stored_hash()
            return current_hash != stored_hash
        except FileNotFoundError:
            logger.warning(f"Hash file not found, will reindex documents")
            return True
    
    # Calculate a hash of all doc files
    def _calculate_docs_hash(self) -> str:
        """
        Calculate a hash of all doc files.
        
        :returns: Hash of all doc files
        :raises: FileNotFoundError: If files not found at the docs path
        :raises: Exception: If an error occurs while calculating the hash of all doc files
        """
        try:
            # Get all doc files
            files = list(self.docs_path.glob("*.md"))
            # Sort files by name
            files.sort()
            # Initialize hash value
            hash_value = hashlib.md5()
            # Loop through files and update hash
            for file in files:
                with open(file, "rb") as f:
                    hash_value.update(f.read())
            # Return hash value
            return hash_value.hexdigest()
        except FileNotFoundError:
            logger.warning(f"Files not found at path={self.docs_path}, will reindex documents")
            return None
    
    # Save the current docs hash to file
    def _save_docs_hash(self, hash_value: str) -> None:
        """
        Save the current docs hash to file.
        
        :param hash_value: Hash of all doc files
        :raises: Exception: If an error occurs while saving the current docs hash to file
        """
        # Create parent directories if needed
        self.hash_file_path.parent.mkdir(parents=True, exist_ok=True)
        # Write hash to JSON file
        with open(self.hash_file_path, "w") as f:
            json.dump({"hash": hash_value}, f)
    
    # Load the stored docs hash from file
    def _load_stored_hash(self) -> Optional[str]:
        """
        Load the stored docs hash from file.
        
        :returns: Hash of all doc files or None if file doesn't exist
        :raises: FileNotFoundError: If hash file not found
        :raises: json.JSONDecodeError: If hash file is not valid JSON
        """
        try:
            with open(self.hash_file_path, "r") as f:
                return json.load(f).get("hash")
        except FileNotFoundError:
            logger.warning(f"Hash file not found at path={self.hash_file_path}, when loading stored hash")
            return None
        except json.JSONDecodeError:
            logger.warning(f"Hash file is not valid JSON at path={self.hash_file_path}, when loading stored hash")
            return None
    
    # Load and index documents
    def load_and_index_documents(self) -> int:
        """
        Load all doc files, chunk them, and index in ChromaDB.
        
        :returns: Total number of chunks indexed
        :raises: FileNotFoundError: If files not found at the docs path
        :raises: Exception: If an error occurs while loading and indexing documents
        """
        try:
            total_chunks = 0
            # Delete and recreate collection for clean reindex
            self.chroma_client.delete_collection(settings.COLLECTION_NAME)
            self.collection = self.chroma_client.get_or_create_collection(
                name=settings.COLLECTION_NAME,
                embedding_function=self.embedding_function
            )
            # Get all doc files
            files = list(self.docs_path.glob("*.md"))
            # Loop through files and index them
            for file in files:
                # Read file content
                with open(file, "r") as f:
                    # Read file content
                    content = f.read()
                
                # Extract course_id from filename
                # README.md -> LDB-001 (main course)
                # LDB-005-README.md -> LDB-005
                if file.stem == "README":
                    course_id = "LDB-001"
                else:
                    match = re.match(r'(LDB-\d{3})', file.stem)
                    course_id = match.group(1) if match else "UNKNOWN"
                
                # Chunk document
                chunks = self._chunk_document(content, course_id, file.name)
                
                if chunks:
                    # Add chunks to collection
                    self.collection.add(
                        ids=[f"{course_id}-chunk-{total_chunks + i}" for i in range(len(chunks))],
                        documents=[chunk["content"] for chunk in chunks],
                        metadatas=[chunk["metadata"] for chunk in chunks]
                    )
                    # Increment total chunks
                    total_chunks += len(chunks)
                    
            # Calculate current hash of all doc files
            current_hash = self._calculate_docs_hash()
            # Save current hash to file
            self._save_docs_hash(current_hash)
            # Log number of chunks indexed
            logger.info(f"Indexed {total_chunks} chunks from {len(files)} files")
            return total_chunks
        except FileNotFoundError as e:
            logger.warning(f"Files not found at path={self.docs_path}: {e}")
            return 0
        except Exception as e:
            logger.error(f"Error indexing documents: {e}", exc_info=True)
            return 0

    def _append_chunk(
        chunk_content: str,
        *,
        section_id: str,
        section_title: str,
        section_number: int,
        extra_metadata: Optional[Dict] = None,
    ) -> None:
        """
        Append a chunk to the chunks list.

        :param chunk_content: Content of the chunk
        :param section_id: ID of the section
        :param section_title: Title of the section
        :param section_number: Number of the section
        :param extra_metadata: Extra metadata to add to the chunk
        """
        if not chunk_content or not chunk_content.strip():
            return
        metadata = {
            "course_id": course_id,
            "section_id": section_id,
            "section_title": section_title,
            "section_number": section_number,
            "source_file": source_file,
        }
        if extra_metadata:
            metadata.update(extra_metadata)
        chunks.append({"content": chunk_content.strip(), "metadata": metadata})

    def _split_non_step_h2_sections(text: str) -> List[Dict[str, str]]:
        """
        Split a blob into sections using non-step H2 headings.

        We intentionally do NOT split on step headings (## Section LDB-XXX-N: ...),
        because those are handled by the main step chunker.

        :param text: Text to split into sections
        :returns: List of sections
        :raises: Exception: If an error occurs while splitting the text into sections
        """
        # Capture lines like: "## Learning Objectives" but NOT "## Section LDB-..."
        h2_pattern = r'(^## (?!Section\s+LDB-\d{3}-\d+:).+)$'
        parts_local = re.split(h2_pattern, text, flags=re.MULTILINE)
        sections: List[Dict[str, str]] = []

        if not parts_local:
            return sections

        # Content before first H2 (could include H1 title and intro)
        pre = parts_local[0].strip()
        if pre:
            sections.append({"title": "Introduction", "content": pre})

        # Then alternating header + body
        for j in range(1, len(parts_local), 2):
            header_line = parts_local[j].strip()
            body = parts_local[j + 1] if j + 1 < len(parts_local) else ""
            title = header_line.replace("##", "", 1).strip() if header_line.startswith("##") else header_line
            full = f"{header_line}\n{body.strip()}".strip()
            if full:
                sections.append({"title": title or "Untitled", "content": full})

        return sections
    
    # Chunk document
    def _chunk_document(self, content: str, course_id: str, source_file: str) -> List[Dict]:
        """
        Split document into chunks by section headers.
        
        :param content: Content of the document
        :param course_id: Course ID
        :param source_file: Source file name
        :returns: List of chunks
        :raises: Exception: If an error occurs while chunking the document
        """
        chunks: List[Dict] = []
        
        try:

            # Split content by section headers, keeping the headers in the result
            # Pattern captures the full header line for splitting
            split_pattern = r'(## Section LDB-\d{3}-\d+: .+)'
            parts = re.split(split_pattern, content, flags=re.MULTILINE)
            
            # Handle preface content (before first step section):
            # split by non-step H2 headings so prereqs/pitfalls/testing are retrievable.
            preface = parts[0] if parts else ""
            preface_sections = _split_non_step_h2_sections(preface)
            if preface_sections:
                for idx, sec in enumerate(preface_sections):
                    if idx == 0 and sec["title"] == "Introduction":
                        _append_chunk(
                            sec["content"],
                            section_id=f"{course_id}-0",
                            section_title="Introduction",
                            section_number=0,
                            extra_metadata={"chunk_kind": "preface"},
                        )
                    else:
                        _append_chunk(
                            sec["content"],
                            section_id=f"{course_id}-preface-{idx}",
                            section_title=sec["title"],
                            section_number=0,
                            extra_metadata={"chunk_kind": "preface"},
                        )
            
            # Process section pairs (header + content)
            for i in range(1, len(parts), 2):
                header = parts[i]
                section_content = parts[i + 1] if i + 1 < len(parts) else ""
                
                # Parse header to extract metadata
                header_match = re.match(settings.SECTION_PATTERN, header)
                
                if header_match:
                    section_course = header_match.group(1)  # LDB-XXX
                    section_num = header_match.group(2)      # section number (e.g., "2")
                    section_title = header_match.group(3)    # title text
                    
                    # Combine header + content for full section chunk
                    full_content = header + "\n" + section_content.strip()

                    _append_chunk(
                        full_content,
                        section_id=f"{section_course}-{section_num}",
                        section_title=section_title,
                        section_number=int(section_num),
                        extra_metadata={"chunk_kind": "step"},
                    )
            
            logger.info(f"Chunked {source_file} into {len(chunks)} sections")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking document {source_file}: {e}")
            return []
    
    # Retrieve relevant document chunks for a query
    def retrieve(
        self, 
        query: str, 
        course_id: Optional[str] = None, 
        top_k: int = 5
    ) -> List[Dict]:
        """
        Retrieve relevant document chunks for a query.
        
        :param query: User's question
        :param course_id: Optional course filter (e.g., "LDB-005")
        :param top_k: Number of results to return
        :returns: List of dicts with keys: content, metadata, score
        :raises: Exception: If an error occurs while retrieving the document chunks
        """
        try:
            # Query collection for relevant chunks
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k, 
                # Filter by course_id if provided
                where={"course_id": course_id} if course_id else None
            )
            
            if results.get('distances') and len(results['distances']) > 0:
                distances = results['distances'][0]  # Get distances for the first (and only) query
                
                # Find indices where distance < DISTANCE_THRESHOLD
                valid_indices = [
                    i for i, distance in enumerate(distances) 
                    if distance < DISTANCE_THRESHOLD
                ]
                
                # Filter all lists in results using valid_indices
                filtered_results = {}
                for key, value_list in results.items():
                    if value_list and len(value_list) > 0 and isinstance(value_list[0], list):
                        # Filter the inner list (index 0) using valid_indices
                        filtered_results[key] = [
                            [value_list[0][i] for i in valid_indices]
                        ]
                    else:
                        # Keep original structure if not a nested list
                        filtered_results[key] = value_list
            else:
                # No distances available, return original structure
                filtered_results = results.copy()
            

            return filtered_results
            
        except Exception as e:
            logger.error(f"Error retrieving documents for query={query}, error={e}")
            return []

    # Detect course from query
    def detect_course_from_query(self, query: str) -> Optional[str]:
        """
        Try to detect which course the user is asking about.

        :param query: User's question
        :returns: Course ID if detected, None otherwise
        """
        # Pattern 1: LDB-XXX or LDB XXX (case insensitive, dash or space)
        # Matches: "LDB-005", "ldb-005", "LDB 005", "ldb 005"
        match = re.search(r'ldb[-\s](\d{3})', query, re.IGNORECASE)
        if match:
            course_num = match.group(1)
            return f"LDB-{course_num}"
        
        # Pattern 2: "course X" or "course 0XX" (natural language)
        # Matches: "course 5", "course 05", "course 005", "Course 5"
        match = re.search(r'course\s+(\d{1,3})', query, re.IGNORECASE)
        if match:
            course_num = int(match.group(1))
            # Convert to 3-digit format: 5 → "005", 1 → "001"
            course_num_str = f"{course_num:03d}"
            return f"LDB-{course_num_str}"
        
        return None