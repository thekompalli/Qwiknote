# frontend/components/qr_display.py
import streamlit as st
import streamlit.components.v1 as components
import asyncio
import websockets
import json
import base64
from typing import Optional

class QRDisplay:
    """Component for displaying and updating QR codes in real-time"""
    
    @staticmethod
    def render_qr_container(qr_data: Optional[str] = None, url: Optional[str] = None):
        """Render the QR code display container"""
        
        container_html = f"""
        <div class="qr-display-container">
            <div class="qr-code-wrapper">
                {f'<img src="{qr_data}" alt="QR Code" class="qr-code-image">' if qr_data else '<div class="qr-placeholder">QR code will appear here</div>'}
            </div>
            {f'<div class="url-display">{url}</div>' if url else ''}
        </div>
        
        <style>
            .qr-display-container {{
                background: #f8fafc;
                border-radius: 12px;
                padding: 2rem;
                text-align: center;
                border: 1px solid #e2e8f0;
                margin: 2rem 0;
            }}
            
            .qr-code-wrapper {{
                display: inline-block;
                padding: 1rem;
                background: white;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            
            .qr-code-image {{
                max-width: 256px;
                height: auto;
                display: block;
            }}
            
            .qr-placeholder {{
                width: 256px;
                height: 256px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #94a3b8;
                font-size: 14px;
                border: 2px dashed #cbd5e1;
                border-radius: 8px;
            }}
            
            .url-display {{
                margin-top: 1.5rem;
                padding: 0.75rem 1rem;
                background: #f1f5f9;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                font-family: monospace;
                font-size: 14px;
                word-break: break-all;
                user-select: all;
            }}
        </style>
        """
        
        st.markdown(container_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_copy_button(url: str, button_text: str = "📋 Copy URL"):
        """Render a copy to clipboard button"""
        
        button_html = f"""
        <div class="copy-button-container">
            <button onclick="copyToClipboard('{url}')" class="copy-button">
                {button_text}
            </button>
            <span id="copy-feedback" class="copy-feedback"></span>
        </div>
        
        <script>
            function copyToClipboard(text) {{
                navigator.clipboard.writeText(text).then(function() {{
                    document.getElementById('copy-feedback').textContent = '✓ Copied!';
                    setTimeout(function() {{
                        document.getElementById('copy-feedback').textContent = '';
                    }}, 2000);
                }}, function(err) {{
                    document.getElementById('copy-feedback').textContent = '❌ Failed to copy';
                }});
            }}
        </script>
        
        <style>
            .copy-button-container {{
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 1rem;
                margin: 1rem 0;
            }}
            
            .copy-button {{
                background: #3b82f6;
                color: white;
                border: none;
                padding: 0.5rem 1.5rem;
                border-radius: 6px;
                font-size: 16px;
                cursor: pointer;
                transition: background 0.2s;
            }}
            
            .copy-button:hover {{
                background: #2563eb;
            }}
            
            .copy-feedback {{
                font-size: 14px;
                color: #10b981;
                font-weight: 500;
            }}
        </style>
        """
        
        components.html(button_html, height=80)
    
    @staticmethod
    async def connect_websocket(note_id: str, ws_url: str):
        """Connect to WebSocket for real-time QR updates"""
        try:
            async with websockets.connect(f"{ws_url}/{note_id}") as websocket:
                # Subscribe to note updates
                await websocket.send(json.dumps({
                    "type": "subscribe_note",
                    "note_id": note_id
                }))
                
                # Listen for updates
                async for message in websocket:
                    data = json.loads(message)
                    if data.get("type") == "qr_update":
                        return data.get("qr_data"), data.get("url")
                        
        except Exception as e:
            st.error(f"WebSocket connection failed: {str(e)}")
            return None, None
    
    @staticmethod
    def render_expiry_info(expires_at: Optional[str] = None, is_destroy_after_read: bool = False):
        """Render expiry information"""
        if is_destroy_after_read:
            st.warning("🔥 This note will be destroyed after the first view")
        elif expires_at:
            from datetime import datetime
            exp_time = datetime.fromisoformat(expires_at)
            remaining = exp_time - datetime.utcnow()
            
            if remaining.total_seconds() > 0:
                hours = int(remaining.total_seconds() // 3600)
                minutes = int((remaining.total_seconds() % 3600) // 60)
                
                if hours > 24:
                    days = hours // 24
                    st.info(f"⏱️ Expires in {days} days")
                elif hours > 0:
                    st.info(f"⏱️ Expires in {hours}h {minutes}m")
                else:
                    st.info(f"⏱️ Expires in {minutes} minutes")
            else:
                st.error("❌ This note has expired")
    
    @staticmethod
    def render_share_options(url: str):
        """Render additional sharing options"""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📧 Email"):
                email_link = f"mailto:?subject=QwikNote&body={url}"
                st.markdown(f'<a href="{email_link}" target="_blank">Send Email</a>', unsafe_allow_html=True)
        
        with col2:
            if st.button("💬 WhatsApp"):
                wa_link = f"https://wa.me/?text={url}"
                st.markdown(f'<a href="{wa_link}" target="_blank">Share on WhatsApp</a>', unsafe_allow_html=True)
        
        with col3:
            if st.button("🐦 Twitter"):
                twitter_link = f"https://twitter.com/intent/tweet?url={url}&text=Check out this QwikNote!"
                st.markdown(f'<a href="{twitter_link}" target="_blank">Share on Twitter</a>', unsafe_allow_html=True)