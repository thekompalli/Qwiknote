# frontend/components/editor.py
import streamlit as st
import streamlit.components.v1 as components

def render_rich_text_editor(key="editor"):
    """Render a rich text editor with basic formatting options"""
    
    # Create toolbar
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 4])
    
    with col1:
        if st.button("**B**", key=f"{key}_bold", help="Bold"):
            st.session_state[f"{key}_format"] = "bold"
    
    with col2:
        if st.button("*I*", key=f"{key}_italic", help="Italic"):
            st.session_state[f"{key}_format"] = "italic"
    
    with col3:
        if st.button("</>", key=f"{key}_code", help="Code"):
            st.session_state[f"{key}_format"] = "code"
    
    with col4:
        if st.button("🔗", key=f"{key}_link", help="Link"):
            st.session_state[f"{key}_format"] = "link"
    
    # Text area with custom styling
    text_area_html = """
    <style>
        .editor-container {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 1rem;
            background: #ffffff;
            min-height: 300px;
        }
        
        .editor-toolbar {
            display: flex;
            gap: 0.5rem;
            padding: 0.5rem;
            border-bottom: 1px solid #e2e8f0;
            margin-bottom: 1rem;
        }
        
        .editor-button {
            padding: 0.25rem 0.5rem;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            background: #f8fafc;
            cursor: pointer;
            font-size: 14px;
        }
        
        .editor-button:hover {
            background: #e2e8f0;
        }
    </style>
    """
    
    st.markdown(text_area_html, unsafe_allow_html=True)
    
    # Return the text area
    return st.text_area(
        "",
        placeholder="Type or paste your content here...",
        height=300,
        key=f"{key}_textarea",
        label_visibility="collapsed"
    )

def apply_formatting(text, format_type):
    """Apply formatting to selected text"""
    if format_type == "bold":
        return f"**{text}**"
    elif format_type == "italic":
        return f"*{text}*"
    elif format_type == "code":
        return f"`{text}`"
    elif format_type == "link":
        return f"[{text}](url)"
    return text

def preview_formatted_text(text):
    """Preview formatted text"""
    st.markdown("### Preview")
    st.markdown(text)
    
def get_character_count(text):
    """Get character and word count"""
    chars = len(text)
    words = len(text.split()) if text else 0
    return chars, words