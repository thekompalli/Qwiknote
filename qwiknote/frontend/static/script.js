// frontend/static/script.js

// WebSocket connection management
class QwikNoteWebSocket {
    constructor(wsUrl) {
        this.wsUrl = wsUrl;
        this.ws = null;
        this.reconnectInterval = 5000;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.clientId = this.generateClientId();
        this.messageHandlers = new Map();
    }

    generateClientId() {
        return 'client_' + Math.random().toString(36).substring(2, 15);
    }

    connect() {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            return;
        }

        try {
            this.ws = new WebSocket(`${this.wsUrl}/${this.clientId}`);
            
            this.ws.onopen = () => {
                console.log('WebSocket connected');
                this.reconnectAttempts = 0;
                this.onConnect();
            };

            this.ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                this.handleMessage(data);
            };

            this.ws.onclose = () => {
                console.log('WebSocket disconnected');
                this.reconnect();
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };
        } catch (error) {
            console.error('Failed to connect WebSocket:', error);
            this.reconnect();
        }
    }

    reconnect() {
        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
            console.error('Max reconnection attempts reached');
            return;
        }

        this.reconnectAttempts++;
        setTimeout(() => {
            console.log(`Reconnecting... (attempt ${this.reconnectAttempts})`);
            this.connect();
        }, this.reconnectInterval);
    }

    send(message) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(message));
        } else {
            console.error('WebSocket is not connected');
        }
    }

    onConnect() {
        // Send ping every 30 seconds to keep connection alive
        setInterval(() => {
            this.send({ type: 'ping' });
        }, 30000);
    }

    handleMessage(data) {
        const handler = this.messageHandlers.get(data.type);
        if (handler) {
            handler(data);
        }
    }

    on(messageType, handler) {
        this.messageHandlers.set(messageType, handler);
    }

    subscribeToNote(noteId) {
        this.send({
            type: 'subscribe_note',
            note_id: noteId
        });
    }

    requestQRUpdate(content, url) {
        this.send({
            type: 'generate_qr',
            content: content,
            url: url
        });
    }
}

// QR Code generation and display
class QRCodeManager {
    constructor(wsConnection) {
        this.wsConnection = wsConnection;
        this.currentNoteId = null;
        this.qrContainer = null;
        
        // Set up message handlers
        this.wsConnection.on('qr_update', (data) => this.updateQRCode(data));
        this.wsConnection.on('subscribed', (data) => this.onSubscribed(data));
    }

    init(containerId) {
        this.qrContainer = document.getElementById(containerId);
        if (!this.qrContainer) {
            console.error('QR container not found');
        }
    }

    updateQRCode(data) {
        if (!this.qrContainer) return;

        const { qr_data, url } = data;
        
        // Update QR code image
        const qrImage = this.qrContainer.querySelector('.qr-code-image');
        if (qrImage) {
            qrImage.src = qr_data;
            qrImage.classList.add('fade-in');
        } else {
            // Create new QR code element
            const qrWrapper = document.createElement('div');
            qrWrapper.className = 'qr-code-wrapper fade-in';
            qrWrapper.innerHTML = `
                <img src="${qr_data}" alt="QR Code" class="qr-code-image">
            `;
            this.qrContainer.appendChild(qrWrapper);
        }

        // Update URL display
        this.updateUrlDisplay(url);
    }

    updateUrlDisplay(url) {
        const urlDisplay = document.querySelector('.url-display');
        if (urlDisplay) {
            urlDisplay.textContent = url;
            urlDisplay.onclick = () => this.copyToClipboard(url);
        }
    }

    onSubscribed(data) {
        console.log(`Subscribed to note: ${data.note_id}`);
        this.currentNoteId = data.note_id;
    }

    copyToClipboard(text) {
        navigator.clipboard.writeText(text).then(() => {
            this.showCopyFeedback('Copied!');
        }).catch(() => {
            this.showCopyFeedback('Failed to copy', 'error');
        });
    }

    showCopyFeedback(message, type = 'success') {
        const feedback = document.createElement('div');
        feedback.className = `copy-feedback status-${type} fade-in`;
        feedback.textContent = message;
        
        this.qrContainer.appendChild(feedback);
        
        setTimeout(() => {
            feedback.remove();
        }, 2000);
    }
}

// File upload handler
class FileUploadHandler {
    constructor(uploadAreaId) {
        this.uploadArea = document.getElementById(uploadAreaId);
        this.fileInput = null;
        this.init();
    }

