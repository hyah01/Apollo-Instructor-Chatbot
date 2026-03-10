# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

from pydantic import BaseModel, Field
from typing import List, Dict, Optional

# LLM Response Schema
class LLMResponse(BaseModel):
    """Response schema for LLM response"""
    response: str = Field(description="The response from the LLM")
    sources: Optional[List[Dict[str, str]]] = Field(
        default_factory=list,
        description="""The sources from the RAG that were used to answer the question,
        It should include:
        - course_id: The ID of the course that the source is from, eg "LDB-003"
        - section_id: The ID of the section that the source is from, eg "LDB-003-4"
        - section_title: The title of the section that the source is from, eg "Modify the AI Service to Use RAG"
        - source_file: The file that the source is from, eg "LDB-003-README.md"
        """
    )
    