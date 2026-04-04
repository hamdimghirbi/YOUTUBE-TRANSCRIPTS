"""
YouTube Transcript Fetcher - Standalone Logic Module
This module contains the core logic for fetching YouTube transcripts
with multi-language support and can be tested independently.
"""

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
import re
from typing import List, Dict, Tuple, Optional


class YouTubeTranscriptFetcher:
    """
    Handles fetching YouTube transcripts with multi-language support,
    automatic fallback, and translation capabilities.
    """
    
    def __init__(self, preferred_languages: str = "en,fr,es,de,pt"):
        """
        Initialize the fetcher.
        
        Args:
            preferred_languages: Comma-separated language codes in order of preference
        """
        self.preferred_languages = [lang.strip() for lang in preferred_languages.split(',')]
    
    def extract_video_id(self, url: str) -> str:
        """
        Extract video ID from various YouTube URL formats.
        
        Args:
            url: YouTube URL or video ID
            
        Returns:
            Video ID as string
            
        Raises:
            ValueError: If video ID cannot be extracted
        """
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',  # Standard and short URLs
            r'(?:embed\/)([0-9A-Za-z_-]{11})',   # Embed URLs
            r'^([0-9A-Za-z_-]{11})$'             # Direct video ID
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError(f"Could not extract video ID from: {url}")
    
    def fetch_transcript(
        self, 
        video_url: str, 
        chunk_size: int = 60,
        attempt_translation: bool = True
    ) -> Dict:
        """
        Fetch transcript with intelligent language fallback.
        
        Args:
            video_url: YouTube video URL or ID
            chunk_size: Duration in seconds for chunking (0 = no chunking)
            attempt_translation: Whether to attempt translation to English
            
        Returns:
            Dictionary containing:
                - success: bool
                - transcript: str (full transcript text)
                - chunks: List[str] (if chunk_size > 0)
                - metadata: Dict with video info
                - error: str (if failed)
        """
        try:
            # Extract video ID
            video_id = self.extract_video_id(video_url)
            
            # Fetch transcript data
            transcript_data, language_used, is_auto_generated = self._get_transcript_data(
                video_id, 
                attempt_translation
            )
            
            # Combine transcript entries into full text
            # Note: youtube-transcript-api v1.0.0+ returns FetchedTranscriptSnippet objects
            # with attributes (.text, .start, .duration) instead of dict-style access
            transcript_text = " ".join([entry.text for entry in transcript_data])
            
            # Create metadata
            metadata = {
                "video_id": video_id,
                "video_url": f"https://youtube.com/watch?v={video_id}",
                "language": language_used,
                "is_auto_generated": is_auto_generated,
                "total_entries": len(transcript_data),
                "duration_seconds": transcript_data[-1].start + transcript_data[-1].duration if transcript_data else 0,
            }
            
            # Create response
            result = {
                "success": True,
                "transcript": transcript_text,
                "metadata": metadata,
            }
            
            # Create chunks if requested
            if chunk_size > 0:
                chunks = self.create_chunks(transcript_data, chunk_size)
                result["chunks"] = chunks
                result["metadata"]["chunk_size"] = chunk_size
                result["metadata"]["num_chunks"] = len(chunks)
            
            return result
            
        except TranscriptsDisabled as e:
            return {
                "success": False,
                "error": f"Transcripts are disabled for this video",
                "error_type": "TranscriptsDisabled",
                "video_id": video_id if 'video_id' in locals() else None,
            }
            
        except NoTranscriptFound as e:
            return {
                "success": False,
                "error": f"No transcripts found in any of the preferred languages: {self.preferred_languages}",
                "error_type": "NoTranscriptFound",
                "video_id": video_id if 'video_id' in locals() else None,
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
                "error": f"Unexpected error: {str(e)}",
                "error_type": type(e).__name__,
            }
    
    def _get_transcript_data(
        self,
        video_id: str,
        attempt_translation: bool
    ) -> Tuple[List[Dict], str, bool]:
        """
        Internal method to get transcript data with language fallback.

        Returns:
            Tuple of (transcript_data, language_used, is_auto_generated)
        """
        # New API (v1.0.0+): use instance method list() instead of class method list_transcripts()
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)

        # Strategy 1: Try manual transcripts in preferred languages
        for lang in self.preferred_languages:
            try:
                transcript = transcript_list.find_transcript([lang])
                return (
                    transcript.fetch(),
                    lang,
                    transcript.is_generated
                )
            except NoTranscriptFound:
                continue

        # Strategy 2: Try auto-generated transcripts in preferred languages
        for lang in self.preferred_languages:
            try:
                transcript = transcript_list.find_generated_transcript([lang])
                return (
                    transcript.fetch(),
                    lang,
                    True
                )
            except NoTranscriptFound:
                continue

        # Strategy 3: Get ANY available transcript and translate if needed
        available_transcripts = list(transcript_list)

        if not available_transcripts:
            raise NoTranscriptFound("No transcripts available for this video")

        # Get the first available transcript
        first_transcript = available_transcripts[0]
        language_used = first_transcript.language_code
        is_auto_generated = first_transcript.is_generated

        # Try to translate to English if not already in preferred languages
        if attempt_translation and 'en' in self.preferred_languages and language_used != 'en':
            try:
                translated = first_transcript.translate('en')
                return (
                    translated.fetch(),
                    f"{language_used}→en (translated)",
                    is_auto_generated
                )
            except Exception as e:
                # Translation failed, use original
                print(f"Translation failed: {e}. Using original language.")

        # Return original transcript
        return (
            first_transcript.fetch(),
            language_used,
            is_auto_generated
        )
    
    def create_chunks(
        self, 
        transcript_data: List[Dict], 
        chunk_duration: int
    ) -> List[str]:
        """
        Split transcript into time-based chunks.
        
        Args:
            transcript_data: List of transcript entries with 'start', 'duration', 'text'
            chunk_duration: Duration of each chunk in seconds
            
        Returns:
            List of chunk strings
        """
        chunks = []
        current_chunk = []
        chunk_start_time = 0
        
        for entry in transcript_data:
            # If we've exceeded chunk duration, save chunk and start new one
            if entry.start - chunk_start_time >= chunk_duration and current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
                chunk_start_time = entry.start

            current_chunk.append(entry.text)
        
        # Add final chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
    
    def get_available_transcripts(self, video_url: str) -> Dict:
        """
        Get list of available transcripts for a video without fetching them.

        Args:
            video_url: YouTube video URL or ID

        Returns:
            Dictionary with available transcript information
        """
        try:
            video_id = self.extract_video_id(video_url)
            # New API (v1.0.0+): use instance method list() instead of class method list_transcripts()
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)

            available = []
            for transcript in transcript_list:
                available.append({
                    "language": transcript.language,
                    "language_code": transcript.language_code,
                    "is_generated": transcript.is_generated,
                    "is_translatable": transcript.is_translatable,
                    "translation_languages": [
                        {"code": lang.language_code, "name": lang.language}
                        for lang in transcript.translation_languages
                    ] if transcript.is_translatable else []
                })

            return {
                "success": True,
                "video_id": video_id,
                "available_transcripts": available,
                "total_available": len(available)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }


# Convenience function for quick usage
def get_youtube_transcript(
    video_url: str,
    preferred_languages: str = "en,fr,es,de,pt",
    chunk_size: int = 0,
    attempt_translation: bool = True
) -> Dict:
    """
    Quick function to fetch a YouTube transcript.
    
    Args:
        video_url: YouTube URL or video ID
        preferred_languages: Comma-separated language codes
        chunk_size: Chunk duration in seconds (0 = no chunks)
        attempt_translation: Try to translate to English
        
    Returns:
        Dictionary with transcript data or error information
    """
    fetcher = YouTubeTranscriptFetcher(preferred_languages)
    return fetcher.fetch_transcript(video_url, chunk_size, attempt_translation)


if __name__ == "__main__":
    # Simple test when run directly
    print("YouTube Transcript Fetcher - Logic Module")
    print("This module is meant to be imported, not run directly.")
    print("Use test_advanced.py for testing.")
