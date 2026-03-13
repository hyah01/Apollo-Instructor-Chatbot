# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""Session service - manages conversation history in Redis with TTL."""

from typing import List, Dict, Optional
import redis
import json
from core.settings import settings


class SessionService:
    """Manages conversation sessions in Redis."""
    
    def __init__(self, redis_url: Optional[str] = None):
        """
        Initialize Redis connection.
        
        :param redis_url: Redis connection URL (defaults to REDIS_URL from settings)
        :raises RuntimeError: If connection to Redis fails
        """
        redis_url = redis_url or settings.REDIS_URL
        try:
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
        except Exception as e:
            raise RuntimeError(f"Failed to connect to Redis: {str(e)}")

    def get_conversation_history(self, session_id: str) -> List[Dict[str, str]]:
        """
        Retrieve conversation history for a session.
        
        :param session_id: Unique session identifier
        :return: List of message dictionaries with 'role' and 'content' keys, empty list if session not found
        """
        key = f"session:{session_id}"
        history_json = self.redis_client.get(key)
        if history_json:
            try:
                return json.loads(history_json)
            except json.JSONDecodeError:
                return []
        return []

    def add_message(self, session_id: str, role: str, content: str) -> None:
        """
        Add a message to conversation history and update Redis with TTL.
        
        :param session_id: Unique session identifier
        :param role: Message role ('user' or 'assistant')
        :param content: Message content text
        """
        history = self.get_conversation_history(session_id)
        history.append({"role": role, "content": content})
        self.redis_client.setex(
            f"session:{session_id}",
            settings.SESSION_TTL,
            json.dumps(history)
        )

    def clear_session(self, session_id: str) -> None:
        """
        Clear all conversation history for a session.
        
        :param session_id: Unique session identifier
        """
        key = f"session:{session_id}"
        self.redis_client.delete(key)
