"""
YouTube Transcript API Test Script

This script demonstrates various features of the youtube-transcript-api library:
- Fetching transcripts from YouTube videos
- Listing available transcripts
- Working with different languages
- Translating transcripts
- Formatting output (JSON, plain text, SRT, WebVTT)
"""

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import (
    JSONFormatter,
    SRTFormatter,
    TextFormatter,
    WebVTTFormatter,
)


def extract_video_id(url_or_id: str) -> str:
    """Extract video ID from a YouTube URL or return the ID if already provided."""
    if "youtube.com" in url_or_id or "youtu.be" in url_or_id:
        if "v=" in url_or_id:
            return url_or_id.split("v=")[1].split("&")[0]
        elif "youtu.be/" in url_or_id:
            return url_or_id.split("youtu.be/")[1].split("?")[0]
    return url_or_id


def fetch_transcript(video_id: str, languages: list[str] | None = None):
    """Fetch transcript for a given video ID."""
    api = YouTubeTranscriptApi()

    if languages:
        transcript = api.fetch(video_id, languages=languages)
    else:
        transcript = api.fetch(video_id)

    return transcript


def list_available_transcripts(video_id: str):
    """List all available transcripts for a video."""
    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)

    print(f"\nAvailable transcripts for video: {video_id}")
    print("-" * 50)

    for transcript in transcript_list:
        transcript_type = "Auto-generated" if transcript.is_generated else "Manual"
        print(f"  - {transcript.language} ({transcript.language_code}) [{transcript_type}]")

    return transcript_list


def format_transcript(transcript, format_type: str = "text"):
    """Format transcript in different formats."""
    formatters = {
        "json": JSONFormatter(),
        "text": TextFormatter(),
        "srt": SRTFormatter(),
        "webvtt": WebVTTFormatter(),
    }

    formatter = formatters.get(format_type.lower())
    if formatter:
        return formatter.format_transcript(transcript)
    else:
        raise ValueError(f"Unknown format: {format_type}. Available: {list(formatters.keys())}")


def translate_transcript(video_id: str, source_lang: str, target_lang: str):
    """Translate a transcript to another language."""
    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)

    # Find the source transcript
    transcript = transcript_list.find_transcript([source_lang])

    # Translate it
    translated = transcript.translate(target_lang)
    return translated.fetch()


def demo():
    """Run a demonstration of the library features."""
    # Example video ID (TED talk about procrastination - popular video with good transcripts)
    demo_video_id = "arj7oStGLkU"

    print("=" * 60)
    print("YouTube Transcript API - Demo")
    print("=" * 60)

    # 1. List available transcripts
    print("\n1. LISTING AVAILABLE TRANSCRIPTS")
    try:
        list_available_transcripts(demo_video_id)
    except Exception as e:
        print(f"   Error listing transcripts: {e}")
        return

    # 2. Fetch transcript
    print("\n2. FETCHING TRANSCRIPT (English)")
    print("-" * 50)
    try:
        transcript = fetch_transcript(demo_video_id, languages=["en"])
        print(f"   Fetched {len(transcript)} segments")
        print("\n   First 3 segments:")
        for segment in transcript[:3]:
            text = segment.text[:60] + "..." if len(segment.text) > 60 else segment.text
            print(f"   [{segment.start:.2f}s] {text}")
    except Exception as e:
        print(f"   Error fetching transcript: {e}")

    # 3. Format as plain text
    print("\n3. FORMATTED AS PLAIN TEXT (first 500 chars)")
    print("-" * 50)
    try:
        transcript = fetch_transcript(demo_video_id, languages=["en"])
        text_output = format_transcript(transcript, "text")
        print(text_output[:500] + "..." if len(text_output) > 500 else text_output)
    except Exception as e:
        print(f"   Error formatting transcript: {e}")

    # 4. Format as SRT
    print("\n4. FORMATTED AS SRT (first 3 entries)")
    print("-" * 50)
    try:
        transcript = fetch_transcript(demo_video_id, languages=["en"])
        srt_output = format_transcript(transcript, "srt")
        # Show first 3 SRT entries
        srt_entries = srt_output.split("\n\n")[:3]
        print("\n\n".join(srt_entries))
    except Exception as e:
        print(f"   Error formatting as SRT: {e}")

    print("\n" + "=" * 60)
    print("Demo completed!")
    print("=" * 60)


def main():
    """Main entry point."""
    import sys

    if len(sys.argv) > 1:
        video_input = sys.argv[1]
        video_id = extract_video_id(video_input)

        print(f"Fetching transcript for video: {video_id}")

        # List available transcripts
        list_available_transcripts(video_id)

        # Fetch and display transcript
        languages = sys.argv[2].split(",") if len(sys.argv) > 2 else None
        transcript = fetch_transcript(video_id, languages)

        # Print formatted transcript
        print("\nTranscript:")
        print("-" * 50)
        text_output = format_transcript(transcript, "text")
        with open('transcript_output_basic.txt', 'w', encoding='utf-8') as f:
            f.write(text_output)
        print(text_output)
    else:
        # Run demo if no arguments provided
        demo()


if __name__ == "__main__":
    main()
