"""
YouTube Metadata Fetcher - Standalone Logic Module
Fetches video metadata (title, description, views, likes, tags, etc.)
using yt-dlp without downloading the actual video.
"""

import re
from typing import Dict, Optional
from yt_dlp import YoutubeDL


class YouTubeMetadataFetcher:
    """
    Fetches comprehensive metadata for YouTube videos using yt-dlp.
    No API key required.
    """

    # Shared yt-dlp options: extract info only, no download
    _YDL_OPTS = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": False,
        # yt-dlp needs a JS runtime for YouTube and only enables deno by default
        "js_runtimes": {"deno": {}, "node": {}},
    }

    def extract_video_id(self, url: str) -> str:
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11})',
            r'^([0-9A-Za-z_-]{11})$',
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        raise ValueError(f"Could not extract video ID from: {url}")

    def fetch_metadata(self, video_url: str) -> Dict:
        """
        Fetch full metadata for a YouTube video.

        Args:
            video_url: YouTube URL or video ID

        Returns:
            Dictionary with success status and metadata fields
        """
        try:
            video_id = self.extract_video_id(video_url)
            url = f"https://www.youtube.com/watch?v={video_id}"

            with YoutubeDL(self._YDL_OPTS) as ydl:
                info = ydl.extract_info(url, download=False)

            metadata = {
                "video_id": video_id,
                "title": info.get("title"),
                "description": info.get("description"),
                "channel": info.get("channel"),
                "channel_id": info.get("channel_id"),
                "channel_url": info.get("channel_url"),
                "upload_date": info.get("upload_date"),
                "duration": info.get("duration"),
                "view_count": info.get("view_count"),
                "like_count": info.get("like_count"),
                "comment_count": info.get("comment_count"),
                "tags": info.get("tags") or [],
                "categories": info.get("categories") or [],
                "thumbnail": info.get("thumbnail"),
                "language": info.get("language"),
                "age_limit": info.get("age_limit"),
                "live_status": info.get("live_status"),
                "availability": info.get("availability"),
                "webpage_url": info.get("webpage_url"),
            }

            return {
                "success": True,
                "metadata": metadata,
            }

        except ValueError as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": "ValueError",
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to fetch metadata: {str(e)}",
                "error_type": type(e).__name__,
            }


# Convenience function
def get_youtube_metadata(video_url: str) -> Dict:
    """Quick function to fetch YouTube video metadata."""
    return YouTubeMetadataFetcher().fetch_metadata(video_url)


if __name__ == "__main__":
    print("YouTube Metadata Fetcher - Logic Module")
    print("This module is meant to be imported, not run directly.")
