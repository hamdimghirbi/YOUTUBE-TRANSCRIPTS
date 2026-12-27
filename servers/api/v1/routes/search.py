"""
Search API Routes

Endpoints for searching YouTube videos and channels.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from ..dependencies import get_search_fetcher
from ..schemas import SearchErrorResponse, SearchRequest, SearchSuccessResponse

router = APIRouter(
    prefix="/search",
    tags=["Search"],
    responses={
        500: {"description": "Internal server error"},
    },
)


@router.post(
    "/fetch",
    response_model=SearchSuccessResponse | SearchErrorResponse,
    summary="Search YouTube",
    description="Search YouTube for videos or channels, in relevance order. No API key required.",
)
def search(request: SearchRequest):
    """Search YouTube for videos or channels."""
    try:
        return get_search_fetcher().search(
            query=request.query,
            max_results=request.max_results,
            search_type=request.search_type,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        ) from e


@router.get(
    "/fetch",
    response_model=SearchSuccessResponse | SearchErrorResponse,
    summary="Search YouTube (GET)",
    description="Convenience GET endpoint for searching via query parameters.",
)
def search_get(request: Annotated[SearchRequest, Query()]):
    """Search via GET with query parameters."""
    return search(request)
