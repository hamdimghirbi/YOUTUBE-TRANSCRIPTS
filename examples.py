"""
Examples of using the YouTube Transcript Fetcher
"""

from Projects.youtubeTranscript.advanced.youtube_transcript_fetcher import YouTubeTranscriptFetcher


def example_basic_fetch():
    """Basic transcript fetching"""
    print("=" * 50)
    print("Example 1: Basic Fetch")
    print("=" * 50)
    
    fetcher = YouTubeTranscriptFetcher()
    result = fetcher.fetch_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    
    print(f"Video ID: {result['video_id']}")
    print(f"Language: {result['metadata']['language']}")
    print(f"Duration: {result['metadata']['total_duration']}s")
    print(f"Transcript preview: {result['transcript'][:200]}...")
    print()


def example_with_chunking():
    """Fetch transcript with time-based chunking"""
    print("=" * 50)
    print("Example 2: With Chunking (5-minute chunks)")
    print("=" * 50)
    
    fetcher = YouTubeTranscriptFetcher()
    result = fetcher.fetch_transcript(
        video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        chunk_size=300  # 5 minutes
    )
    
    print(f"Total chunks: {result['metadata']['chunk_count']}")
    for i, chunk in enumerate(result['chunks'][:3], 1):  # Show first 3 chunks
        print(f"\nChunk {i}:")
        print(f"  Time: {chunk['start_time']}s - {chunk['end_time']}s")
        print(f"  Text preview: {chunk['text'][:100]}...")
    print()


def example_multi_language():
    """Fetch transcript with specific language preference"""
    print("=" * 50)
    print("Example 3: Multi-language with French preference")
    print("=" * 50)
    
    fetcher = YouTubeTranscriptFetcher(preferred_languages="fr,en,es")
    result = fetcher.fetch_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    
    print(f"Requested languages: fr, en, es")
    print(f"Actual language: {result['metadata']['language']}")
    print(f"Is auto-generated: {result['metadata']['is_auto_generated']}")
    print()


def example_list_available():
    """List all available transcripts for a video"""
    print("=" * 50)
    print("Example 4: List Available Transcripts")
    print("=" * 50)
    
    fetcher = YouTubeTranscriptFetcher()
    result = fetcher.get_available_transcripts("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    
    if result['success']:
        print(f"Available transcripts for {result['video_id']}:")
        for lang, info in result['transcripts'].items():
            print(f"  - {lang}: {info['language']} "
                  f"({'auto-generated' if info['is_generated'] else 'manual'})")
    print()


def example_error_handling():
    """Example of handling errors"""
    print("=" * 50)
    print("Example 5: Error Handling")
    print("=" * 50)
    
    fetcher = YouTubeTranscriptFetcher()
    
    # Try with an invalid video ID
    try:
        result = fetcher.fetch_transcript("invalid_video_id")
    except Exception as e:
        print(f"Error caught: {type(e).__name__}")
        print(f"Message: {str(e)}")
    print()


if __name__ == "__main__":
    print("\n🎥 YouTube Transcript Fetcher - Usage Examples\n")
    
    try:
        example_basic_fetch()
        example_with_chunking()
        example_multi_language()
        example_list_available()
        example_error_handling()
        
        print("=" * 50)
        print("✅ All examples completed!")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        print("Note: These examples require an active internet connection")
