# backend/app/models.py
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ExpiryType(str, Enum):
    TEN_MINUTES = "10_minutes"
    ONE_HOUR = "1_hour"
    TWENTY_FOUR_HOURS = "24_hours"
    ONE_WEEK = "1_week"
    DESTROY_AFTER_READ = "destroy_after_read"

class ContentType(str, Enum):
    TEXT = "text"
    FILE = "file"

class NoteCreate(BaseModel):
    content: str = Field(..., max_length=50000)
    expiry: ExpiryType = ExpiryType.TWENTY_FOUR_HOURS
    content_type: ContentType = ContentType.TEXT
    file_info: Optional[Dict[str, Any]] = None
    
    @validator('content')
    def validate_content(cls, v):
        if not v or not v.strip():
            raise ValueError("Content cannot be empty")
        return v

class Note(BaseModel):
    id: str
    content: str
    content_type: ContentType
    file_info: Optional[Dict[str, Any]]
    created_at: datetime
    expires_at: Optional[datetime]
    views: int = 0
    is_destroyed: bool = False
    url: str

class NoteResponse(BaseModel):
    success: bool
    note: Optional[Note]
    error: Optional[str]

class QRUpdate(BaseModel):
    note_id: str
    qr_data: str

class FileUploadResponse(BaseModel):
    success: bool
    file_id: Optional[str]
    file_name: Optional[str]
    file_size: Optional[int]
    error: Optional[str]