"""
YouTube Comments Fetcher - Standalone Logic Module
Fetches video comments using youtube-comment-downloader.
No API key required.
"""

import re
from typing import Dict, List, Optional
from youtube_comment_downloader import YoutubeCommentDownloader


class YouTubeCommentsFetcher:
    """
    Fetches comments for YouTube videos using youtube-comment-downloader.
    No API key required. Scrapes comments directly.
    """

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

    def fetch_comments(
        self,
        video_url: str,
        max_comments: int = 100,
        sort_by: int = 1,
    ) -> Dict:
        """
        Fetch comments for a YouTube video.

        Args:
            video_url: YouTube URL or video ID
            max_comments: Maximum number of comments to fetch (0 = all)
            sort_by: 0 = popular (top comments), 1 = recent (newest first)

        Returns:
            Dictionary with success status and comments list
        """
        try:
            video_id = self.extract_video_id(video_url)

            downloader = YoutubeCommentDownloader()
            generator = downloader.get_comments_from_url(
                f"https://www.youtube.com/watch?v={video_id}",
                sort_by=sort_by,
            )

            comments: List[Dict] = []
            for comment in generator:
                comments.append({
                    "id": comment.get("cid"),
                    "text": comment.get("text"),
                    "author": comment.get("author"),
                    "channel": comment.get("channel"),
                    "votes": comment.get("votes", "0"),
                    "time": comment.get("time"),
                    "heart": comment.get("heart", False),
                    "reply": comment.get("reply", False),
                    "time_parsed": comment.get("time_parsed"),
                })

                if max_comments > 0 and len(comments) >= max_comments:
                    break

            return {
                "success": True,
                "video_id": video_id,
                "total_fetched": len(comments),
                "sort_by": "popular" if sort_by == 0 else "recent",
                "comments": comments,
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
                "error": f"Failed to fetch comments: {str(e)}",
                "error_type": type(e).__name__,
            }


# Convenience function
def get_youtube_comments(
    video_url: str,
    max_comments: int = 100,
    sort_by: int = 1,
) -> Dict:
    """Quick function to fetch YouTube video comments."""
    return YouTubeCommentsFetcher().fetch_comments(video_url, max_comments, sort_by)


if __name__ == "__main__":
    print("YouTube Comments Fetcher - Logic Module")
    print("This module is meant to be imported, not run directly.")
