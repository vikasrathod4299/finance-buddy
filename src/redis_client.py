from .config import settings
import redis
import json
from typing import Dict, Any, Optional

# Redis Configuration
REDIS_URL = settings.REDIS_URL
REDIS_PASSWORD = settings.REDIS_PASSWORD
REDIS_DB = settings.REDIS_DB

try:
    redis_client = redis.from_url(
        REDIS_URL,
        # password=REDIS_PASSWORD,
        db=REDIS_DB,
        decode_responses=True,  # Automatically decode responses to strings
        socket_timeout=5,
        socket_connect_timeout=5,
        retry_on_timeout=True
    )
    # Test connection
    redis_client.ping()
    print("Redis connection established successfully")
except Exception as e:
    print(f"Redis connection failed: {str(e)}")
    redis_client = None

class RedisSessionManager:
    """Redis-based session management"""
    
    def __init__(self):
        self.client = redis_client
        self.prefix = "temp_session:"  # Prefix for session keys
        self.default_ttl = 3600  # 1 hour in seconds

    def _get_key(self, session_id: str) -> str:
        """Generate Redis key for session"""
        return f"{self.prefix}{session_id}"
    
    def create_session(self, session_id: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Create session in Redis with TTL"""
        try:
            if not self.client:
                raise Exception("Redis client not available")
            
            key = self._get_key(session_id)
            ttl = ttl or self.default_ttl
            
            # Convert data to JSON string
            json_data = json.dumps(data, default=str)  # default=str handles datetime objects
            
            # Set with expiration
            result = self.client.setex(key, ttl, json_data)
            
            return result
            
        except Exception as e:
            return False
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data from Redis"""
        try:
            if not self.client:
                return None
            
            key = self._get_key(session_id)
            data = self.client.get(key)
            
            if data:
                # Parse JSON data
                session_data = json.loads(data)
                return session_data
            
            return None
            
        except Exception as e:
            return None
    
    
    def delete_session(self, session_id: str) -> bool:
        """Delete session from Redis"""
        try:
            if not self.client:
                return False
            
            key = self._get_key(session_id)
            result = self.client.delete(key)
            
            return bool(result)
            
        except Exception as e:
            return False
        
session_manager = RedisSessionManager()
