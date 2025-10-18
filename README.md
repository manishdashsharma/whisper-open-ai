# 🎤 Whisper AI - Self-Hosted Speech-to-Text API

A production-ready, self-hosted OpenAI Whisper API service built with Flask and Docker. Transform audio files into accurate transcriptions with support for multiple languages and formats.

## ✨ Features

- **Multi-format Support**: WAV, MP3, MP4, M4A, FLAC, OGG, WebM
- **Multiple Languages**: Automatic language detection or manual specification
- **Production Ready**: Docker containerized with health checks and logging
- **Secure**: File validation, size limits, and automatic cleanup
- **Fast Processing**: Optimized with Gunicorn and configurable Whisper models
- **RESTful API**: Simple HTTP endpoints for easy integration
- **Detailed Response**: Includes segments, timestamps, confidence scores

## 📋 API Documentation

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "model": "base",
  "timestamp": 1697123456,
  "version": "1.0.0"
}
```

### Audio Transcription
```http
POST /transcribe
Content-Type: multipart/form-data
```

**Parameters:**
- `audio` (file, required): Audio file to transcribe
- `language` (string, optional): Language code (e.g., "en", "es", "fr")

**Example using cURL:**
```bash
curl -X POST http://localhost:8000/transcribe \
  -F "audio=@sample.mp3" \
  -F "language=en"
```

**Response:**
```json
{
  "text": "Hello, this is a sample transcription.",
  "language": "english",
  "segments": [
    {
      "start": 0.0,
      "end": 3.24,
      "text": "Hello, this is a sample transcription."
    }
  ],
  "duration": 3.24,
  "processing_time": 1.45,
  "confidence": 0.92
}
```

### Model Selection

Choose the right model for your needs:

| Model | Size | Speed | Accuracy | RAM Usage |
|-------|------|-------|----------|-----------|
| `tiny` | ~39MB | Fastest | Basic | ~1GB |
| `base` | ~74MB | Fast | Good | ~1GB |
| `small` | ~244MB | Medium | Better | ~2GB |
| `medium` | ~769MB | Slow | High | ~5GB |
| `large` | ~1550MB | Slowest | Best | ~10GB |

Update in `docker-compose.yml`:
```yaml
environment:
  - WHISPER_MODEL=small
```

## 🔒 Security Features

- **File Validation**: Only approved audio formats accepted
- **Size Limits**: Maximum 100MB file uploads
- **Temporary Files**: Automatic cleanup after processing
- **Non-root User**: Container runs with dedicated user
- **Rate Limiting**: Optional rate limiting configuration
- **Input Sanitization**: Secure filename handling

---

Made with ❤️ By Manish for the open-source community