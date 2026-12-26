# YouTube Transcript API v1

A FastAPI-based REST API for fetching YouTube video transcripts with multi-language support and automatic translation capabilities.

## Features

- **Multi-language Support**: Specify preferred languages in order of priority
- **Intelligent Fallback**: Automatically falls back through available transcript options
- **Auto-translation**: Translate transcripts to English when preferred language unavailable
- **Time-based Chunking**: Split transcripts into configurable chunks for RAG applications
- **Comprehensive Metadata**: Get detailed information about video duration, language, and more
- **OpenAPI Documentation**: Auto-generated Swagger UI and ReDoc documentation

## Installation

### 1. Install Dependencies

```bash
# From the project root
pip install -r requirements.txt

# Or using uv
uv sync
```

### 2. Run the Server

```bash
# From the v1 directory
cd servers/api/v1
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# Or from the project root
uvicorn servers.api.v1.main:app --reload --host 127.0.0.1 --port 8000
```

## API Documentation

Once the server is running, access the documentation at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Endpoints

### Health Check

```
GET /health
```

Returns API health status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "service": "youtube-transcript-api"
}
```

### Fetch Transcript

```
POST /api/v1/transcripts/fetch
```

Fetch a transcript with full configuration options.

**Request Body:**
```json
{
  "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "preferred_languages": "en,fr,es,de,pt",
  "chunk_size": 60,
  "attempt_translation": true
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `video_url` | string | required | YouTube video URL or video ID |
| `preferred_languages` | string | "en,fr,es,de,pt" | Comma-separated language codes |
| `chunk_size` | integer | 0 | Chunk duration in seconds (0 = no chunking) |
| `attempt_translation` | boolean | true | Try to translate to English if needed |

**Success Response:**
```json
{
  "success": true,
  "transcript": "Full transcript text here...",
  "metadata": {
    "video_id": "dQw4w9WgXcQ",
    "video_url": "https://youtube.com/watch?v=dQw4w9WgXcQ",
    "language": "en",
    "is_auto_generated": false,
    "total_entries": 150,
    "duration_seconds": 213.5,
    "chunk_size": 60,
    "num_chunks": 4
  },
  "chunks": [
    "First chunk of text...",
    "Second chunk of text...",
    "Third chunk of text...",
    "Fourth chunk of text..."
  ]
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Transcripts are disabled for this video",
  "error_type": "TranscriptsDisabled",
  "video_id": "dQw4w9WgXcQ"
}
```

### Fetch Transcript (GET)

```
GET /api/v1/transcripts/fetch
```

Simple GET endpoint that accepts either a video ID or full YouTube URL.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video` | string | required | YouTube video URL or video ID |
| `languages` | string | "en,fr,es,de,pt" | Preferred languages |
| `chunk_size` | integer | 0 | Chunk duration in seconds |
| `translate` | boolean | true | Attempt translation |

**Examples:**
```
# Using video ID
GET /api/v1/transcripts/fetch?video=dQw4w9WgXcQ

# Using full URL
GET /api/v1/transcripts/fetch?video=https://www.youtube.com/watch?v=dQw4w9WgXcQ

# With options
GET /api/v1/transcripts/fetch?video=dQw4w9WgXcQ&languages=en,fr&chunk_size=60
```

### List Available Transcripts

```
POST /api/v1/transcripts/available
```

List all available transcripts for a video without fetching content.

**Request Body:**
```json
{
  "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

**Response:**
```json
{
  "success": true,
  "video_id": "dQw4w9WgXcQ",
  "available_transcripts": [
    {
      "language": "English",
      "language_code": "en",
      "is_generated": false,
      "is_translatable": true,
      "translation_languages": [
        {"code": "fr", "name": "French"},
        {"code": "es", "name": "Spanish"}
      ]
    }
  ],
  "total_available": 1
}
```

## Usage Examples

### Python with requests

```python
import requests

# Fetch transcript
response = requests.post(
    "http://localhost:8000/api/v1/transcripts/fetch",
    json={
        "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "preferred_languages": "en,fr",
        "chunk_size": 60,
        "attempt_translation": True
    }
)

data = response.json()
if data["success"]:
    print(f"Transcript: {data['transcript'][:200]}...")
    print(f"Language: {data['metadata']['language']}")
    if data.get("chunks"):
        print(f"Chunks: {len(data['chunks'])}")
else:
    print(f"Error: {data['error']}")
```

### cURL

```bash
# Fetch transcript
curl -X POST "http://localhost:8000/api/v1/transcripts/fetch" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "chunk_size": 60}'

# List available transcripts
curl -X POST "http://localhost:8000/api/v1/transcripts/available" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'

# Simple GET request with video ID
curl "http://localhost:8000/api/v1/transcripts/fetch?video=dQw4w9WgXcQ&chunk_size=60"

# Simple GET request with full URL (URL-encoded)
curl "http://localhost:8000/api/v1/transcripts/fetch?video=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DdQw4w9WgXcQ"
```

### JavaScript/TypeScript

```typescript
const fetchTranscript = async (videoUrl: string) => {
  const response = await fetch("http://localhost:8000/api/v1/transcripts/fetch", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      video_url: videoUrl,
      preferred_languages: "en,fr,es",
      chunk_size: 60,
      attempt_translation: true
    })
  });

  return response.json();
};

// Usage
const data = await fetchTranscript("https://www.youtube.com/watch?v=dQw4w9WgXcQ");
console.log(data);
```

## Project Structure

```
servers/api/v1/
├── __init__.py          # Package initialization and version
├── main.py              # FastAPI application entry point
├── schemas.py           # Pydantic models for request/response
├── dependencies.py      # Dependency injection utilities
├── README.md            # This documentation
└── routes/
    ├── __init__.py      # Routes package
    └── transcript.py    # Transcript API endpoints
```

## Error Handling

The API returns structured error responses with the following error types:

| Error Type | Description |
|------------|-------------|
| `TranscriptsDisabled` | Video has transcripts/captions disabled |
| `NoTranscriptFound` | No transcripts available in any language |
| `ValueError` | Invalid video URL format |
| `Exception` | Unexpected server error |

## Access Control

The API has no authentication, so by default it only serves this machine: it binds to `127.0.0.1` and only accepts local `Host` names and web origins. Two environment variables (comma-separated) open it up:

- `CORS_ORIGINS`: extra web origins allowed to call the API, e.g. `https://myapp.com`
- `ALLOWED_HOSTS`: extra host names the API answers to, e.g. `api.myapp.com`

Add authentication before exposing the API to a network.

## Language Fallback Strategy

1. **Manual transcripts**: Try preferred languages in order
2. **Auto-generated**: Try preferred languages in order
3. **Any available**: Get first available transcript
4. **Translation**: Translate to English if enabled and original not in preferred languages
