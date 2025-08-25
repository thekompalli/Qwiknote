# backend/app/core/storage.py
import os
import shutil
from pathlib import Path
from typing import Optional, BinaryIO
import logging
from datetime import datetime
import aiofiles
from ..config import settings

logger = logging.getLogger(__name__)

class StorageHandler:
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self._ensure_upload_dir()
    
    def _ensure_upload_dir(self):
        """Ensure upload directory exists"""
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Upload directory ready: {self.upload_dir}")
    
    async def save_file(self, file_id: str, file_content: bytes, original_filename: str) -> Optional[str]:
        """Save uploaded file to disk"""
        try:
            # Create subdirectory based on date for organization
            date_dir = datetime.now().strftime("%Y%m%d")
            file_dir = self.upload_dir / date_dir
            file_dir.mkdir(exist_ok=True)
            
            # Sanitize filename
            safe_filename = self._sanitize_filename(original_filename)
            file_path = file_dir / f"{file_id}_{safe_filename}"
            
            # Save file asynchronously
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_content)
            
            logger.info(f"File saved: {file_path}")
            return str(file_path)
        except Exception as e:
            logger.error(f"Error saving file {file_id}: {e}")
            return None
    
    async def get_file(self, file_path: str) -> Optional[bytes]:
        """Retrieve file content"""
        try:
            if not os.path.exists(file_path):
                logger.warning(f"File not found: {file_path}")
                return None
            
            async with aiofiles.open(file_path, 'rb') as f:
                content = await f.read()
            
            return content
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return None
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {e}")
            return False
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to prevent path traversal attacks"""
        # Remove any path components
        filename = os.path.basename(filename)
        # Replace problematic characters
        invalid_chars = '<>:"|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        # Limit length
        name, ext = os.path.splitext(filename)
        if len(name) > 50:
            name = name[:50]
        return name + ext
    
    def cleanup_old_files(self, days: int = 7) -> int:
        """Remove files older than specified days"""
        cleaned = 0
        try:
            cutoff_date = datetime.now().timestamp() - (days * 86400)
            
            for date_dir in self.upload_dir.iterdir():
                if not date_dir.is_dir():
                    continue
                
                for file_path in date_dir.iterdir():
                    if file_path.stat().st_mtime < cutoff_date:
                        file_path.unlink()
                        cleaned += 1
                
                # Remove empty directories
                if not list(date_dir.iterdir()):
                    date_dir.rmdir()
            
            logger.info(f"Cleaned up {cleaned} old files")
        except Exception as e:
            logger.error(f"Error during file cleanup: {e}")
        
        return cleaned
    
    def get_storage_stats(self) -> dict:
        """Get storage usage statistics"""
        try:
            total_size = 0
            file_count = 0
            
            for date_dir in self.upload_dir.iterdir():
                if not date_dir.is_dir():
                    continue
                
                for file_path in date_dir.iterdir():
                    total_size += file_path.stat().st_size
                    file_count += 1
            
            return {
                "total_files": file_count,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "upload_dir": str(self.upload_dir)
            }
        except Exception as e:
            logger.error(f"Error getting storage stats: {e}")
            return {"error": str(e)}

# Global instance
storage_handler = StorageHandler()