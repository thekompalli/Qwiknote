# backend/app/api/notes.py
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional
import logging
from ..models import NoteCreate, Note, NoteResponse, ExpiryType
from ..core.redis_client import redis_client
from ..utils.validators import validators
from ..config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

def generate_note_id() -> str:
    """Generate a secure random note ID"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(10))

@router.post("/", response_model=NoteResponse)
async def create_note(note_data: NoteCreate, request: Request):
    """Create a new note"""
    try:
        # Validate content
        is_valid, error_msg = validators.validate_content_length(note_data.content)
        if not is_valid:
            return {"success": False, "error": error_msg, "note": None}
        
        # Sanitize content if it's text
        if note_data.content_type == "text":
            sanitized_content = validators.sanitize_html(note_data.content)
        else:
            sanitized_content = note_data.content
        
        # Generate unique ID
        note_id = generate_note_id()
        while redis_client.get_note(note_id) is not None:
            note_id = generate_note_id()
        
        # Calculate expiry
        expiry_seconds = settings.EXPIRY_OPTIONS.get(note_data.expiry.value, 86400)
        
        # Create note object
        created_at = datetime.utcnow()
        expires_at = None if expiry_seconds == -1 else created_at + timedelta(seconds=expiry_seconds)
        
        # Build note URL
        base_url = str(request.base_url).rstrip('/')
        frontend_url = settings.FRONTEND_URL.rstrip('/')
        note_url = f"{frontend_url}/reader?id={note_id}"
        
        note = Note(
            id=note_id,
            content=sanitized_content,
            content_type=note_data.content_type,
            file_info=note_data.file_info,
            created_at=created_at,
            expires_at=expires_at,
            views=0,
            is_destroyed=False,
            url=note_url
        )
        
        # Store in Redis
        note_dict = note.dict()
        success = redis_client.set_note(note_id, note_dict, expiry_seconds)
        
        if success:
            logger.info(f"Note created: {note_id}")
            # FIX: Return a dictionary instead of a Pydantic model instance
            return {"success": True, "note": note.dict(), "error": None}
        else:
            return {"success": False, "error": "Failed to store note", "note": None}
    
    except Exception as e:
        logger.error(f"Error creating note: {e}", exc_info=True)
        return {"success": False, "error": "Internal server error", "note": None}

@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(note_id: str, destroy: bool = False):
    """Retrieve a note"""
    try:
        # Validate note ID
        if not validators.validate_note_id(note_id):
            return {"success": False, "error": "Invalid note ID", "note": None}
        
        # Get note from Redis
        note_data = redis_client.get_note(note_id)
        if not note_data:
            return {"success": False, "error": "Note not found", "note": None}
        
        # Check if destroyed
        if note_data.get('is_destroyed', False):
            return {"success": False, "error": "This note has been destroyed", "note": None}
        
        # Increment views
        views = redis_client.increment_views(note_id)
        note_data['views'] = views
        
        # Check if this is a destroy_after_read note
        if note_data.get('expires_at') is None and destroy:
            redis_client.destroy_note(note_id)
            note_data['is_destroyed'] = True
        
        note = Note(**note_data)
        # FIX: Return a dictionary instead of a Pydantic model instance
        return {"success": True, "note": note.dict(), "error": None}
    
    except Exception as e:
        logger.error(f"Error retrieving note {note_id}: {e}", exc_info=True)
        return {"success": False, "error": "Internal server error", "note": None}

@router.delete("/{note_id}")
async def delete_note(note_id: str):
    """Delete a note (admin endpoint - could be protected)"""
    try:
        if not validators.validate_note_id(note_id):
            raise HTTPException(status_code=400, detail="Invalid note ID")
        
        success = redis_client.delete_note(note_id)
        if success:
            return {"success": True, "message": "Note deleted"}
        else:
            raise HTTPException(status_code=404, detail="Note not found")
    
    except Exception as e:
        logger.error(f"Error deleting note {note_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/stats")
async def get_stats():
    """Get system statistics (admin endpoint)"""
    try:
        active_notes = len(redis_client.get_active_notes())
        return {
            "active_notes": active_notes,
            "uptime": "running",
            "version": settings.APP_VERSION
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
