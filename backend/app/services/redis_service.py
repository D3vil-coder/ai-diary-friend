# redis_service.py
# This service provides an interface for interacting with the Redis server.

import redis.asyncio as redis
import json
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
from config import settings

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Redis Service Class ---
class RedisService:
    """
    A service class for managing Redis connections, caching, and session data.
    """
    def __init__(self):
        """
        Initializes the RedisService, setting up the client and session expiration time.
        """
        self.redis_client = None
        self.session_expire = settings.REDIS_EXPIRE_TIME

    async def connect(self):
        """
        Establishes a connection to the Redis server.
        """
        try:
            self.redis_client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                max_connections=20,
                retry_on_timeout=True
            )
            await self.redis_client.ping()
            logger.info("Redis connection established successfully")
        except Exception as e:
            logger.error(f"Error connecting to Redis: {e}")
            raise

    async def disconnect(self):
        """
        Closes the connection to the Redis server.
        """
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Redis connection closed")

    async def ensure_connected(self):
        """
        Ensures that the Redis client is connected before performing any operations.
        """
        if not self.redis_client:
            await self.connect()

    # --- Conversation Memory Management ---

    async def store_conversation_message(self, user_id: str, session_id: str, message: Dict[str, Any]) -> bool:
        """
        Stores a single conversation message in a Redis list.
        """
        try:
            await self.ensure_connected()
            key = f"conversation:{user_id}:{session_id}"
            if "timestamp" not in message:
                message["timestamp"] = datetime.utcnow().isoformat()
            
            await self.redis_client.lpush(key, json.dumps(message))
            await self.redis_client.ltrim(key, 0, settings.MAX_CONVERSATION_HISTORY - 1)
            await self.redis_client.expire(key, self.session_expire)
            return True
        except Exception as e:
            logger.error(f"Error storing conversation message: {e}")
            return False

    async def get_conversation_history(self, user_id: str, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Retrieves the conversation history for a session from Redis.
        """
        try:
            await self.ensure_connected()
            key = f"conversation:{user_id}:{session_id}"
            messages = await self.redis_client.lrange(key, 0, limit - 1)
            parsed_messages = [json.loads(message) for message in messages]
            return parsed_messages[::-1]  # Return in chronological order.
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []

    # --- Caching ---

    async def cache_user_insights(self, user_id: str, insights: List[Dict[str, Any]], cache_duration: int = 3600) -> bool:
        """
        Caches user insights to reduce the need for repeated generation.
        """
        try:
            await self.ensure_connected()
            key = f"insights:{user_id}"
            await self.redis_client.set(key, json.dumps(insights), ex=cache_duration)
            return True
        except Exception as e:
            logger.error(f"Error caching user insights: {e}")
            return False

    async def get_cached_insights(self, user_id: str) -> Optional[List[Dict[str, Any]]]:
        """
        Retrieves cached user insights.
        """
        try:
            await self.ensure_connected()
            key = f"insights:{user_id}"
            insights_str = await self.redis_client.get(key)
            return json.loads(insights_str) if insights_str else None
        except Exception as e:
            logger.error(f"Error getting cached insights: {e}")
            return None

    # --- Health Check ---

    async def health_check(self) -> bool:
        """
        Checks the health of the Redis connection.
        """
        try:
            await self.ensure_connected()
            await self.redis_client.ping()
            return True
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False

# --- Singleton Instance ---
redis_service = RedisService()
