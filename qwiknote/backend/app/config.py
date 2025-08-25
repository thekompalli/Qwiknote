# backend/app/config.py
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "QwikNote"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:8501"
    
    # Redis settings
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # Storage settings
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {
        ".txt", ".pdf", ".png", ".jpg", ".jpeg", ".gif", 
        ".doc", ".docx", ".xls", ".xlsx", ".csv", ".zip",
        ".py", ".js", ".html", ".css", ".json", ".xml"
    }
    UPLOAD_DIR: str = "/app/uploads"
    
    # Expiry settings (in seconds)
    EXPIRY_OPTIONS: dict = {
        "10_minutes": 600,
        "1_hour": 3600,
        "24_hours": 86400,
        "1_week": 604800,
        "destroy_after_read": -1  # Special case
    }
    
    # Security settings
    RATE_LIMIT_PER_MINUTE: int = 30
    MAX_CONTENT_LENGTH: int = 50000  # 50KB for text content
    
    # Cleanup settings
    CLEANUP_INTERVAL: int = 300  # 5 minutes
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()