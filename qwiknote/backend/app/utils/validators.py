# backend/app/utils/validators.py
import os
import re
import html
from typing import Optional, Tuple
import magic
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class Validators:
    @staticmethod
    def validate_file(filename: str, file_content: bytes) -> Tuple[bool, Optional[str]]:
        """Validate uploaded file"""
        try:
            # Check file size
            if len(file_content) > settings.MAX_FILE_SIZE:
                return False, f"File size exceeds {settings.MAX_FILE_SIZE // (1024*1024)}MB limit"
            
            # Check file extension
            ext = os.path.splitext(filename)[1].lower()
            if ext not in settings.ALLOWED_EXTENSIONS:
                return False, f"File type {ext} not allowed"
            
            # Verify MIME type matches extension
            try:
                mime = magic.from_buffer(file_content, mime=True)
                if not Validators._is_mime_allowed(mime, ext):
                    return False, "File content doesn't match extension"
            except Exception as e:
                logger.warning(f"MIME type check failed: {e}")
                # Continue if MIME check fails
            
            return True, None
            
        except Exception as e:
            logger.error(f"File validation error: {e}")
            return False, "File validation failed"
    
    @staticmethod
    def _is_mime_allowed(mime: str, extension: str) -> bool:
        """Check if MIME type is consistent with file extension"""
        mime_map = {
            '.txt': ['text/plain'],
            '.pdf': ['application/pdf'],
            '.png': ['image/png'],
            '.jpg': ['image/jpeg'],
            '.jpeg': ['image/jpeg'],
            '.gif': ['image/gif'],
            '.doc': ['application/msword'],
            '.docx': ['application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
            '.xls': ['application/vnd.ms-excel'],
            '.xlsx': ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'],
            '.csv': ['text/csv', 'text/plain'],
            '.zip': ['application/zip', 'application/x-zip-compressed'],
            '.py': ['text/plain', 'text/x-python'],
            '.js': ['text/plain', 'application/javascript'],
            '.html': ['text/html'],
            '.css': ['text/css', 'text/plain'],
            '.json': ['application/json', 'text/plain'],
            '.xml': ['application/xml', 'text/xml']
        }
        
        allowed_mimes = mime_map.get(extension, [])
        return mime in allowed_mimes or mime.startswith('text/')
    
    @staticmethod
    def sanitize_html(content: str) -> str:
        """Sanitize HTML content while preserving basic formatting"""
        # Escape HTML to prevent XSS
        content = html.escape(content)
        
        # Re-enable specific safe tags
        safe_replacements = {
            '&lt;b&gt;': '<b>',
            '&lt;/b&gt;': '</b>',
            '&lt;i&gt;': '<i>',
            '&lt;/i&gt;': '</i>',
            '&lt;code&gt;': '<code>',
            '&lt;/code&gt;': '</code>',
            '&lt;pre&gt;': '<pre>',
            '&lt;/pre&gt;': '</pre>',
            '&lt;br&gt;': '<br>',
            '&lt;br/&gt;': '<br/>',
            '&lt;br /&gt;': '<br />'
        }
        
        for old, new in safe_replacements.items():
            content = content.replace(old, new)
        
        # Convert URLs to links (but keep them escaped)
        url_pattern = r'(https?://[^\s<>"]+)'
        content = re.sub(url_pattern, r'<a href="\1" target="_blank" rel="noopener">\1</a>', content)
        
        return content
    
    @staticmethod
    def validate_note_id(note_id: str) -> bool:
        """Validate note ID format"""
        # Should be alphanumeric, 8-12 characters
        pattern = r'^[a-zA-Z0-9]{8,12}$'
        return bool(re.match(pattern, note_id))
    
    @staticmethod
    def validate_content_length(content: str) -> Tuple[bool, Optional[str]]:
        """Validate content length"""
        if not content or not content.strip():
            return False, "Content cannot be empty"
        
        if len(content) > settings.MAX_CONTENT_LENGTH:
            return False, f"Content exceeds {settings.MAX_CONTENT_LENGTH // 1000}KB limit"
        
        return True, None

# Global instance
validators = Validators()