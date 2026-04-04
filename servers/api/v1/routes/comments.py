"""
Comments API Routes

Endpoints for fetching YouTube video comments.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Union

from ..schemas import (
    CommentsRequest,
    CommentsSuccessResponse,
    CommentsErrorResponse,
)
from ..dependencies import get_comments_fetcher

router = APIRouter(
    prefix="/comments",
    tags=["Comments"],
    responses={
        500: {"description": "Internal server error"},
    }
)


@router.post(
    "/fetch",
    response_model=Union[CommentsSuccessResponse, CommentsErrorResponse],
    summary="Fetch Video Comments",
    description="Fetch comments for a YouTube video. Supports sorting by popular or recent, and limiting the number of comments returned. No API key required.",
    responses={
        200: {
            "description": "Comments fetched (check 'success' field)",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "video_id": "dQw4w9WgXcQ",
                        "total_fetched": 2,
                        "sort_by": "popular",
                        "comments": [
                            {
                                "text": "This song will never get old!",
                                "author": "MusicFan",
                                "votes": "15K",
                                "time": "2 years ago",
                                "heart": True,
                                "reply": False,
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def fetch_comments(
    request: CommentsRequest,
) -> Union[CommentsSuccessResponse, CommentsErrorResponse]:
    """Fetch comments for a YouTube video."""
    try:
        fetcher = get_comments_fetcher()
        result = fetcher.fetch_comments(
            video_url=request.video_url,
            max_comments=request.max_comments,
            sort_by=request.sort_by,
        )

        if result["success"]:
            return CommentsSuccessResponse(**result)
        else:
            return CommentsErrorResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/fetch",
    response_model=Union[CommentsSuccessResponse, CommentsErrorResponse],
    summary="Fetch Video Comments (GET)",
    description="Convenience GET endpoint for fetching comments via query parameters.",
)
async def fetch_comments_get(
    video: str = Query(..., description="YouTube video URL or video ID"),
    max_comments: int = Query(default=100, ge=0, description="Max comments (0 = all)"),
    sort_by: int = Query(default=1, ge=0, le=1, description="0 = popular, 1 = recent"),
) -> Union[CommentsSuccessResponse, CommentsErrorResponse]:
    """Fetch comments via GET with query parameters."""
    try:
        fetcher = get_comments_fetcher()
        result = fetcher.fetch_comments(
            video_url=video,
            max_comments=max_comments,
            sort_by=sort_by,
        )

        if result["success"]:
            return CommentsSuccessResponse(**result)
        else:
            return CommentsErrorResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
