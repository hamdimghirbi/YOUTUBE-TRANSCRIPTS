"""
Metadata API Routes

Endpoints for fetching YouTube video metadata (title, views, tags, etc.).
"""

from fastapi import APIRouter, HTTPException, Query, status

from ..dependencies import get_metadata_fetcher
from ..schemas import (
    MetadataErrorResponse,
    MetadataRequest,
    MetadataSuccessResponse,
)

router = APIRouter(
    prefix="/metadata",
    tags=["Metadata"],
    responses={
        500: {"description": "Internal server error"},
    }
)


@router.post(
    "/fetch",
    response_model=MetadataSuccessResponse | MetadataErrorResponse,
    summary="Fetch Video Metadata",
    description="Fetch comprehensive metadata for a YouTube video including title, description, views, likes, tags, and more. No API key required.",
    responses={
        200: {
            "description": "Metadata fetched (check 'success' field)",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "metadata": {
                            "video_id": "dQw4w9WgXcQ",
                            "title": "Rick Astley - Never Gonna Give You Up",
                            "channel": "Rick Astley",
                            "duration": 212,
                            "view_count": 1500000000,
                            "like_count": 15000000,
                            "tags": ["rick astley", "never gonna give you up"],
                        }
                    }
                }
            }
        }
    }
)
def fetch_metadata(
    request: MetadataRequest,
) -> MetadataSuccessResponse | MetadataErrorResponse:
    """Fetch full metadata for a YouTube video."""
    try:
        fetcher = get_metadata_fetcher()
        result = fetcher.fetch_metadata(request.video_url)

        if result["success"]:
            return MetadataSuccessResponse(**result)
        else:
            return MetadataErrorResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.get(
    "/fetch",
    response_model=MetadataSuccessResponse | MetadataErrorResponse,
    summary="Fetch Video Metadata (GET)",
    description="Convenience GET endpoint for fetching video metadata via query parameters.",
)
def fetch_metadata_get(
    video: str = Query(..., description="YouTube video URL or video ID"),
) -> MetadataSuccessResponse | MetadataErrorResponse:
    """Fetch metadata via GET with query parameters."""
    try:
        fetcher = get_metadata_fetcher()
        result = fetcher.fetch_metadata(video)

        if result["success"]:
            return MetadataSuccessResponse(**result)
        else:
            return MetadataErrorResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        ) from e
