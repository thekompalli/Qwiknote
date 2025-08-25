# backend/app/core/redis_client.py
import redis
import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging
from ..config import settings

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        self.client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True
        )
        self._test_connection()
    
    def _test_connection(self):
        """Test Redis connection on startup"""
        try:
            self.client.ping()
            logger.info("Redis connection established")
        except redis.ConnectionError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def set_note(self, note_id: str, note_data: Dict[str, Any], expiry_seconds: int) -> bool:
        """Store a note with expiry"""
        try:
            # Convert datetime objects to ISO format
            if 'created_at' in note_data and isinstance(note_data['created_at'], datetime):
                note_data['created_at'] = note_data['created_at'].isoformat()
            if 'expires_at' in note_data and isinstance(note_data['expires_at'], datetime):
                note_data['expires_at'] = note_data['expires_at'].isoformat()
            
            # Store the note
            key = f"note:{note_id}"
            self.client.setex(
                key,
                expiry_seconds if expiry_seconds > 0 else 86400,  # Default 24h for destroy_after_read
                json.dumps(note_data)
            )
            
            # Add to active notes set for cleanup monitoring
            self.client.sadd("active_notes", note_id)
            
            return True
        except Exception as e:
            logger.error(f"Error storing note {note_id}: {e}")
            return False
    
    def get_note(self, note_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a note"""
        try:
            key = f"note:{note_id}"
            data = self.client.get(key)
            
            if not data:
                return None
            
            note_data = json.loads(data)
            
            # Convert ISO strings back to datetime objects
            if 'created_at' in note_data and note_data['created_at']:
                note_data['created_at'] = datetime.fromisoformat(note_data['created_at'])
            if 'expires_at' in note_data and note_data['expires_at']:
                note_data['expires_at'] = datetime.fromisoformat(note_data['expires_at'])
            
            return note_data
        except Exception as e:
            logger.error(f"Error retrieving note {note_id}: {e}")
            return None
    
    def increment_views(self, note_id: str) -> int:
        """Increment view count for a note"""
        try:
            key = f"note:{note_id}:views"
            return self.client.incr(key)
        except Exception as e:
            logger.error(f"Error incrementing views for {note_id}: {e}")
            return 0
    
    def destroy_note(self, note_id: str) -> bool:
        """Mark a note as destroyed (for destroy_after_read)"""
        try:
            note_data = self.get_note(note_id)
            if note_data:
                note_data['is_destroyed'] = True
                # Keep for 5 minutes to show "destroyed" message
                self.client.setex(f"note:{note_id}", 300, json.dumps(note_data))
                self.client.srem("active_notes", note_id)
            return True
        except Exception as e:
            logger.error(f"Error destroying note {note_id}: {e}")
            return False
    
    def delete_note(self, note_id: str) -> bool:
        """Completely remove a note"""
        try:
            self.client.delete(f"note:{note_id}")
            self.client.delete(f"note:{note_id}:views")
            self.client.srem("active_notes", note_id)
            return True
        except Exception as e:
            logger.error(f"Error deleting note {note_id}: {e}")
            return False
    
    def get_active_notes(self) -> set:
        """Get all active note IDs"""
        try:
            return self.client.smembers("active_notes")
        except Exception as e:
            logger.error(f"Error getting active notes: {e}")
            return set()
    
    def cleanup_expired(self) -> int:
        """Clean up expired notes"""
        cleaned = 0
        try:
            active_notes = self.get_active_notes()
            for note_id in active_notes:
                if not self.client.exists(f"note:{note_id}"):
                    self.client.srem("active_notes", note_id)
                    cleaned += 1
            logger.info(f"Cleaned up {cleaned} expired notes")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        return cleaned

# Global instance
redis_client = RedisClient()