    init() {
        if (!this.uploadArea) return;

        // Create hidden file input
        this.fileInput = document.createElement('input');
        this.fileInput.type = 'file';
        this.fileInput.style.display = 'none';
        this.fileInput.accept = '.txt,.pdf,.png,.jpg,.jpeg,.gif,.doc,.docx,.xls,.xlsx,.csv,.zip,.py,.js,.html,.css,.json,.xml';
        document.body.appendChild(this.fileInput);

        // Set up event listeners
        this.uploadArea.addEventListener('click', () => this.fileInput.click());
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        
        // Drag and drop
        this.uploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
        this.uploadArea.addEventListener('dragleave', (e) => this.handleDragLeave(e));
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e));
    }

    handleFileSelect(event) {
        const file = event.target.files[0];
        if (file) {
            this.uploadFile(file);
        }
    }

    handleDragOver(event) {
        event.preventDefault();
        this.uploadArea.classList.add('dragging');
    }

    handleDragLeave(event) {
        event.preventDefault();
        this.uploadArea.classList.remove('dragging');
    }

    handleDrop(event) {
        event.preventDefault();
        this.uploadArea.classList.remove('dragging');
        
        const file = event.dataTransfer.files[0];
        if (file) {
            this.uploadFile(file);
        }
    }

    uploadFile(file) {
        // Validate file size (10MB limit)
        if (file.size > 10 * 1024 * 1024) {
            this.showError('File size exceeds 10MB limit');
            return;
        }

        // Show upload progress
        this.showProgress(file.name);

        // This would normally trigger the Streamlit file upload
        // In a real implementation, you'd communicate with Streamlit
        console.log('File selected:', file.name);
    }

    showProgress(fileName) {
        this.uploadArea.innerHTML = `
            <div class="upload-progress">
                <div class="spinner"></div>
                <p>Uploading ${fileName}...</p>
            </div>
        `;
    }

    showError(message) {
        const error = document.createElement('div');
        error.className = 'status-message status-error';
        error.textContent = message;
        this.uploadArea.appendChild(error);
        
        setTimeout(() => error.remove(), 3000);
    }
}

// Content formatter
class ContentFormatter {
    constructor(editorId) {
        this.editor = document.getElementById(editorId);
        this.toolbar = null;
        this.init();
    }

    init() {
        if (!this.editor) return;

        // Create toolbar if it doesn't exist
        this.createToolbar();
        
        // Set up keyboard shortcuts
        this.editor.addEventListener('keydown', (e) => this.handleKeyboard(e));
    }

    createToolbar() {
        this.toolbar = document.createElement('div');
        this.toolbar.className = 'editor-toolbar';
        
        const buttons = [
            { icon: 'B', command: 'bold', title: 'Bold (Ctrl+B)' },
            { icon: 'I', command: 'italic', title: 'Italic (Ctrl+I)' },
            { icon: '</>', command: 'code', title: 'Code (Ctrl+`)' },
            { icon: '🔗', command: 'link', title: 'Link (Ctrl+K)' }
        ];

        buttons.forEach(btn => {
            const button = document.createElement('button');
            button.className = 'editor-button';
            button.innerHTML = btn.icon;
            button.title = btn.title;
            button.onclick = () => this.formatText(btn.command);
            this.toolbar.appendChild(button);
        });

        this.editor.parentNode.insertBefore(this.toolbar, this.editor);
    }

    formatText(command) {
        const start = this.editor.selectionStart;
        const end = this.editor.selectionEnd;
        const selectedText = this.editor.value.substring(start, end);
        
        if (!selectedText) return;

        let formattedText = '';
        switch (command) {
            case 'bold':
                formattedText = `**${selectedText}**`;
                break;
            case 'italic':
                formattedText = `*${selectedText}*`;
                break;
            case 'code':
                formattedText = `\`${selectedText}\``;
                break;
            case 'link':
                const url = prompt('Enter URL:');
                if (url) {
                    formattedText = `[${selectedText}](${url})`;
                }
                break;
        }

        if (formattedText) {
            this.editor.value = 
                this.editor.value.substring(0, start) + 
                formattedText + 
                this.editor.value.substring(end);
            
            // Update cursor position
            this.editor.selectionStart = start;
            this.editor.selectionEnd = start + formattedText.length;
            this.editor.focus();
        }
    }

    handleKeyboard(event) {
        if (event.ctrlKey || event.metaKey) {
            switch (event.key) {
                case 'b':
                    event.preventDefault();
                    this.formatText('bold');
                    break;
                case 'i':
                    event.preventDefault();
                    this.formatText('italic');
                    break;
                case '`':
                    event.preventDefault();
                    this.formatText('code');
                    break;
                case 'k':
                    event.preventDefault();
                    this.formatText('link');
                    break;
            }
        }
    }
}

// Initialize everything when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Get WebSocket URL from environment or default
    const wsUrl = window.WS_URL || 'ws://localhost:8000/ws';
    
    // Initialize WebSocket connection
    const wsConnection = new QwikNoteWebSocket(wsUrl);
    wsConnection.connect();
    
    // Initialize QR code manager
    const qrManager = new QRCodeManager(wsConnection);
    qrManager.init('qr-container');
    
    // Initialize file upload handler
    const fileUploader = new FileUploadHandler('file-upload-area');
    
    // Initialize content formatter
    const formatter = new ContentFormatter('content-editor');
    
    // Make them globally available
    window.qwikNote = {
        ws: wsConnection,
        qr: qrManager,
        uploader: fileUploader,
        formatter: formatter
    };
});

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function formatFileSize(bytes) {
    const sizes = ['B', 'KB', 'MB', 'GB'];
    if (bytes === 0) return '0 B';
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i];
}

function formatTimeRemaining(seconds) {
    if (seconds < 60) return `${seconds} seconds`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours`;
    return `${Math.floor(seconds / 86400)} days`;
}