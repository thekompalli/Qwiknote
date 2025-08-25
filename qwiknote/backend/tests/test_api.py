# backend/tests/test_api.py
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import ExpiryType

client = TestClient(app)

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_note():
    """Test note creation"""
    payload = {
        "content": "Test note content",
        "expiry": ExpiryType.ONE_HOUR.value,
        "content_type": "text"
    }
    response = client.post("/api/v1/notes/notes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert data["note"]["content"] == "Test note content"
    assert "id" in data["note"]
    assert "url" in data["note"]

def test_get_note():
    """Test note retrieval"""
    # First create a note
    payload = {
        "content": "Test retrieval",
        "expiry": ExpiryType.ONE_HOUR.value,
        "content_type": "text"
    }
    create_response = client.post("/api/v1/notes/notes", json=payload)
    note_id = create_response.json()["note"]["id"]
    
    # Then retrieve it
    response = client.get(f"/api/v1/notes/notes/{note_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert data["note"]["content"] == "Test retrieval"

def test_invalid_note_id():
    """Test retrieval with invalid note ID"""
    response = client.get("/api/v1/notes/notes/invalid123!")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == False
    assert "Invalid note ID" in data["error"]

def test_note_not_found():
    """Test retrieval of non-existent note"""
    response = client.get("/api/v1/notes/notes/abcd1234ef")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == False
    assert "not found" in data["error"].lower()

def test_empty_content():
    """Test creation with empty content"""
    payload = {
        "content": "",
        "expiry": ExpiryType.ONE_HOUR.value,
        "content_type": "text"
    }
    response = client.post("/api/v1/notes/notes", json=payload)
    assert response.status_code == 422  # Validation error

def test_file_upload():
    """Test file upload"""
    # Create a test file
    file_content = b"Test file content"
    files = {"file": ("test.txt", file_content, "text/plain")}
    
    response = client.post("/api/v1/files/files/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert data["file_name"] == "test.txt"
    assert "file_id" in data

def test_large_file_upload():
    """Test upload of file exceeding size limit"""
    # Create a file larger than 10MB
    large_content = b"x" * (11 * 1024 * 1024)
    files = {"file": ("large.txt", large_content, "text/plain")}
    
    response = client.post("/api/v1/files/files/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == False
    assert "size exceeds" in data["error"].lower()