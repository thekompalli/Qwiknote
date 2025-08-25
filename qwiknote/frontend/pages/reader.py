# frontend/pages/reader.py
import streamlit as st
import requests
import os
from datetime import datetime
from urllib.parse import parse_qs

# Configuration
API_URL = os.getenv("API_URL", "http://backend:8000/api/v1")

# Page configuration
st.set_page_config(
    page_title="QwikNote - View",
    page_icon="📋",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for reader
def load_reader_css():
    st.markdown("""
    <style>
    /* Clean reader view */
    .main {
        max-width: 800px;
        margin: 0 auto;
        padding: 2rem;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Content container */
    .content-container {
        background: white;
        border-radius: 12px;
        padding: 2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        margin-top: 2rem;
    }
    
    .content-text {
        font-size: 16px;
        line-height: 1.6;
        color: #1f2937;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    
    .content-code {
        font-family: 'SF Mono', Monaco, 'Cascadia Code', monospace;
        background: #f3f4f6;
        padding: 1rem;
        border-radius: 6px;
        overflow-x: auto;
    }
    
    /* File info */
    .file-info {
        background: #eff6ff;
        border: 1px solid #3b82f6;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .file-info h3 {
        color: #1e40af;
        margin: 0 0 0.5rem 0;
    }
    
    /* Metadata */
    .note-metadata {
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #6b7280;
        font-size: 0.9rem;
        margin-bottom: 1rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid #e5e7eb;
    }
    
    /* Error states */
    .error-container {
        background: #fee;
        border: 1px solid #fcc;
        border-radius: 8px;
        padding: 2rem;
        text-align: center;
        margin-top: 3rem;
    }
    
    .error-container h2 {
        color: #dc2626;
        margin-bottom: 1rem;
    }
    
    /* Destroyed note */
    .destroyed-container {
        background: #fef3c7;
        border: 1px solid #f59e0b;
        border-radius: 8px;
        padding: 2rem;
        text-align: center;
        margin-top: 3rem;
    }
    
    .destroyed-container h2 {
        color: #d97706;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

def get_note_id_from_query():
    """Extract note ID from query parameters"""
    # FIX: Use the older, compatible method for Streamlit v1.29.0
    query_params = st.experimental_get_query_params()
    return query_params.get("id", [None])[0] if isinstance(query_params.get("id"), list) else query_params.get("id")

def fetch_note(note_id: str, destroy: bool = False):
    """Fetch note from API"""
    try:
        params = {"destroy": str(destroy).lower()}
        response = requests.get(f"{API_URL}/notes/{note_id}", params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"success": False, "error": str(e)}

def format_file_size(size: int) -> str:
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} GB"

def main():
    load_reader_css()
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #1e3a8a;">📋 QwikNote</h1>
    </div>
    """, unsafe_allow_html=True)
    
    # Get note ID from URL
    note_id = get_note_id_from_query()
    
    if not note_id:
        st.markdown("""
        <div class="error-container">
            <h2>❌ No Note ID Provided</h2>
            <p>Please access this page through a valid QwikNote link.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Check if this is the first view for destroy_after_read notes
    destroy = st.session_state.get(f"destroy_{note_id}", False)
    
    # Fetch note
    with st.spinner("Loading note..."):
        result = fetch_note(note_id, destroy=destroy)
    
    if not result["success"]:
        error_msg = result.get("error", "Unknown error")
        
        if "destroyed" in error_msg.lower():
            st.markdown("""
            <div class="destroyed-container">
                <h2>🔥 Note Destroyed</h2>
                <p>This note was set to be destroyed after the first view and has been accessed.</p>
            </div>
            """, unsafe_allow_html=True)
        elif "not found" in error_msg.lower():
            st.markdown("""
            <div class="error-container">
                <h2>❌ Note Not Found</h2>
                <p>This note may have expired or been deleted.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="error-container">
                <h2>❌ Error Loading Note</h2>
                <p>{error_msg}</p>
            </div>
            """, unsafe_allow_html=True)
        return
    
    note = result["note"]
    
    # Mark for destruction if it's a destroy_after_read note
    if note.get("expires_at") is None and not note.get("is_destroyed"):
        st.session_state[f"destroy_{note_id}"] = True
        st.warning("⚠️ This note will be destroyed after you leave this page.")
    
    # Display note content
    st.markdown('<div class="content-container">', unsafe_allow_html=True)
    
    # Metadata
    created_at = datetime.fromisoformat(note["created_at"])
    views = note.get("views", 0)
    
    metadata_html = f"""
    <div class="note-metadata">
        <span>📅 Created: {created_at.strftime('%Y-%m-%d %H:%M UTC')}</span>
        <span>👁️ Views: {views}</span>
    </div>
    """
    st.markdown(metadata_html, unsafe_allow_html=True)
    
    # Display content based on type
    if note["content_type"] == "file" and note.get("file_info"):
        # File content
        file_info = note["file_info"]
        st.markdown(f"""
        <div class="file-info">
            <h3>📁 Shared File</h3>
            <p><strong>Name:</strong> {file_info['filename']}</p>
            <p><strong>Size:</strong> {format_file_size(file_info['size'])}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Download button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("⬇️ Download File", type="primary"):
                try:
                    response = requests.get(
                        f"{API_URL}/files/download/{file_info['file_id']}",
                        params={"note_id": note_id},
                        stream=True
                    )
                    response.raise_for_status()
                    
                    st.download_button(
                        label="💾 Save File",
                        data=response.content,
                        file_name=file_info['filename'],
                        mime=file_info.get('content_type', 'application/octet-stream')
                    )
                except Exception as e:
                    st.error(f"Download failed: {str(e)}")
    else:
        # Text content
        content = note["content"]
        
        # Check if content looks like code
        if any(indicator in content for indicator in ['```', 'function', 'import', 'def ', 'class ']):
            st.markdown(f'<pre class="content-code">{content}</pre>', unsafe_allow_html=True)
        else:
            # Use st.markdown to properly render formatted content
            st.markdown(content, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Expiry information
    if note.get("expires_at"):
        expires_at = datetime.fromisoformat(note["expires_at"])
        remaining = expires_at - datetime.utcnow()
        
        if remaining.total_seconds() > 0:
            hours = int(remaining.total_seconds() // 3600)
            minutes = int((remaining.total_seconds() % 3600) // 60)
            
            if hours > 24:
                days = hours // 24
                st.info(f"⏱️ This note expires in {days} days")
            elif hours > 0:
                st.info(f"⏱️ This note expires in {hours} hours and {minutes} minutes")
            else:
                st.info(f"⏱️ This note expires in {minutes} minutes")
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🏠 Create Your Own Note"):
            st.markdown('<meta http-equiv="refresh" content="0; url=/">', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
