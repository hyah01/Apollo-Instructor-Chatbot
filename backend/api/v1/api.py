# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
API Router Aggregator

Collects all endpoint routers and combines them into a single API router.
"""

from fastapi import APIRouter
from api.v1.endpoints import chat
from api.v1.endpoints import version
from api.v1.endpoints import rag_debug

# Create the main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(chat.router, tags=["chat"])
api_router.include_router(version.router, prefix="/version", tags=["version"])
api_router.include_router(rag_debug.router, prefix="/rag", tags=["rag-debug"])