"""
YouTube Search Fetcher - Standalone Logic Module
Searches YouTube for videos or channels using yt-dlp.
No API key required.
"""

from urllib.parse import quote_plus

from yt_dlp import YoutubeDL


class YouTubeSearchFetcher:
    """Searches YouTube for videos or channels. No API key required."""

    MAX_RESULTS = 200

    _YDL_OPTS = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": True,
    }

    # YouTube's own "Type: Channel" search filter
    _CHANNEL_FILTER = "EgIQAg%3D%3D"

    def search(self, query: str, max_results: int = 10, search_type: str = "video") -> dict:
        """
        Search YouTube, in YouTube's relevance order.

        Args:
            query: Search terms
            max_results: Number of results (1-200)
            search_type: "video" or "channel"

        Returns:
            Dictionary with success status and results list
        """
        try:
            query = query.strip()
            if not query:
                raise ValueError("query cannot be empty")
            if not 1 <= max_results <= self.MAX_RESULTS:
                raise ValueError(f"max_results must be between 1 and {self.MAX_RESULTS}")

            # Ask for a few extra: YouTube mixes promo entries in with the results
            limit = max_results + 5
            if search_type == "video":
                url = f"ytsearch{limit}:{query}"
                to_result = self._video_result
            elif search_type == "channel":
                url = (
                    "https://www.youtube.com/results"
                    f"?search_query={quote_plus(query)}&sp={self._CHANNEL_FILTER}"
                )
                to_result = self._channel_result
            else:
                raise ValueError("search_type must be 'video' or 'channel'")

            with YoutubeDL({**self._YDL_OPTS, "playlistend": limit}) as ydl:
                info = ydl.extract_info(url, download=False)

            results = [to_result(entry) for entry in info.get("entries") or [] if entry and entry.get("id")]
            results = results[:max_results]
            return {
                "success": True,
                "query": query,
                "search_type": search_type,
                "total_fetched": len(results),
                "results": results,
            }

        except ValueError as e:
            return {"success": False, "error": str(e), "error_type": "ValueError"}
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to search: {str(e)}",
                "error_type": type(e).__name__,
            }

    @staticmethod
    def _video_result(entry: dict) -> dict:
        return {
            "video_id": entry.get("id"),
            "title": entry.get("title"),
            "url": f"https://www.youtube.com/watch?v={entry.get('id')}",
            "channel": entry.get("channel"),
            "channel_id": entry.get("channel_id"),
            "channel_url": entry.get("channel_url"),
            "view_count": entry.get("view_count"),
            "duration": entry.get("duration"),
            "description": entry.get("description"),
            "live_status": entry.get("live_status"),
        }

    @staticmethod
    def _channel_result(entry: dict) -> dict:
        return {
            "channel_id": entry.get("channel_id") or entry.get("id"),
            "channel": entry.get("title"),
            "handle": entry.get("uploader_id"),
            "url": entry.get("uploader_url") or entry.get("channel_url"),
            "subscriber_count": entry.get("channel_follower_count"),
            "description": entry.get("description"),
        }
