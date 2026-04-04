"""
Test Script for YouTube Transcript Logic
Run this to test the transcript fetcher independently before integrating with LangFlow
"""

import sys
import os
import json

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Projects.youtubeTranscript.advanced.youtube_transcript_fetcher import YouTubeTranscriptFetcher, get_youtube_transcript


def print_separator(title: str = ""):
    """Print a visual separator"""
    print("\n" + "=" * 80)
    if title:
        print(f"  {title}")
        print("=" * 80)
    print()


def test_basic_fetch():
    """Test 1: Basic transcript fetch with English video"""
    print_separator("TEST 1: Basic English Video")

    # Example: Short English video about Python
    video_url = "https://www.youtube.com/watch?v=kqtD5dpn9C8"  # Python tutorial

    fetcher = YouTubeTranscriptFetcher(preferred_languages="en")
    result = fetcher.fetch_transcript(video_url)

    if result["success"]:
        print("SUCCESS!")
        print(f"Video ID: {result['metadata']['video_id']}")
        print(f"Language: {result['metadata']['language']}")
        print(f"Auto-generated: {result['metadata']['is_auto_generated']}")
        print(f"Duration: {result['metadata']['duration_seconds']:.1f} seconds")
        print(f"\nFirst 200 characters of transcript:")
        print(result['transcript'][:200] + "...")
    else:
        print("FAILED!")
        print(f"Error: {result['error']}")

    return result


def test_french_video_with_translation():
    """Test 2: French video with translation to English"""
    print_separator("TEST 2: French Video with Auto-Translation")

    # Use your French investment video or any French video
    video_url = input("Enter your French YouTube video URL (or press Enter to skip): ").strip()

    if not video_url:
        print("Skipped")
        return None

    fetcher = YouTubeTranscriptFetcher(preferred_languages="en,fr")
    result = fetcher.fetch_transcript(video_url, attempt_translation=True)

    if result["success"]:
        print("SUCCESS!")
        print(f"Video ID: {result['metadata']['video_id']}")
        print(f"Language: {result['metadata']['language']}")
        print(f"Auto-generated: {result['metadata']['is_auto_generated']}")
        print(f"\nFirst 300 characters of transcript:")
        print(result['transcript'][:300] + "...")
    else:
        print("FAILED!")
        print(f"Error: {result['error']}")
        print(f"Error Type: {result.get('error_type', 'Unknown')}")

    return result


def test_chunking():
    """Test 3: Transcript with chunking"""
    print_separator("TEST 3: Chunking Transcript (60-second chunks)")

    # Short video for testing chunks
    video_url = "https://www.youtube.com/watch?v=kqtD5dpn9C8"

    result = get_youtube_transcript(
        video_url,
        preferred_languages="en",
        chunk_size=60,  # 60-second chunks
        attempt_translation=True
    )

    if result["success"]:
        print("SUCCESS!")
        print(f"Total chunks: {result['metadata']['num_chunks']}")
        print(f"Chunk size: {result['metadata']['chunk_size']} seconds")

        if "chunks" in result:
            for i, chunk in enumerate(result["chunks"][:3], 1):  # Show first 3 chunks
                print(f"\n--- Chunk {i} ({len(chunk)} characters) ---")
                print(chunk[:150] + "...")
    else:
        print("FAILED!")
        print(f"Error: {result['error']}")

    return result


def test_video_id_extraction():
    """Test 4: Video ID extraction from various URL formats"""
    print_separator("TEST 4: Video ID Extraction")

    fetcher = YouTubeTranscriptFetcher()

    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "dQw4w9WgXcQ",  # Direct ID
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=42s",  # With timestamp
    ]

    for url in test_urls:
        try:
            video_id = fetcher.extract_video_id(url)
            print(f"OK {url[:50]:50s} -> {video_id}")
        except ValueError as e:
            print(f"ERROR {url[:50]:50s} -> ERROR: {e}")


