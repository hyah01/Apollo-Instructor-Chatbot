# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
RAG Service

Retrieval Augmented Generation service for course document search.
Handles document ingestion, embedding generation, and semantic retrieval.
"""

# Imports
import os
import re
import json
import hashlib
from typing import List, Dict, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings
from openai import OpenAI
from chromadb.utils import embedding_functions
import logging

from core.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

DISTANCE_THRESHOLD = 1.5

# RAG Service Class
class RAGService:
    """
    Service for RAG (Retrieval Augmented Generation) operations.
    """
    
    # Initialize RAG Service
    def __init__(self):
        """
        Initialize RAG service with ChromaDB client and OpenAI client.
        """
        # Initialize docs path
        self.docs_path = Path(settings.DOCS_PATH)
        self.hash_file_path = Path(settings.CHROMA_DB_PATH) / settings.HASH_FILE
        
        # Initialize OpenAI client
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
        
        # Initialize embedding function
        self.embedding_function = embedding_functions.OpenAIEmbeddingFunction(
            api_key=settings.OPENAI_API_KEY, 
            model_name=settings.EMBEDDING_MODEL
        )
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=settings.COLLECTION_NAME,
            embedding_function=self.embedding_function
        )
    
    # Initialize the RAG service on startup
    def initialize(self) -> None:
        """
        Initialize the RAG service on startup.
        Checks if documents need reindexing and loads them if necessary.
        """
        logger.info(f"RAG Service initializing. Docs path: {self.docs_path}")
        logger.info(f"Docs path exists: {self.docs_path.exists()}")
        
        # Check if docs path exists
        if self.docs_path.exists():
            files = list(self.docs_path.glob("*.md"))
            logger.info(f"Found {len(files)} markdown files: {[f.name for f in files]}")
        
        # Check if documents need reindexing
        try:
            if self._should_reindex():
                logger.info("Reindexing required, starting document indexing...")
                num_chunks = self.load_and_index_documents()
                logger.info(f"Documents reindexed successfully: {num_chunks} chunks")
            else:
                logger.info("Documents already indexed, skipping reindex")
        except Exception as e:
            logger.error(f"Failed to initialize RAG service: {e}", exc_info=True)
    
    # Check if documents need reindexing
    def _should_reindex(self) -> bool:
        """
        Check if documents have changed and need reindexing.
        
        Compares current hash of all doc files with stored hash.
        
        Returns:
            bool: True if documents need reindexing, False otherwise
        """
        try:
            # Calculate current hash of all doc files
            current_hash = self._calculate_docs_hash()
            # Load stored hash from hash_file_path
            stored_hash = self._load_stored_hash()
            # Return True if documents need reindexing, False otherwise
            return current_hash != stored_hash
        except FileNotFoundError:
            # If error occurs, will reindex documents
            logger.warning(f"Hash file not found, will reindex documents")
            return True
    
    # Calculate a hash of all doc files
    def _calculate_docs_hash(self) -> str:
        """
        Calculate a hash of all doc files.
        
        Returns:
            str: Hash of all doc files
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
        
        Args:
            hash_value: Hash of all doc files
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
        
        Returns:
            Optional[str]: Hash of all doc files or None if file doesn't exist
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
        
        Returns:
            int: Total number of chunks indexed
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
    
    # Chunk document
    def _chunk_document(self, content: str, course_id: str, source_file: str) -> List[Dict]:
        """
        Split document into chunks by section headers.
        
        Args:
            content: Content of the document
            course_id: Course ID
            source_file: Source file name
        
        Returns:
            List[Dict]: List of chunks
        """
        chunks = []
        
        try:
            # Split content by section headers, keeping the headers in the result
            # Pattern captures the full header line for splitting
            split_pattern = r'(## Section LDB-\d{3}-\d+: .+)'
            parts = re.split(split_pattern, content, flags=re.MULTILINE)
            
            # Handle intro content (before first section)
            if parts[0].strip():
                chunks.append({
                    "content": parts[0].strip(),
                    "metadata": {
                        "course_id": course_id,
                        "section_id": f"{course_id}-0",
                        "section_title": "Introduction",
                        "section_number": 0,
                        "source_file": source_file
                    }
                })
            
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
                    
                    chunks.append({
                        "content": full_content,
                        "metadata": {
                            "course_id": course_id,
                            "section_id": f"{section_course}-{section_num}",
                            "section_title": section_title,
                            "section_number": int(section_num),
                            "source_file": source_file
                        }
                    })
            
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
        
        Args:
            query: User's question
            course_id: Optional course filter (e.g., "LDB-005")
            top_k: Number of results to return
        
        Returns:
            List of dicts with keys: content, metadata, score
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
            

            logger.info(f"Filtered Results: {filtered_results}")
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error retrieving documents for query={query}, error={e}")
            return []

    # Detect course from query
    def detect_course_from_query(self, query: str) -> Optional[str]:
        """
        Try to detect which course the user is asking about.

        Args:
            query: User's question
        
        Returns:
            Optional[str]: Course ID if detected, None otherwise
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