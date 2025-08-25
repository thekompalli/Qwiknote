# frontend/app.py
import streamlit as st
import requests
import json
import asyncio
import websockets
from datetime import datetime
import base64
import os
from typing import Optional

# Configuration
API_URL = os.getenv("API_URL", "http://backend:8000/api/v1")
WS_URL = os.getenv("WS_URL", "ws://backend:8000/ws")

# Page configuration
st.set_page_config(
    page_title="QwikNote - Instant Sharing",
    page_icon="📋",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS
def load_custom_css():
    st.markdown("""
    <style>
    /* Main container */
    .main {
        padding-top: 2rem;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom header */
    .header {
        text-align: center;
        padding: 1rem 0 2rem 0;
    }
    
    .header h1 {
        font-size: 2.5rem;
        color: #1e3a8a;
        margin-bottom: 0.5rem;
    }
    
    .header p {
        color: #64748b;
        font-size: 1.1rem;
    }
    
    /* Text editor styling */
    .stTextArea textarea {
        font-family: 'SF Mono', Monaco, 'Cascadia Code', monospace;
        font-size: 14px;
        min-height: 200px;
    }
    
    /* QR code container */
    .qr-container {
        background: #f8fafc;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        border: 1px solid #e2e8f0;
        margin-top: 2rem;
    }
    
    .qr-container img {
        max-width: 256px;
        margin: 1rem auto;
    }
    
    /* URL display */
    .url-display {
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-family: monospace;
        font-size: 0.9rem;
        word-break: break-all;
        margin: 1rem 0;
    }
    
    /* Buttons */
    .stButton button {
        background-color: #3b82f6;
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 6px;
        font-weight: 500;
        transition: background-color 0.2s;
    }
    
    .stButton button:hover {
        background-color: #2563eb;
    }
    
    /* File uploader */
    .stFileUploader {
        border: 2px dashed #cbd5e1;
        border-radius: 8px;
        padding: 2rem;
        background: #f8fafc;
    }
    
    /* Expiry selector */
    .stSelectbox {
        margin: 1rem 0;
    }
    
    /* Success/Error messages */
    .success-message {
        background: #10b981;
        color: white;
        padding: 1rem;
        border-radius: 6px;
        margin: 1rem 0;
    }
    
    .error-message {
        background: #ef4444;
        color: white;
        padding: 1rem;
        border-radius: 6px;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

def create_note(content: str, expiry: str, file_info: Optional[dict] = None) -> Optional[dict]:
    """Create a note via API"""
    try:
        payload = {
            "content": content,
            "expiry": expiry,
            "content_type": "file" if file_info else "text",
            "file_info": file_info
        }
        
        response = requests.post(f"{API_URL}/notes", json=payload)
        response.raise_for_status()
        
        data = response.json()
        if data["success"]:
            return data["note"]
        else:
            st.error(f"Error: {data.get('error', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Failed to create note: {str(e)}")
        return None

def upload_file(file) -> Optional[dict]:
    """Upload file to backend"""
    try:
        files = {"file": (file.name, file.getvalue(), file.type)}
        response = requests.post(f"{API_URL}/files/upload", files=files)
        response.raise_for_status()
        
        data = response.json()
        if data["success"]:
            return {
                "file_id": data["file_id"],
                "filename": data["file_name"],
                "size": data["file_size"],
                "content_type": file.type
            }
        else:
            st.error(f"Upload failed: {data.get('error', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"File upload failed: {str(e)}")
        return None

def main():
    load_custom_css()
    
    # Header
    st.markdown("""
    <div class="header">
        <h1>📋 QwikNote</h1>
        <p>The fastest way to share text and files - no signup required!</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'note_created' not in st.session_state:
        st.session_state.note_created = False
    if 'current_note' not in st.session_state:
        st.session_state.current_note = None
    
    # Create tabs
    tab1, tab2 = st.tabs(["📝 Text", "📁 File"])
    
    with tab1:
        # Text input
        content = st.text_area(
            "Enter your text:",
            placeholder="Type or paste your content here...",
            height=300,
            key="text_content"
        )
        
        # Expiry options
        col1, col2 = st.columns([2, 1])
        with col1:
            expiry = st.selectbox(
                "Expires after:",
                options=[
                    ("10_minutes", "10 minutes"),
                    ("1_hour", "1 hour"),
                    ("24_hours", "24 hours"),
                    ("1_week", "1 week"),
                    ("destroy_after_read", "Destroy after first view")
                ],
                format_func=lambda x: x[1],
                index=2  # Default to 24 hours
            )
        
        with col2:
            if st.button("Create QR Code", type="primary", disabled=not content):
                if content.strip():
                    with st.spinner("Creating note..."):
                        note = create_note(content, expiry[0])
                        if note:
                            st.session_state.note_created = True
                            st.session_state.current_note = note
                            st.rerun()
    
    with tab2:
        # File upload
        uploaded_file = st.file_uploader(
            "Drop a file here or click to browse",
            type=['txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 
                  'xls', 'xlsx', 'csv', 'zip', 'py', 'js', 'html', 'css', 
                  'json', 'xml'],
            help="Maximum file size: 10MB"
        )
        
        if uploaded_file:
            st.info(f"📄 {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
            
            # Expiry options for file
            file_expiry = st.selectbox(
                "File expires after:",
                options=[
                    ("10_minutes", "10 minutes"),
                    ("1_hour", "1 hour"),
                    ("24_hours", "24 hours"),
                    ("1_week", "1 week"),
                    ("destroy_after_read", "Destroy after first view")
                ],
                format_func=lambda x: x[1],
                index=2,
                key="file_expiry"
            )
            
            if st.button("Share File", type="primary"):
                with st.spinner("Uploading file..."):
                    file_info = upload_file(uploaded_file)
                    if file_info:
                        # Create note with file reference
                        note = create_note(
                            f"Shared file: {uploaded_file.name}",
                            file_expiry[0],
                            file_info
                        )
                        if note:
                            st.session_state.note_created = True
                            st.session_state.current_note = note
                            st.rerun()
    
    # Display QR code and URL if note created
    if st.session_state.note_created and st.session_state.current_note:
        note = st.session_state.current_note
        
        st.markdown('<div class="qr-container">', unsafe_allow_html=True)
        
        # Generate QR code
        qr_response = requests.get(f"https://api.qrserver.com/v1/create-qr-code/?size=256x256&data={note['url']}")
        if qr_response.status_code == 200:
            st.image(qr_response.content, width=256)
        
        st.markdown(f'<div class="url-display">{note["url"]}</div>', unsafe_allow_html=True)
        
        # Copy button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("📋 Copy URL"):
                st.write(f'<script>navigator.clipboard.writeText("{note["url"]}")</script>', unsafe_allow_html=True)
                st.success("URL copied to clipboard!")
        
        # Expiry info
        if note.get('expires_at'):
            expires_at = datetime.fromisoformat(note['expires_at'])
            st.info(f"⏱️ Expires: {expires_at.strftime('%Y-%m-%d %H:%M UTC')}")
        else:
            st.warning("🔥 This note will be destroyed after the first view")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Reset button
        if st.button("Create Another"):
            st.session_state.note_created = False
            st.session_state.current_note = None
            st.rerun()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #64748b; font-size: 0.9rem;">
        <p>🔒 All content is encrypted and automatically deleted after expiry</p>
        <p>No sign-up required • No tracking • Open source</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()