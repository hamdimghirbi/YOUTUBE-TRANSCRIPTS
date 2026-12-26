# API Architecture Guide: From Zero to Excellence

A comprehensive guide to building professional REST APIs using FastAPI, with practical examples from our YouTube Transcript API.

---

## Table of Contents

1. [What is an API?](#1-what-is-an-api)
2. [REST Principles](#2-rest-principles)
3. [Project Structure](#3-project-structure)
4. [HTTP Methods & Status Codes](#4-http-methods--status-codes)
5. [Request & Response Design](#5-request--response-design)
6. [Data Validation with Pydantic](#6-data-validation-with-pydantic)
7. [Routing & Endpoints](#7-routing--endpoints)
8. [Dependency Injection](#8-dependency-injection)
9. [Error Handling](#9-error-handling)
10. [Documentation (OpenAPI/Swagger)](#10-documentation-openapiswagger)
11. [Security Best Practices](#11-security-best-practices)
12. [Performance Optimization](#12-performance-optimization)
13. [Testing Your API](#13-testing-your-api)
14. [Versioning Strategy](#14-versioning-strategy)
15. [Deployment Considerations](#15-deployment-considerations)

---

## 1. What is an API?

### Definition

**API (Application Programming Interface)** is a contract that allows two software applications to communicate with each other. Think of it as a waiter in a restaurant:

```
You (Client) → Waiter (API) → Kitchen (Server/Database)
     ↑                              ↓
     └──────── Food (Response) ←────┘
```

### REST API

**REST (Representational State Transfer)** is an architectural style for designing networked applications. A REST API uses HTTP requests to perform operations on resources.

### Real Example from Our API

```python
# Client sends a request
POST /api/v1/transcripts/fetch
{
    "video_url": "https://youtube.com/watch?v=abc123"
}

# Server responds with data
{
    "success": true,
    "transcript": "Hello and welcome...",
    "metadata": {...}
}
```

---

## 2. REST Principles

### The 6 Constraints of REST

| Principle | Description | Our Implementation |
|-----------|-------------|-------------------|
| **Client-Server** | Separation of concerns | Frontend apps call our API independently |
| **Stateless** | Each request contains all info needed | No session storage; each request is independent |
| **Cacheable** | Responses can be cached | Transcripts can be cached by video ID |
| **Uniform Interface** | Consistent URL patterns | `/api/v1/transcripts/...` |
| **Layered System** | Client doesn't know if talking to end server | Can add load balancers, proxies |
| **Code on Demand** | Optional - server can send executable code | Not used in our API |

### Resource Naming Conventions

```
✅ GOOD (Nouns, Plural)
/api/v1/transcripts
/api/v1/transcripts/fetch
/api/v1/users
/api/v1/users/123/orders

❌ BAD (Verbs, Singular)
/api/v1/getTranscript
/api/v1/transcript
/api/v1/fetchUserData
```

### URL Structure Best Practices

```
https://api.example.com/v1/transcripts/fetch?video=abc123&chunk_size=60
└──────────┬──────────┘ └┬┘ └────┬────┘ └─┬─┘ └───────────┬───────────┘
         Host        Version Resource  Action    Query Parameters
```

---

## 3. Project Structure

### Recommended FastAPI Project Layout

```
servers/api/v1/
├── __init__.py          # Package init, version info
├── main.py              # Application entry point
├── config.py            # Configuration settings
├── schemas.py           # Pydantic models (request/response)
├── dependencies.py      # Dependency injection
├── routes/
│   ├── __init__.py      # Route exports
│   └── transcript.py    # Transcript endpoints
├── services/            # Business logic (optional)
│   └── transcript_service.py
├── models/              # Database models (if using DB)
│   └── transcript.py
└── utils/               # Helper functions
    └── helpers.py
```

### Why This Structure?

| Directory | Purpose | Benefit |
|-----------|---------|---------|
| `schemas.py` | Data contracts | Single source of truth for data shapes |
| `routes/` | HTTP endpoints | Separation of routing from logic |
| `dependencies.py` | Shared resources | Reusable, testable components |
| `services/` | Business logic | Keeps routes thin, logic testable |

### Our Implementation

```python
# __init__.py - Package metadata
"""
YouTube Transcript API v1
"""
__version__ = "1.0.0"
```

```python
# main.py - Application setup
from fastapi import FastAPI
from .routes import transcript_router

app = FastAPI(
    title="YouTube Transcript API",
    version=__version__,
)

app.include_router(transcript_router, prefix="/api/v1")
```

---

## 4. HTTP Methods & Status Codes

### HTTP Methods (CRUD Operations)

| Method | Purpose | Idempotent? | Example |
|--------|---------|-------------|---------|
| **GET** | Read/Retrieve | Yes | `GET /transcripts?video=abc` |
| **POST** | Create | No | `POST /transcripts/fetch` |
| **PUT** | Update (full) | Yes | `PUT /users/123` |
| **PATCH** | Update (partial) | No | `PATCH /users/123` |
| **DELETE** | Remove | Yes | `DELETE /users/123` |

**Idempotent**: Making the same request multiple times has the same effect as making it once.

### When to Use GET vs POST

```python
# GET - When retrieving data, parameters in URL
# Good for: Bookmarkable, Cacheable, Simple queries
@router.get("/fetch")
async def fetch_transcript_get(
    video: str,           # Query parameter
    chunk_size: int = 0   # Optional with default
):
    ...

# POST - When sending data in body
# Good for: Complex data, Sensitive info, Large payloads
@router.post("/fetch")
async def fetch_transcript(
    request: TranscriptRequest  # Request body
):
    ...
```

### HTTP Status Codes

```python
# Success Codes (2xx)
200 OK              # Request succeeded
201 Created         # Resource created (POST)
204 No Content      # Success, no body (DELETE)

# Client Error Codes (4xx)
400 Bad Request     # Invalid syntax
401 Unauthorized    # Authentication required
403 Forbidden       # No permission
404 Not Found       # Resource doesn't exist
422 Unprocessable   # Validation error

# Server Error Codes (5xx)
500 Internal Error  # Server crashed
502 Bad Gateway     # Upstream server error
503 Service Unavailable  # Server overloaded
```

### Our Implementation

```python
from fastapi import status

@router.post(
    "/fetch",
    status_code=status.HTTP_200_OK,  # Explicit status code
)
async def fetch_transcript(request: TranscriptRequest):
    # Returns 200 on success
    # FastAPI auto-returns 422 on validation error
    ...
```

---

## 5. Request & Response Design

### Request Design Principles

1. **Be explicit about required vs optional fields**
2. **Provide sensible defaults**
3. **Validate early, fail fast**
4. **Use clear field names**

```python
class TranscriptRequest(BaseModel):
    # Required - no default value
    video_url: str = Field(
        ...,  # ... means required
        description="YouTube video URL or video ID",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]
    )

    # Optional with defaults
    preferred_languages: str = Field(
        default="en,fr,es,de,pt",
        description="Comma-separated language codes"
    )

    chunk_size: int = Field(
        default=0,
        ge=0,  # Greater than or equal to 0
        description="Chunk duration in seconds (0 = no chunking)"
    )
```

### Response Design Principles

1. **Consistent structure across all endpoints**
2. **Include success/error indicator**
3. **Provide metadata for context**
4. **Use proper nesting for related data**

```python
# Consistent Response Pattern
{
    "success": true,           # Always present
    "data": {...},             # Main payload
    "metadata": {...},         # Context info
    "error": null              # null on success
}

# Or for our API:
{
    "success": true,
    "transcript": "...",       # Main data
    "metadata": {
        "video_id": "abc123",
        "language": "en",
        "duration_seconds": 213.5
    },
    "chunks": [...]            # Optional based on request
}
```

### Response Models

```python
class TranscriptSuccessResponse(BaseModel):
    """Always document your models"""

    success: bool = Field(default=True)
    transcript: str = Field(description="Full transcript text")
    metadata: TranscriptMetadata
    chunks: Optional[List[str]] = None  # Only if chunking requested


class TranscriptErrorResponse(BaseModel):
    success: bool = Field(default=False)
    error: str = Field(description="Error message")
    error_type: str = Field(description="Error category")
    video_id: Optional[str] = None
```

---

## 6. Data Validation with Pydantic

### Why Pydantic?

- **Automatic validation**: Invalid data is rejected before hitting your code
- **Type coercion**: Converts `"123"` to `123` automatically
- **Clear error messages**: Tells users exactly what's wrong
- **Documentation**: Generates OpenAPI schemas automatically

### Validation Techniques

```python
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List

class TranscriptRequest(BaseModel):
    # 1. Type validation (automatic)
    video_url: str          # Must be string
    chunk_size: int         # Must be integer

    # 2. Constraints with Field
    chunk_size: int = Field(
        default=0,
        ge=0,              # >= 0
        le=3600,           # <= 3600
        description="Duration in seconds"
    )

    # 3. Custom validators
    @field_validator('video_url')
    @classmethod
    def validate_video_url(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('video_url cannot be empty')
        return v.strip()

    @field_validator('preferred_languages')
    @classmethod
    def validate_languages(cls, v: str) -> str:
        # Ensure valid format
        languages = [lang.strip() for lang in v.split(',')]
        if not all(len(lang) == 2 for lang in languages):
            raise ValueError('Language codes must be 2 characters')
        return ','.join(languages)
```

### Field Constraints Reference

```python
from pydantic import Field

# Numeric constraints
age: int = Field(ge=0, le=150)           # 0 <= age <= 150
price: float = Field(gt=0)                # price > 0
quantity: int = Field(multiple_of=5)      # Must be 5, 10, 15...

# String constraints
name: str = Field(min_length=1, max_length=100)
email: str = Field(pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')

# List constraints
tags: List[str] = Field(min_length=1, max_length=10)
```

### Validation Error Response

When validation fails, FastAPI returns:

```json
{
    "detail": [
        {
            "type": "value_error",
            "loc": ["body", "video_url"],
            "msg": "video_url cannot be empty",
            "input": ""
        }
    ]
}
```

---

## 7. Routing & Endpoints

### Router Organization

```python
# routes/__init__.py
from .transcript import router as transcript_router
from .users import router as users_router

__all__ = ["transcript_router", "users_router"]
```

```python
# routes/transcript.py
from fastapi import APIRouter

router = APIRouter(
    prefix="/transcripts",     # All routes start with /transcripts
    tags=["Transcripts"],      # Groups in docs
    responses={                # Default responses for all routes
        500: {"description": "Internal server error"},
    }
)

@router.post("/fetch")         # Full path: /api/v1/transcripts/fetch
async def fetch_transcript(...):
    ...

@router.get("/fetch")          # Same path, different method = different endpoint
async def fetch_transcript_get(...):
    ...
```

```python
# main.py
from .routes import transcript_router

app.include_router(
    transcript_router,
    prefix="/api/v1",          # Adds version prefix
)
```

### Path vs Query Parameters

```python
# Path parameters - for resource identification
@router.get("/users/{user_id}")
async def get_user(user_id: int):  # /users/123
    ...

# Query parameters - for filtering/options
@router.get("/users")
async def list_users(
    page: int = 1,              # /users?page=2&limit=20
    limit: int = 10,
    status: str = "active"
):
    ...

# Combined
@router.get("/users/{user_id}/orders")
async def get_user_orders(
    user_id: int,               # Path param
    status: str = "all"         # Query param
):  # /users/123/orders?status=pending
    ...
```

### Request Body vs Query Parameters

```python
# Query params - Simple data, GET requests
# - Visible in URL, cacheable, bookmarkable
# - Limited size (~2000 chars)
@router.get("/fetch")
async def fetch_get(video: str, chunk_size: int = 0):
    ...

# Request body - Complex data, POST requests
# - Hidden from URL, not cached
# - Unlimited size, supports nested objects
@router.post("/fetch")
async def fetch_post(request: TranscriptRequest):
    ...
```

---

## 8. Dependency Injection

### What is Dependency Injection?

Instead of creating objects inside functions, you "inject" them from outside. This makes code:
- **Testable**: Easy to mock dependencies
- **Reusable**: Same dependency across routes
- **Configurable**: Change behavior without changing routes

### Basic Dependency

```python
# dependencies.py
from functools import lru_cache
from youtube_transcript_fetcher import YouTubeTranscriptFetcher

@lru_cache()  # Cache the instance (singleton pattern)
def get_default_fetcher() -> YouTubeTranscriptFetcher:
    """Create a cached fetcher instance."""
    return YouTubeTranscriptFetcher(preferred_languages="en,fr,es,de,pt")

def get_fetcher(preferred_languages: str = "en,fr,es,de,pt") -> YouTubeTranscriptFetcher:
    """Create a fetcher with custom languages."""
    return YouTubeTranscriptFetcher(preferred_languages=preferred_languages)
```

### Using Dependencies in Routes

```python
from fastapi import Depends
from ..dependencies import get_fetcher, get_default_fetcher

# Method 1: Call function directly (simple cases)
@router.post("/fetch")
async def fetch_transcript(request: TranscriptRequest):
    fetcher = get_fetcher(request.preferred_languages)
    return fetcher.fetch_transcript(...)

# Method 2: Use Depends() for injection
@router.get("/list")
async def list_transcripts(
    fetcher: YouTubeTranscriptFetcher = Depends(get_default_fetcher)
):
    return fetcher.get_available_transcripts(...)
```

### Advanced: Database Session Dependency

```python
# Common pattern for database connections
from sqlalchemy.orm import Session

def get_db():
    """Yield database session, ensure cleanup."""
    db = SessionLocal()
    try:
        yield db  # Provide the session
    finally:
        db.close()  # Always cleanup

@router.get("/users")
async def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

### Advanced: Authentication Dependency

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials
    user = verify_token(token)  # Your verification logic
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return user

# Protected route
@router.get("/profile")
async def get_profile(user: User = Depends(get_current_user)):
    return {"username": user.username}
```

---

## 9. Error Handling

### Error Handling Philosophy

1. **Be specific**: Different errors need different handling
2. **Be helpful**: Tell users how to fix the problem
3. **Be consistent**: Same error format everywhere
4. **Be secure**: Don't leak internal details

### Structured Error Responses

```python
# Our error response model
class TranscriptErrorResponse(BaseModel):
    success: bool = False
    error: str = Field(description="Human-readable error message")
    error_type: str = Field(description="Error category for programmatic handling")
    video_id: Optional[str] = None  # Include context when available
```

### Handling Different Error Types

```python
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound

def fetch_transcript(self, video_url: str, ...) -> Dict:
    try:
        # Main logic
        video_id = self.extract_video_id(video_url)
        transcript_data = self._get_transcript_data(video_id)
        return {"success": True, "transcript": transcript_data}

    except TranscriptsDisabled:
        # Specific, known error
        return {
            "success": False,
            "error": "Transcripts are disabled for this video",
            "error_type": "TranscriptsDisabled",
            "video_id": video_id if 'video_id' in locals() else None,
        }

    except NoTranscriptFound:
        return {
            "success": False,
            "error": f"No transcripts found in preferred languages",
            "error_type": "NoTranscriptFound",
            "video_id": video_id if 'video_id' in locals() else None,
        }

    except ValueError as e:
        # Validation error (e.g., invalid URL)
        return {
            "success": False,
            "error": str(e),
            "error_type": "ValueError",
        }

    except Exception as e:
        # Unexpected error - log it, return generic message
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return {
            "success": False,
            "error": "An unexpected error occurred",
            "error_type": "InternalError",
        }
```

### HTTPException for Route-Level Errors

```python
from fastapi import HTTPException, status

@router.post("/fetch")
async def fetch_transcript(request: TranscriptRequest):
    try:
        fetcher = get_fetcher(request.preferred_languages)
        result = fetcher.fetch_transcript(...)
        return result

    except Exception as e:
        # This triggers a 500 response
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
```

### Global Exception Handler

```python
# main.py
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all for unhandled exceptions."""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "An internal server error occurred",
            "error_type": "InternalServerError"
        }
    )

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors."""
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "error": str(exc),
            "error_type": "ValidationError"
        }
    )
```

---

## 10. Documentation (OpenAPI/Swagger)

### Why Documentation Matters

- **Self-documenting**: Code changes = docs update automatically
- **Interactive testing**: Try endpoints directly in browser
- **Client generation**: Auto-generate SDKs for any language
- **Onboarding**: New developers understand API quickly

### FastAPI Auto-Documentation

FastAPI generates OpenAPI docs automatically from your code:

```python
app = FastAPI(
    title="YouTube Transcript API",
    description="""
## Overview
A powerful REST API for fetching YouTube video transcripts.

## Features
- Multi-language support
- Automatic translation
- Time-based chunking
    """,
    version="1.0.0",
    docs_url="/docs",        # Swagger UI
    redoc_url="/redoc",      # ReDoc
    openapi_url="/openapi.json"  # Raw schema
)
```

### Documenting Endpoints

```python
@router.post(
    "/fetch",
    response_model=Union[TranscriptSuccessResponse, TranscriptErrorResponse],
    summary="Fetch YouTube transcript",  # Short title
    description="""
Fetch the transcript for a YouTube video with intelligent language fallback.

## Features:
- **Multi-language support**: Specify preferred languages
- **Automatic fallback**: Tries multiple transcript sources
- **Chunking**: Split transcript for processing

## Example:
```python
response = requests.post(url, json={"video_url": "..."})
```
    """,
    responses={
        200: {
            "description": "Transcript fetched successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful fetch",
                            "value": {
                                "success": True,
                                "transcript": "Hello..."
                            }
                        },
                        "error": {
                            "summary": "Video has no transcripts",
                            "value": {
                                "success": False,
                                "error": "No transcripts found"
                            }
                        }
                    }
                }
            }
        }
    }
)
async def fetch_transcript(request: TranscriptRequest):
    """
    Fetch a YouTube video transcript.

    This docstring appears in the docs too!
    """
    ...
```

### Documenting Models

```python
class TranscriptRequest(BaseModel):
    """Request model for fetching a transcript."""  # Model description

    video_url: str = Field(
        ...,
        description="YouTube video URL or video ID",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"]
    )

    chunk_size: int = Field(
        default=0,
        ge=0,
        description="Duration in seconds for chunking. 0 means no chunking.",
        examples=[0, 60, 120]
    )

    # Add example for the whole model
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "preferred_languages": "en,fr",
                    "chunk_size": 60
                }
            ]
        }
    }
```

### Custom OpenAPI Schema

```python
def custom_openapi():
    """Add custom metadata to OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Add tag descriptions (groups endpoints in docs)
    openapi_schema["tags"] = [
        {
            "name": "Transcripts",
            "description": "Operations for fetching YouTube transcripts"
        },
        {
            "name": "Health",
            "description": "API health monitoring"
        }
    ]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
```

---

## 11. Security Best Practices

### CORS (Cross-Origin Resource Sharing)

```python
from fastapi.middleware.cors import CORSMiddleware

# Development - Allow all (NOT for production!)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Production - Restrict to known origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://app.yourdomain.com"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)
```

### Input Validation Security

```python
# Always validate and sanitize input
@field_validator('video_url')
@classmethod
def validate_video_url(cls, v: str) -> str:
    v = v.strip()

    # Prevent injection attacks
    if any(char in v for char in ['<', '>', '"', "'"]):
        raise ValueError('Invalid characters in URL')

    # Validate URL format
    if not re.match(r'^(https?://|[a-zA-Z0-9_-]{11}$)', v):
        raise ValueError('Invalid URL format')

    return v
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@router.post("/fetch")
@limiter.limit("10/minute")  # 10 requests per minute per IP
async def fetch_transcript(request: Request, body: TranscriptRequest):
    ...
```

### Authentication Patterns

```python
# API Key authentication
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Depends(api_key_header)):
    if api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key

@router.post("/fetch")
async def fetch_transcript(
    request: TranscriptRequest,
    api_key: str = Depends(verify_api_key)  # Protected
):
    ...
```

### Security Checklist

- [ ] Validate all input (never trust user data)
- [ ] Use HTTPS in production
- [ ] Implement rate limiting
- [ ] Add authentication for sensitive endpoints
- [ ] Configure CORS properly
- [ ] Don't expose internal error details
- [ ] Log security events
- [ ] Keep dependencies updated

---

## 12. Performance Optimization

### Async/Await

FastAPI is async by default. Use `async def` for I/O-bound operations:

```python
# Async - Good for I/O (network, database, file)
@router.post("/fetch")
async def fetch_transcript(request: TranscriptRequest):
    result = await some_async_operation()  # Non-blocking
    return result

# Sync - OK for CPU-bound operations
@router.get("/calculate")
def calculate_something():
    result = heavy_computation()  # Blocking but CPU-bound
    return result
```

### Caching with LRU Cache

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_fetcher(languages: str) -> YouTubeTranscriptFetcher:
    """Cache fetcher instances by language config."""
    return YouTubeTranscriptFetcher(preferred_languages=languages)
```

### Response Caching with Redis

```python
import redis
import json

redis_client = redis.Redis(host='localhost', port=6379)

@router.post("/fetch")
async def fetch_transcript(request: TranscriptRequest):
    # Check cache
    cache_key = f"transcript:{request.video_url}"
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    # Fetch and cache
    result = fetcher.fetch_transcript(request.video_url)
    redis_client.setex(cache_key, 3600, json.dumps(result))  # 1 hour
    return result
```

### Connection Pooling

```python
# For database connections
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,          # Maintain 5 connections
    max_overflow=10,      # Allow 10 more under load
    pool_timeout=30,      # Wait 30s for connection
    pool_recycle=1800     # Recycle connections every 30min
)
```

### Background Tasks

```python
from fastapi import BackgroundTasks

def log_request(video_url: str, success: bool):
    """Run after response is sent."""
    logger.info(f"Fetched {video_url}: {success}")

@router.post("/fetch")
async def fetch_transcript(
    request: TranscriptRequest,
    background_tasks: BackgroundTasks
):
    result = fetcher.fetch_transcript(request.video_url)

    # This runs AFTER response is sent
    background_tasks.add_task(log_request, request.video_url, result["success"])

    return result
```

---

## 13. Testing Your API

### Testing Pyramid

```
         /\
        /  \
       / E2E \        Few end-to-end tests
      /------\
     / Integr \       More integration tests
    /----------\
   / Unit Tests \     Many unit tests
  /--------------\
```

### Unit Tests

```python
# test_schemas.py
import pytest
from pydantic import ValidationError
from schemas import TranscriptRequest

def test_valid_request():
    request = TranscriptRequest(
        video_url="https://youtube.com/watch?v=abc123",
        chunk_size=60
    )
    assert request.video_url == "https://youtube.com/watch?v=abc123"
    assert request.chunk_size == 60

def test_empty_url_fails():
    with pytest.raises(ValidationError):
        TranscriptRequest(video_url="")

def test_negative_chunk_size_fails():
    with pytest.raises(ValidationError):
        TranscriptRequest(
            video_url="abc123",
            chunk_size=-1
        )
```

### Integration Tests with TestClient

```python
# test_routes.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_fetch_transcript_success():
    response = client.post(
        "/api/v1/transcripts/fetch",
        json={
            "video_url": "dQw4w9WgXcQ",  # Use a known video
            "chunk_size": 60
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "transcript" in data

def test_fetch_invalid_video():
    response = client.post(
        "/api/v1/transcripts/fetch",
        json={"video_url": "invalid"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == False
    assert "error" in data

def test_fetch_get_endpoint():
    response = client.get(
        "/api/v1/transcripts/fetch",
        params={"video": "dQw4w9WgXcQ", "chunk_size": 60}
    )
    assert response.status_code == 200
```

### Async Tests

```python
# test_async.py
import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_async_fetch():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/transcripts/fetch",
            json={"video_url": "dQw4w9WgXcQ"}
        )
        assert response.status_code == 200
```

### Mocking Dependencies

```python
from unittest.mock import Mock, patch

def test_fetch_with_mock():
    mock_fetcher = Mock()
    mock_fetcher.fetch_transcript.return_value = {
        "success": True,
        "transcript": "Mocked transcript"
    }

    with patch('routes.transcript.get_fetcher', return_value=mock_fetcher):
        response = client.post(
            "/api/v1/transcripts/fetch",
            json={"video_url": "any_video"}
        )
        assert response.json()["transcript"] == "Mocked transcript"
```

---

## 14. Versioning Strategy

### Why Version?

- **Backward compatibility**: Old clients keep working
- **Safe evolution**: Add features without breaking changes
- **Deprecation path**: Give clients time to migrate

### URL Path Versioning (Recommended)

```python
# Our approach - version in URL
app.include_router(transcript_router, prefix="/api/v1")
# Future: app.include_router(transcript_router_v2, prefix="/api/v2")
```

```
/api/v1/transcripts/fetch  → Version 1
/api/v2/transcripts/fetch  → Version 2 (future)
```

### Project Structure for Multiple Versions

```
servers/api/
├── v1/
│   ├── main.py
│   ├── routes/
│   └── schemas.py
├── v2/
│   ├── main.py
│   ├── routes/
│   └── schemas.py
└── app.py  # Combines both
```

```python
# app.py
from fastapi import FastAPI
from v1.main import app as v1_app
from v2.main import app as v2_app

app = FastAPI()
app.mount("/api/v1", v1_app)
app.mount("/api/v2", v2_app)
```

### Breaking vs Non-Breaking Changes

```python
# Non-breaking (OK in same version):
# - Adding new optional fields
# - Adding new endpoints
# - Adding new response fields

# Breaking (requires new version):
# - Removing fields
# - Changing field types
# - Renaming fields
# - Changing required/optional status
# - Changing endpoint paths
```

### Deprecation Headers

```python
from fastapi import Response

@router.post("/old-endpoint")
async def old_endpoint(response: Response):
    response.headers["Deprecation"] = "true"
    response.headers["Sunset"] = "Sat, 01 Jan 2025 00:00:00 GMT"
    response.headers["Link"] = '</api/v2/new-endpoint>; rel="successor-version"'
    return {"message": "This endpoint is deprecated"}
```

---

## 15. Deployment Considerations

### Development vs Production

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    environment: str = "development"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1

    # Production overrides via environment variables
    class Config:
        env_file = ".env"

settings = Settings()
```

### Running with Uvicorn

```bash
# Development
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# Production
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Running with Gunicorn (Production)

```bash
# Install
pip install gunicorn

# Run with multiple workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run with production settings
CMD ["uvicorn", "servers.api.v1.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
    restart: unless-stopped
```

### Production Checklist

- [ ] Disable debug mode
- [ ] Configure proper CORS origins
- [ ] Set up HTTPS (use reverse proxy like Nginx)
- [ ] Add health check endpoint
- [ ] Configure logging
- [ ] Set up monitoring (Prometheus, etc.)
- [ ] Implement rate limiting
- [ ] Use environment variables for secrets
- [ ] Set up CI/CD pipeline
- [ ] Configure auto-scaling (if cloud)

---

## Quick Reference Card

### Essential Patterns

```python
# 1. Basic endpoint
@router.get("/items/{item_id}")
async def get_item(item_id: int):
    return {"item_id": item_id}

# 2. With request body
@router.post("/items")
async def create_item(item: ItemRequest):
    return item

# 3. With query params
@router.get("/items")
async def list_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}

# 4. With dependency
@router.get("/protected")
async def protected(user: User = Depends(get_current_user)):
    return {"user": user.name}

# 5. With response model
@router.post("/items", response_model=ItemResponse)
async def create_item(item: ItemRequest):
    return ItemResponse(**item.dict())
```

### Common Status Codes

| Code | When to Use |
|------|-------------|
| 200 | Success (GET, PUT, PATCH) |
| 201 | Created (POST) |
| 204 | No Content (DELETE) |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Server Error |

### Project Structure

```
api/v1/
├── main.py          # App setup
├── schemas.py       # Pydantic models
├── dependencies.py  # DI providers
├── routes/          # Endpoints
└── services/        # Business logic
```

---

## Next Steps

1. **Practice**: Build a simple CRUD API (users, posts, etc.)
2. **Add Database**: Learn SQLAlchemy with FastAPI
3. **Add Auth**: Implement JWT authentication
4. **Deploy**: Put your API on a cloud platform
5. **Monitor**: Add logging and metrics

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [HTTP Status Codes](https://httpstatuses.com/)
- [REST API Design Best Practices](https://restfulapi.net/)
