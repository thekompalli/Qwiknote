# backend/app/api/files.py
from fastapi import APIRouter, HTTPException, UploadFile, File, Request
from fastapi.responses import StreamingResponse
import secrets
import string
from typing import Optional
import logging
import io
from ..models import FileUploadResponse
from ..core.storage import storage_handler
from ..core.redis_client import redis_client
from ..utils.validators import validators
from ..config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

def generate_file_id() -> str:
    """Generate a secure random file ID"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(12))

@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """Upload a file"""
    try:
        # Read file content
        content = await file.read()
        
        # Validate file
        is_valid, error_msg = validators.validate_file(file.filename, content)
        if not is_valid:
            return FileUploadResponse(success=False, error=error_msg)
        
        # Generate file ID
        file_id = generate_file_id()
        
        # Save file
        file_path = await storage_handler.save_file(file_id, content, file.filename)
        if not file_path:
            return FileUploadResponse(
                success=False, 
                error="Failed to save file"
            )
        
        # Store file metadata in Redis (temporary, for tracking)
        file_metadata = {
            "file_id": file_id,
            "filename": file.filename,
            "size": len(content),
            "path": file_path,
            "content_type": file.content_type
        }
        
        redis_client.client.setex(
            f"file:{file_id}",
            86400,  # 24 hours default
            str(file_metadata)
        )
        
        logger.info(f"File uploaded: {file_id} ({file.filename})")
        
        return FileUploadResponse(
            success=True,
            file_id=file_id,
            file_name=file.filename,
            file_size=len(content)
        )
    
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        return FileUploadResponse(
            success=False,
            error="File upload failed"
        )

@router.get("/download/{file_id}")
async def download_file(file_id: str, note_id: Optional[str] = None):
    """Download a file"""
    try:
        # If note_id provided, verify the file belongs to the note
        if note_id:
            note_data = redis_client.get_note(note_id)
            if not note_data:
                raise HTTPException(status_code=404, detail="Note not found")
            
            file_info = note_data.get('file_info', {})
            if not file_info or file_info.get('file_id') != file_id:
                raise HTTPException(status_code=403, detail="File not associated with this note")
            
            # Get file path from note
            file_path = file_info.get('path')
            filename = file_info.get('filename', 'download')
            content_type = file_info.get('content_type', 'application/octet-stream')
        else:
            # Try to get file metadata from Redis (fallback)
            file_meta = redis_client.client.get(f"file:{file_id}")
            if not file_meta:
                raise HTTPException(status_code=404, detail="File not found")
            
            import ast
            file_metadata = ast.literal_eval(file_meta)
            file_path = file_metadata['path']
            filename = file_metadata['filename']
            content_type = file_metadata.get('content_type', 'application/octet-stream')
        
        # Read file
        file_content = await storage_handler.get_file(file_path)
        if not file_content:
            raise HTTPException(status_code=404, detail="File not found on disk")
        
        # Return file
        return StreamingResponse(
            io.BytesIO(file_content),
            media_type=content_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Length": str(len(file_content))
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file {file_id}: {e}")
        raise HTTPException(status_code=500, detail="Download failed")

@router.delete("/files/{file_id}")
async def delete_file(file_id: str):
    """Delete a file (admin endpoint)"""
    try:
        # Get file metadata
        file_meta = redis_client.client.get(f"file:{file_id}")
        if not file_meta:
            raise HTTPException(status_code=404, detail="File not found")
        
        import ast
        file_metadata = ast.literal_eval(file_meta)
        file_path = file_metadata['path']
        
        # Delete file
        success = storage_handler.delete_file(file_path)
        if success:
            redis_client.client.delete(f"file:{file_id}")
            return {"success": True, "message": "File deleted"}
        else:
            raise HTTPException(status_code=404, detail="File not found on disk")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file {file_id}: {e}")
        raise HTTPException(status_code=500, detail="Delete failed")