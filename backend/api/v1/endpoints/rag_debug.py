# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
RAG Debug Endpoints

Temporary endpoints for testing RAG functionality.
Remove or disable in production.
"""

# Imports
from fastapi import APIRouter, Depends, Query
from typing import Optional, List, Dict, Any

from services.rag_service import RAGService
from core.dependencies import get_rag_service

# Router
router = APIRouter()

# Get RAG Service Status
@router.get("/status")
def rag_status(rag_service: RAGService = Depends(get_rag_service)) -> Dict[str, Any]:
    """Check RAG service status and document count."""
    count = rag_service.collection.count()
    return {
        "status": "ok",
        "docs_path": str(rag_service.docs_path),
        "docs_path_exists": rag_service.docs_path.exists(),
        "collection_name": rag_service.COLLECTION_NAME,
        "document_count": count,
        "needs_reindex": count == 0
    }


# Force Reindex
@router.post("/reindex")
def force_reindex(rag_service: RAGService = Depends(get_rag_service)) -> Dict[str, Any]:
    """Force reindex all documents."""
    num_chunks = rag_service.load_and_index_documents()
    return {
        "status": "reindexed",
        "chunks_indexed": num_chunks,
        "new_count": rag_service.collection.count()
    }


# Search Documents
@router.get("/search")
def search_documents(
    query: str = Query(..., description="Search query"),
    course_id: Optional[str] = Query(None, description="Filter by course (e.g., LDB-005)"),
    top_k: int = Query(5, description="Number of results"),
    rag_service: RAGService = Depends(get_rag_service),
    full_text: bool = Query(False, description="Return full text of results"),
) -> Dict[str, Any]:
    """Search documents and return results."""
    # Auto-detect course from query if not provided
    detected_course = rag_service.detect_course_from_query(query)
    effective_course = course_id or detected_course
    
    # Retrieve documents from RAG
    results = rag_service.retrieve(query, course_id=effective_course, top_k=top_k)
    
    # Format results
    formatted_results = []
    if results and results.get("documents") and len(results["documents"]) > 0 and len(results["documents"][0]) > 0:
        docs = results["documents"][0]
        metas = results["metadatas"][0]
        distances = results.get("distances", [[]])[0]
        
        for i, (doc, meta) in enumerate(zip(docs, metas)):
            formatted_results.append({
                "rank": i + 1,
                "course_id": meta.get("course_id"),
                "section_id": meta.get("section_id"),
                "section_title": meta.get("section_title"),
                "source_file": meta.get("source_file"),
                "content_preview": doc[:300] + "..." if not full_text else doc,
                "distance": distances[i] if i < len(distances) else None
            })
    
    return {
        "query": query,
        "detected_course": detected_course,
        "effective_course_filter": effective_course,
        "num_results": len(formatted_results),
        "results": formatted_results
    }

# List Chunks
@router.get("/chunks")
def list_chunks(
    course_id: Optional[str] = Query(None, description="Filter by course"),
    limit: int = Query(10, description="Max results"),
    rag_service: RAGService = Depends(get_rag_service)
) -> Dict[str, Any]:
    """List indexed chunks (for debugging)."""
    # Get all documents (or filtered by course)
    where_filter = {"course_id": course_id} if course_id else None
    
    results = rag_service.collection.get(
        where=where_filter,
        limit=limit,
        include=["documents", "metadatas"]
    )
    
    chunks = []
    if results and results.get("ids"):
        for i, (id_, doc, meta) in enumerate(zip(
            results["ids"], 
            results["documents"], 
            results["metadatas"]
        )):
            chunks.append({
                "id": id_,
                "course_id": meta.get("course_id"),
                "section_id": meta.get("section_id"),
                "section_title": meta.get("section_title"),
                "content_length": len(doc),
                "content_preview": doc[:200] + "..." if len(doc) > 200 else doc
            })
    
    return {
        "total_in_collection": rag_service.collection.count(),
        "showing": len(chunks),
        "filter": course_id,
        "chunks": chunks
    }

# View Chunk
@router.get("/view-chunk")
def view_chunk(
    chunk_id: Optional[str] = Query(None, description="Filter by chunk id"),
    rag_service: RAGService = Depends(get_rag_service)
) -> Dict[str, Any]:
    """View a chunk by ID."""
    if not chunk_id:
        all_chunks = rag_service.collection.get()
        return {
            "all_chunks": all_chunks
        }
    else:
        chunk = rag_service.collection.get(ids=[chunk_id])
        return {
            "chunk": chunk
        }