def test_available_transcripts():
    """Test 5: List available transcripts without fetching"""
    print_separator("TEST 5: List Available Transcripts")

    video_url = input("Enter YouTube video URL to check available transcripts: ").strip()

    if not video_url:
        print("Skipped")
        return None

    fetcher = YouTubeTranscriptFetcher()
    result = fetcher.get_available_transcripts(video_url)

    if result["success"]:
        print("SUCCESS!")
        print(f"Video ID: {result['video_id']}")
        print(f"Total available transcripts: {result['total_available']}\n")

        for i, transcript in enumerate(result['available_transcripts'], 1):
            print(f"{i}. {transcript['language']} ({transcript['language_code']})")
            print(f"   - Auto-generated: {transcript['is_generated']}")
            print(f"   - Translatable: {transcript['is_translatable']}")

            if transcript['is_translatable'] and transcript['translation_languages']:
                langs = [t['code'] for t in transcript['translation_languages'][:5]]
                print(f"   - Can translate to: {', '.join(langs)}...")
            print()
    else:
        print("FAILED!")
        print(f"Error: {result['error']}")

    return result


def test_error_handling():
    """Test 6: Error handling with invalid inputs"""
    print_separator("TEST 6: Error Handling")

    test_cases = [
        ("Invalid URL", "https://not-youtube.com/watch?v=invalid"),
        ("Invalid video ID", "https://youtube.com/watch?v=INVALID"),
        ("Transcripts disabled", "https://youtube.com/watch?v=xxxxxxxxxx"),
    ]

    fetcher = YouTubeTranscriptFetcher()

    for name, url in test_cases:
        print(f"\nTesting: {name}")
        print(f"URL: {url}")

        result = fetcher.fetch_transcript(url)

        if not result["success"]:
            print(f"Error handled correctly!")
            print(f"   Error type: {result.get('error_type', 'Unknown')}")
            print(f"   Error message: {result['error']}")
        else:
            print(f"Warning: Expected failure but got success (unusual)")


def save_result_to_file(result: dict, filename: str = "transcript_result.json"):
    """Save test result to JSON file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\nResult saved to: {filename}")
    except Exception as e:
        print(f"\nFailed to save result: {e}")


def main():
    """Run all tests"""
    print("""
    ========================================================================

              YouTube Transcript Fetcher - Test Suite

    ========================================================================
    """)

    tests = [
        ("Basic English Video", test_basic_fetch),
        ("Video ID Extraction", test_video_id_extraction),
        ("Chunking", test_chunking),
        ("French Video with Translation", test_french_video_with_translation),
        ("List Available Transcripts", test_available_transcripts),
        ("Error Handling", test_error_handling),
    ]

    print("\nAvailable Tests:")
    for i, (name, _) in enumerate(tests, 1):
        print(f"{i}. {name}")
    print("0. Run all tests")
    print()

    choice = input("Select test to run (0-6): ").strip()

    if choice == "0":
        # Run all tests
        results = {}
        for name, test_func in tests:
            try:
                result = test_func()
                if result:
                    results[name] = result
            except Exception as e:
                print(f"\nTest failed with exception: {e}")
                import traceback
                traceback.print_exc()

        # Save results
        if results:
            save_result_to_file(results, "all_test_results.json")

    elif choice.isdigit() and 1 <= int(choice) <= len(tests):
        # Run specific test
        name, test_func = tests[int(choice) - 1]
        try:
            result = test_func()
            if result:
                save_result_to_file(result, f"test_{name.lower().replace(' ', '_')}.json")
        except Exception as e:
            print(f"\nTest failed with exception: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("Invalid choice!")

    print_separator("TESTS COMPLETE")


if __name__ == "__main__":
    # Check if required library is installed
    try:
        import youtube_transcript_api
        print("youtube-transcript-api is installed\n")
    except ImportError:
        print("youtube-transcript-api is NOT installed!")
        print("Install it with: pip install youtube-transcript-api --break-system-packages\n")
        exit(1)

    main()
