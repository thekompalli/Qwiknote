# 📋 QwikNote

QwikNote is a frictionless content bridge - the fastest way to move information from one screen to another using QR codes. Think of it as a temporary shareable clipboard or digital Post-it note with zero friction (no sign-ups, no unnecessary clicks).

## ✨ Features

- **Instant Sharing**: Create a QR code in seconds for any text or file
- **No Sign-up Required**: Completely anonymous and frictionless
- **Rich Text Support**: Bold, italics, links, and code formatting
- **File Sharing**: Drag-and-drop files up to 10MB
- **Customizable Expiry**: 10 minutes to 1 week, or destroy after first view
- **Real-time QR Generation**: QR code updates as you type
- **Mobile Optimized**: Scan QR → tap notification → instant access
- **Self-hosted**: Full control over your data

## 🚀 Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/yourusername/qwiknote.git
cd qwiknote
```

2. Copy the environment template:
```bash
cp .env.example .env
```

3. Start the services:
```bash
docker-compose up -d
```

4. Access QwikNote:
- Main app: http://localhost:8501
- API docs: http://localhost:8000/docs

### Manual Installation

#### Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

#### Redis Setup

Install and run Redis:
```bash
# Ubuntu/Debian
sudo apt-get install redis-server
redis-server

# macOS
brew install redis
brew services start redis
```

## 🏗️ Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Frontend  │────▶│   Backend   │────▶│    Redis    │
│ (Streamlit) │     │  (FastAPI)  │     │   (Cache)   │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ File Storage│
                    └─────────────┘
```

### Technology Stack

- **Frontend**: Streamlit (Python)
- **Backend**: FastAPI (Python)
- **Cache**: Redis
- **Real-time**: WebSockets
- **Deployment**: Docker & Docker Compose

## 📝 API Documentation

### Create Note
```http
POST /api/v1/notes
Content-Type: application/json

{
  "content": "Your text here",
  "expiry": "24_hours",
  "content_type": "text"
}
```

### Get Note
```http
GET /api/v1/notes/{note_id}?destroy=false
```

### Upload File
```http
POST /api/v1/files/upload
Content-Type: multipart/form-data
```

### WebSocket Connection
```javascript
ws://localhost:8000/ws/{client_id}
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `REDIS_HOST` | Redis server hostname | `redis` |
| `REDIS_PORT` | Redis server port | `6379` |
| `MAX_FILE_SIZE` | Maximum file size in bytes | `10485760` (10MB) |
| `CLEANUP_INTERVAL` | Cleanup job interval in seconds | `300` (5 min) |
| `FRONTEND_URL` | Frontend URL for CORS | `http://localhost:8501` |

### Expiry Options

- `10_minutes`: 10 minutes
- `1_hour`: 1 hour
- `24_hours`: 24 hours (default)
- `1_week`: 1 week
- `destroy_after_read`: Destroyed after first view

## 🛡️ Security

- All content is temporarily stored in Redis with automatic expiry
- File uploads are validated by extension and MIME type
- HTML content is sanitized to prevent XSS
- Rate limiting prevents abuse
- No user data or analytics collected

## 📱 Mobile Usage

1. Visit qwiknote.io on desktop
2. Type/paste content or upload file
3. Scan QR code with phone camera
4. Tap the notification
5. Content opens instantly

## 🚢 Production Deployment

### With Docker Compose

```bash
# Use production profile for nginx
docker-compose --profile production up -d
```

### SSL/TLS Setup

1. Place SSL certificates in `./ssl/` directory
2. Update `nginx.conf` with your domain
3. Enable the production profile

### Scaling

- Redis: Use Redis Cluster for high availability
- Backend: Run multiple instances behind a load balancer
- Storage: Use object storage (S3, MinIO) for files

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- Streamlit for rapid UI development
- Redis for blazing-fast caching
- The open-source community

## 📞 Support

- Documentation: [docs.qwiknote.io](https://docs.qwiknote.io)
- Issues: [GitHub Issues](https://github.com/yourusername/qwiknote/issues)
- Discussions: [GitHub Discussions](https://github.com/yourusername/qwiknote/discussions)

---

Made with ❤️ by the QwikNote team