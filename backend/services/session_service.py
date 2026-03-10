# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
Session Service

Manages conversation history using Redis.
Stores messages with TTL (Time To Live) for automatic expiration.
"""

# Imports
from typing import List, Dict, Optional
import redis
import json
from core.settings import settings

# Session Service Class
class SessionService:
    """Service for managing conversation sessions in Redis"""
    
    # Initialize Redis connection
    def __init__(self, redis_url: Optional[str] = None):
        """
        Initialize Redis connection.
        
        Args:
            redis_url: Redis connection URL (defaults to REDIS_URL env var)
        """

        # Get Redis connection URL from settings or use provided URL
        redis_url = redis_url or settings.REDIS_URL
        # Try to connect to Redis
        try:
            # Create Redis client
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            # Ping Redis to verify connection
            self.redis_client.ping()
        except Exception as e:
            raise RuntimeError(f"Failed to connect to Redis: {str(e)}")

    # Get conversation history for a session
    def get_conversation_history(self, session_id: str) -> List[Dict[str,str]]:
        """
        Retrieve conversation history for a session.

        Args:
            session_id: Unique session identifier

        Returns:
            List of message dictionaries with 'role' and 'content' keys
        """

        # Construct Redis key for session data
        key = f"session:{session_id}"
        # Get conversation history from Redis
        history_json = self.redis_client.get(key)
        if history_json:
            try:
                # Parse JSON and return as list of message dictionaries
                return json.loads(history_json)
            except json.JSONDecodeError:
                return []
        return []

    # Add a message to the conversation history
    def add_message(self, session_id: str, role: str, content: str) -> None:
        """
        Add a message to the conversation history.
        
        Args:
            session_id: Unique session identifier
            role: Message role ('user' or 'assistant')
            content: Message content
        """

        # Get conversation history
        history = self.get_conversation_history(session_id)
        # Append message to history
        history.append({"role": role, "content": content})
        # Set conversation history in Redis with TTL
        self.redis_client.setex(
            f"session:{session_id}",
            settings.SESSION_TTL,
            json.dumps(history)
        )

    # Clear all conversation history for a session
    def clear_session(self, session_id: str) -> None:
        """
        Clear all conversation history for a session.
        
        Args:
            session_id: Unique session identifier
        """
        # Construct Redis key for session data
        key = f"session:{session_id}"
        # Delete session data from Redis
        self.redis_client.delete(key)
