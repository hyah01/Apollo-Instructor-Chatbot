# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
Session Middleware

Automatically manages session IDs via cookies.
Extracts session_id from cookies or generates a new one if missing.
Sets session_id in request.state for use in endpoints.
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import uuid
from core.settings import settings

# Obfuscated cookie name
SESSION_COOKIE = "_987655"


class SessionMiddleware(BaseHTTPMiddleware):
    """
    Middleware that automatically manages session IDs via HTTP cookies.
    
    - Extracts session_id from cookie if present
    - Generates new session_id if missing
    - Sets session_id in request.state for endpoint access
    - Sets cookie in response for browser to store
    """
    
    async def dispatch(self, request: Request, call_next):
        # Retrieve session_id from cookies
        session_id = request.cookies.get(SESSION_COOKIE)
        
        # Generate new session_id if it doesn't exist
        if not session_id:
            session_id = str(uuid.uuid4())
        
        # Attach session_id to request state (accessible in endpoints)
        request.state.session_id = session_id
        
        # Process the request and get the response
        response = await call_next(request)
        
        # Set the session_id cookie in response if it was newly created
        # This ensures the browser stores it for subsequent requests
        if not request.cookies.get(SESSION_COOKIE):
            response.set_cookie(
                key=SESSION_COOKIE,
                value=session_id,
                httponly=True,
                max_age=settings.SESSION_TTL,
                samesite="lax",
                secure=False,
                path="/",
                domain=None
            )
        
        return response
