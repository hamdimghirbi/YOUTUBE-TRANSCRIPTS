# YouTube Data Toolkit

A robust Python application for fetching YouTube video **transcripts**, **metadata**, and **comments** with multi-language support, intelligent fallback strategies, and a RESTful API. No YouTube API key required.

## Table of Contents

- [Features](#features)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
  - [Basic Script](#basic-script)
  - [Advanced Modules](#advanced-modules)
  - [REST API](#rest-api)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Data Flow](#data-flow)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [License](#license)

---

## Features

### Transcripts
- **Multi-language Support**: Configure preferred languages with priority ordering (default: English, French, Spanish, German, Portuguese)
- **Intelligent Fallback Strategy**: Automatically tries manual transcripts, then auto-generated, then translation
- **Automatic Translation**: Translate transcripts to English when preferred languages are unavailable
- **Time-based Chunking**: Split transcripts into configurable chunks (ideal for RAG applications)
- **Multiple Output Formats**: JSON, plain text, SRT, and WebVTT formats

### Metadata
- **Comprehensive Video Info**: Title, description, channel, upload date, duration, view/like counts
- **Tags & Categories**: Full tag list and category classification
- **No API Key**: Uses yt-dlp for extraction without a YouTube Data API key
- **Thumbnail & Availability**: Thumbnail URL, age limit, live status, availability

### Comments
- **Full Comment Extraction**: Text, author, votes, timestamps, heart status
- **Sort Options**: Sort by popular (top comments) or recent (newest first)
- **Reply Detection**: Identifies replies vs top-level comments
- **No API Key**: Uses youtube-comment-downloader for scraping without credentials

### General
- **Multiple URL Formats**: Handles standard YouTube URLs, shortened URLs, and embed URLs
- **RESTful API**: FastAPI-powered REST API with OpenAPI documentation
- **GET & POST**: Every endpoint supports both query parameters (GET) and JSON body (POST)

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        CLI[Command Line Interface]
        API_Client[REST API Client]
        Test[Test Scripts]
    end

    subgraph "API Layer"
        FastAPI[FastAPI Server]
        TRoutes[Transcript Routes]
        MRoutes[Metadata Routes]
        CRoutes[Comments Routes]
        Schemas[Pydantic Schemas]
        DI[Dependency Injection]
    end

    subgraph "Core Layer"
        TFetcher[YouTubeTranscriptFetcher]
        MFetcher[YouTubeMetadataFetcher]
        CFetcher[YouTubeCommentsFetcher]
        Extractor[Video ID Extractor]
        Chunker[Transcript Chunker]
        Translator[Language Handler]
    end

    subgraph "External Services"
        YT_API[youtube-transcript-api]
        YT_DLP[yt-dlp]
        YT_CD[youtube-comment-downloader]
        YouTube[YouTube Platform]
    end

    CLI --> TFetcher
    CLI --> MFetcher
    CLI --> CFetcher
    Test --> TFetcher
    API_Client --> FastAPI
    FastAPI --> TRoutes
    FastAPI --> MRoutes
    FastAPI --> CRoutes
    TRoutes --> DI
    MRoutes --> DI
    CRoutes --> DI
    DI --> TFetcher
    DI --> MFetcher
    DI --> CFetcher
    TRoutes --> Schemas
    MRoutes --> Schemas
    CRoutes --> Schemas
    TFetcher --> Extractor
    TFetcher --> Chunker
    TFetcher --> Translator
    TFetcher --> YT_API
    MFetcher --> YT_DLP
    CFetcher --> YT_CD
    YT_API --> YouTube
    YT_DLP --> YouTube
    YT_CD --> YouTube
```

---

## Project Structure

### Directory Layout

```
YOUTUBE/
├── .gitignore                     # Git ignore rules
├── .python-version                # Python version (3.12)
├── pyproject.toml                 # Project configuration & dependencies
├── requirements.txt               # Pip dependencies
├── uv.lock                        # UV package manager lock file
├── CLAUDE.md                      # AI assistant project instructions
├── README.md                      # This file
│
├── basic/
│   └── main.py                    # Basic command-line transcript script
│
├── advanced/
│   ├── youtube_transcript_fetcher.py  # Core transcript logic
│   ├── youtube_metadata_fetcher.py    # Core metadata logic (yt-dlp)
│   └── youtube_comments_fetcher.py    # Core comments logic
│
├── launcher/
│   └── start_api.cmd              # Windows launcher script
│
├── servers/
│   └── api/
│       └── v1/
│           ├── __init__.py            # Package init (version 1.0.0)
│           ├── main.py                # FastAPI application entry
│           ├── schemas.py             # Request/Response models
│           ├── dependencies.py        # Dependency injection
│           └── routes/
│               ├── __init__.py        # Routes package
│               ├── transcript.py      # Transcript API endpoints
│               ├── metadata.py        # Metadata API endpoints
│               └── comments.py        # Comments API endpoints
│
└── tests/
    ├── __init__.py
    ├── quick_test.py                  # Quick interactive test
    └── test_*.py                      # Offline pytest suite
```

---

## Installation

### Prerequisites

- Python 3.12 or higher
- pip or uv package manager

### Using uv (Recommended)

```bash
# Install uv if not already installed
pip install uv

# Clone and setup
git clone <repository-url>
cd YOUTUBE
uv sync
```

### Using pip

```bash
git clone <repository-url>
cd YOUTUBE

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Dependencies

| Package | Version | Description |
|---------|---------|-------------|
| `youtube-transcript-api` | >=1.2.3 | YouTube transcript extraction |
| `yt-dlp[default]` | >=2025.11.12 | Metadata, search and channel extraction |
| `youtube-comment-downloader` | >=0.1.68 | Comment scraping |
| `fastapi` | >=0.109.0 | Web framework for REST API |
| `uvicorn[standard]` | >=0.27.0 | ASGI server |
| `pydantic` | >=2.0.0 | Data validation |
| `pytest` | >=8.0.0 | Testing framework (dev) |
| `httpx` | >=0.27.0 | HTTP client for tests (dev) |

---

## Quick Start

### Fetch a transcript in 3 lines

```python
from advanced.youtube_transcript_fetcher import get_youtube_transcript

result = get_youtube_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
print(result["transcript"])
```

### Fetch metadata in 3 lines

```python
from advanced.youtube_metadata_fetcher import get_youtube_metadata

result = get_youtube_metadata("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
print(result["metadata"]["title"], "-", result["metadata"]["view_count"], "views")
```

### Fetch comments in 3 lines

```python
from advanced.youtube_comments_fetcher import get_youtube_comments

result = get_youtube_comments("https://www.youtube.com/watch?v=dQw4w9WgXcQ", max_comments=10)
for c in result["comments"]:
    print(f"{c['author']}: {c['text'][:80]}")
```

### Start the API server

```bash
# Using the launcher (Windows)
cd launcher
start_api.cmd

# Or directly
.venv\Scripts\python -m uvicorn servers.api.v1.main:app --reload --host 127.0.0.1 --port 8000

# Server runs at http://localhost:8000
# API docs at http://localhost:8000/docs
```

---

## Usage

### Basic Script

The basic script provides a simple command-line interface for quick transcript extraction.

```bash
cd basic

# Fetch transcript by URL
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Fetch with specific languages
python main.py "VIDEO_ID" "en,fr,es"

# Run demo mode
python main.py
```

### Advanced Modules

#### Transcript Fetcher

```python
from advanced.youtube_transcript_fetcher import YouTubeTranscriptFetcher

fetcher = YouTubeTranscriptFetcher(preferred_languages="en,fr,de")

# Fetch transcript with chunking
result = fetcher.fetch_transcript(
    video_url="https://www.youtube.com/watch?v=VIDEO_ID",
    chunk_size=300,  # 5-minute chunks
    attempt_translation=True
)

print(f"Language: {result['metadata']['language']}")
print(f"Chunks: {len(result['chunks'])}")

# List available transcripts
available = fetcher.get_available_transcripts("VIDEO_ID")
```

#### Metadata Fetcher

```python
from advanced.youtube_metadata_fetcher import YouTubeMetadataFetcher

fetcher = YouTubeMetadataFetcher()
result = fetcher.fetch_metadata("https://www.youtube.com/watch?v=VIDEO_ID")

if result["success"]:
    meta = result["metadata"]
    print(f"Title: {meta['title']}")
    print(f"Channel: {meta['channel']}")
    print(f"Views: {meta['view_count']:,}")
    print(f"Likes: {meta['like_count']:,}")
    print(f"Duration: {meta['duration']}s")
    print(f"Tags: {', '.join(meta['tags'][:5])}")
```

#### Comments Fetcher

```python
from advanced.youtube_comments_fetcher import YouTubeCommentsFetcher

fetcher = YouTubeCommentsFetcher()
result = fetcher.fetch_comments(
    video_url="https://www.youtube.com/watch?v=VIDEO_ID",
    max_comments=50,
    sort_by=0  # 0 = popular, 1 = recent
)

if result["success"]:
    for comment in result["comments"]:
        prefix = "  -> " if comment["reply"] else ""
        heart = " <3" if comment["heart"] else ""
        print(f"{prefix}{comment['author']} ({comment['votes']}){heart}")
        print(f"{prefix}  {comment['text'][:100]}")
```

### REST API

**Starting the server:**

```bash
# Using the launcher (Windows)
cd launcher && start_api.cmd

# Using uvicorn directly (use the project's venv Python)
.venv\Scripts\python -m uvicorn servers.api.v1.main:app --reload --host 127.0.0.1 --port 8000
```

**Example API calls:**

```bash
# Fetch transcript
curl -X POST "http://localhost:8000/api/v1/transcripts/fetch" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://www.youtube.com/watch?v=VIDEO_ID"}'

# Fetch transcript with options
curl -X POST "http://localhost:8000/api/v1/transcripts/fetch" \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "VIDEO_ID",
    "preferred_languages": "fr,en",
    "chunk_size": 300,
    "attempt_translation": true
  }'

# Fetch metadata
curl -X POST "http://localhost:8000/api/v1/metadata/fetch" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://www.youtube.com/watch?v=VIDEO_ID"}'

# Fetch comments (top 50, sorted by popular)
curl -X POST "http://localhost:8000/api/v1/comments/fetch" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "VIDEO_ID", "max_comments": 50, "sort_by": 0}'

# GET equivalents (browser-friendly)
curl "http://localhost:8000/api/v1/transcripts/fetch?video=VIDEO_ID&chunk_size=60"
curl "http://localhost:8000/api/v1/metadata/fetch?video=VIDEO_ID"
curl "http://localhost:8000/api/v1/comments/fetch?video=VIDEO_ID&max_comments=20&sort_by=0"

# List available transcripts
curl -X POST "http://localhost:8000/api/v1/transcripts/available" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "VIDEO_ID"}'

# Health check
curl "http://localhost:8000/health"
```

---

## API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API information and documentation links |
| `GET` | `/health` | Health check endpoint |
| `POST` | `/api/v1/transcripts/fetch` | Fetch transcript (JSON body) |
| `GET` | `/api/v1/transcripts/fetch` | Fetch transcript (query parameters) |
| `POST` | `/api/v1/transcripts/available` | List available transcripts |
| `POST` | `/api/v1/metadata/fetch` | Fetch video metadata (JSON body) |
| `GET` | `/api/v1/metadata/fetch` | Fetch video metadata (query parameters) |
| `POST` | `/api/v1/comments/fetch` | Fetch video comments (JSON body) |
| `GET` | `/api/v1/comments/fetch` | Fetch video comments (query parameters) |
| `POST` | `/api/v1/search/fetch` | Search videos or channels (JSON body) |
| `GET` | `/api/v1/search/fetch` | Search videos or channels (query parameters) |
| `POST` | `/api/v1/channels/fetch` | Fetch channel details, uploads and metrics (JSON body) |
| `GET` | `/api/v1/channels/fetch` | Fetch channel details, uploads and metrics (query parameters) |

### Request Models

#### TranscriptRequest (POST `/api/v1/transcripts/fetch`)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `video_url` | string | required | YouTube video URL or ID |
| `preferred_languages` | string | `"en,fr,es,de,pt"` | Comma-separated language codes |
| `chunk_size` | integer | `0` | Chunk duration in seconds (0 = no chunking) |
| `attempt_translation` | boolean | `true` | Translate if preferred language unavailable |

#### MetadataRequest (POST `/api/v1/metadata/fetch`)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `video_url` | string | required | YouTube video URL or ID |

#### CommentsRequest (POST `/api/v1/comments/fetch`)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `video_url` | string | required | YouTube video URL or ID |
| `max_comments` | integer | `100` | Max comments to fetch (0 = all) |
| `sort_by` | integer | `1` | 0 = popular, 1 = recent |

#### SearchRequest (POST `/api/v1/search/fetch`)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `query` | string | required | Search terms |
| `max_results` | integer | `10` | 1-200 |
| `search_type` | string | `"video"` | `video` or `channel` |

#### ChannelRequest (POST `/api/v1/channels/fetch`)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `channel` | string | required | Channel URL, @handle or ID |
| `max_videos` | integer | `30` | Latest uploads to list, 1-500 |
| `content_type` | string | `"videos"` | `videos`, `shorts` or `streams` |

### Response Examples

#### Transcript Success

```json
{
  "success": true,
  "transcript": "Hello and welcome to this video...",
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
  "chunks": ["Hello and welcome...", "In this section...", "..."]
}
```

#### Metadata Success

```json
{
  "success": true,
  "metadata": {
    "video_id": "dQw4w9WgXcQ",
    "title": "Rick Astley - Never Gonna Give You Up",
    "description": "The official video for...",
    "channel": "Rick Astley",
    "channel_id": "UCuAXFkgsw1L7xaCfnd5JJOw",
    "upload_date": "20091025",
    "duration": 212,
    "view_count": 1500000000,
    "like_count": 15000000,
    "comment_count": 3000000,
    "tags": ["rick astley", "never gonna give you up", "music video"],
    "categories": ["Music"],
    "thumbnail": "https://i.ytimg.com/vi/dQw4w9WgXcQ/maxresdefault.jpg",
    "language": "en",
    "age_limit": 0,
    "live_status": "not_live",
    "availability": "public",
    "webpage_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  }
}
```

#### Comments Success

```json
{
  "success": true,
  "video_id": "dQw4w9WgXcQ",
  "total_fetched": 50,
  "sort_by": "popular",
  "comments": [
    {
      "id": "UgxK...",
      "text": "This song will never get old!",
      "author": "MusicFan",
      "channel": "UC...",
      "votes": "15K",
      "time": "2 years ago",
      "heart": true,
      "reply": false,
      "time_parsed": 1680000000.0
    }
  ]
}
```

#### Error Response (all endpoints)

```json
{
  "success": false,
  "error": "Detailed error message",
  "error_type": "TranscriptsDisabled"
}
```

---

## Configuration

### Default Settings

| Setting | Value | Description |
|---------|-------|-------------|
| Python Version | 3.12+ | Minimum required version |
| Default Languages | `en,fr,es,de,pt` | Language priority order |
| Default Max Comments | `100` | Comments per request |
| API Host | `127.0.0.1` | Server binding address (this machine only) |
| API Port | `8000` | Server port |
| `CORS_ORIGINS` | localhost only | Extra allowed web origins, comma-separated |
| `ALLOWED_HOSTS` | localhost only | Extra accepted `Host` names, comma-separated |

### Language Priority (Transcripts)

The fetcher uses an intelligent fallback strategy:

```mermaid
flowchart TD
    Start([Fetch Request]) --> Extract[Extract Video ID]
    Extract --> Manual{Manual Transcript<br/>in Preferred Language?}
    Manual -->|Yes| Return([Return Transcript])
    Manual -->|No| Auto{Auto-Generated<br/>in Preferred Language?}
    Auto -->|Yes| Return
    Auto -->|No| Translate{Translation<br/>Enabled?}
    Translate -->|Yes| GetAny[Get Any Available]
    GetAny --> TranslateEN[Translate to English]
    TranslateEN --> Return
    Translate -->|No| Error([Raise Error])
```

---

## Data Flow

### Complete Request Flow

```mermaid
flowchart TB
    subgraph "Input Processing"
        URL[YouTube URL/ID] --> Validate[Validate Input]
        Validate --> Extract[Extract Video ID]
    end

    subgraph "Data Fetching"
        Extract --> T[Transcript Fetch]
        Extract --> M[Metadata Fetch]
        Extract --> C[Comments Fetch]

        T --> YT_API[youtube-transcript-api]
        M --> YT_DLP[yt-dlp]
        C --> YT_CD[youtube-comment-downloader]
    end

    subgraph "Post-Processing"
        YT_API --> Chunk{Chunking?}
        Chunk -->|Yes| CreateChunks[Create Time-based Chunks]
        Chunk -->|No| FormatT[Format Response]
        CreateChunks --> FormatT

        YT_DLP --> FormatM[Format Metadata]
        YT_CD --> FormatC[Format Comments]
    end

    subgraph "Response"
        FormatT --> Response[JSON Response]
        FormatM --> Response
        FormatC --> Response
    end
```

---

## Error Handling

The application handles various error scenarios gracefully:

| Error Type | Applies To | Description |
|------------|------------|-------------|
| `ValueError` | All | Invalid video ID or URL format |
| `TranscriptsDisabled` | Transcripts | Video has no captions/transcripts |
| `NoTranscriptFound` | Transcripts | Preferred languages not available |
| `DownloadError` | Metadata | yt-dlp could not extract video info |
| `Exception` | All | Generic/unexpected errors |

All error responses follow the same format:

```json
{
  "success": false,
  "error": "Detailed error message",
  "error_type": "ErrorClassName"
}
```

---

## Testing

### Running Tests

```bash
# Offline test suite
.venv\Scripts\python -m pytest

# Quick interactive check against YouTube
.venv\Scripts\python tests\quick_test.py
```

### Supported URL Formats

| Format | Example |
|--------|---------|
| Standard | `https://www.youtube.com/watch?v=VIDEO_ID` |
| Short | `https://youtu.be/VIDEO_ID` |
| Embed | `https://www.youtube.com/embed/VIDEO_ID` |
| With params | `https://www.youtube.com/watch?v=VIDEO_ID&t=120` |
| ID only | `VIDEO_ID` |

---

## Class Diagram

```mermaid
classDiagram
    class YouTubeTranscriptFetcher {
        -List~str~ preferred_languages
        +__init__(preferred_languages: str)
        +extract_video_id(url: str) str
        +fetch_transcript(video_url, chunk_size, attempt_translation) dict
        +get_available_transcripts(video_url: str) dict
        +create_chunks(transcript_data, chunk_duration) list
        -_get_transcript_data(video_id, attempt_translation) tuple
    }

    class YouTubeMetadataFetcher {
        +extract_video_id(url: str) str
        +fetch_metadata(video_url: str) dict
    }

    class YouTubeCommentsFetcher {
        +extract_video_id(url: str) str
        +fetch_comments(video_url, max_comments, sort_by) dict
    }

    class TranscriptRequest {
        +str video_url
        +str preferred_languages
        +int chunk_size
        +bool attempt_translation
    }

    class MetadataRequest {
        +str video_url
    }

    class CommentsRequest {
        +str video_url
        +int max_comments
        +int sort_by
    }

    TranscriptRequest --> YouTubeTranscriptFetcher : uses
    MetadataRequest --> YouTubeMetadataFetcher : uses
    CommentsRequest --> YouTubeCommentsFetcher : uses
```

---

## Use Cases

```mermaid
mindmap
  root((YouTube<br/>Data<br/>Toolkit))
    Content Analysis
      NLP Processing
      Sentiment Analysis
      Keyword Extraction
    RAG Applications
      Vector Embeddings
      Semantic Search
      Q&A Systems
    Accessibility
      Text Versions
      Screen Readers
      Language Translation
    Social Analytics
      Comment Sentiment
      Engagement Metrics
      Audience Analysis
    Video Intelligence
      View/Like Ratios
      Tag Analysis
      Trend Detection
    Integration
      REST API
      Microservices
      Third-party Apps
```

---

## License

This project is provided as-is for educational and personal use.

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Acknowledgments

- [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) - Transcript extraction
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Video metadata extraction
- [youtube-comment-downloader](https://github.com/egbertbouman/youtube-comment-downloader) - Comment scraping
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [Pydantic](https://docs.pydantic.dev/) - Data validation
