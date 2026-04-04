"""
Quick Test Script - Test Your French Video Immediately
Run this to quickly test the enhanced YouTube transcript fetcher
"""

import sys
import os

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Projects.youtubeTranscript.advanced.youtube_transcript_fetcher import get_youtube_transcript


def quick_test():
    """Quick test function for your French video"""
    print("=" * 70)
    print("  QUICK TEST - YouTube Transcript Fetcher (Multi-Language)")
    print("=" * 70)
    print()

    # Prompt for video URL
    video_url = input("Enter your YouTube video URL (or press Enter for demo): ").strip()

    if not video_url:
        # Use demo video if no URL provided
        video_url = "https://www.youtube.com/watch?v=kqtD5dpn9C8"
        print(f"Using demo video: {video_url}")

    print()
    print("Fetching transcript with multi-language support...")
    print("  - Preferred languages: en, fr, es, de, pt")
    print("  - Translation: Enabled")
    print("  - Chunk size: 60 seconds")
    print()

    # Fetch transcript
    result = get_youtube_transcript(
        video_url=video_url,
        preferred_languages="en,fr,es,de,pt",
        chunk_size=60,
        attempt_translation=True
    )

    # Display results
    print("-" * 70)

    if result["success"]:
        print("SUCCESS!")
        print()

        metadata = result["metadata"]
        print(f"Video ID: {metadata['video_id']}")
        print(f"Video URL: {metadata['video_url']}")
        print(f"Language: {metadata['language']}")
        print(f"Auto-generated: {metadata['is_auto_generated']}")
        print(f"Duration: {metadata['duration_seconds']:.1f} seconds")
        print(f"Total entries: {metadata['total_entries']}")

        if "num_chunks" in metadata:
            print(f"Number of chunks: {metadata['num_chunks']}")

        # Check if translated
        if "->" in metadata['language']:
            print()
            print("Translation Applied!")
            source_lang = metadata['language'].split('->')[0]
            target_lang = metadata['language'].split('->')[1].split()[0]
            print(f"   Translated from {source_lang} to {target_lang}")

        # Show transcript preview
        print()
        print("=" * 70)
        print("TRANSCRIPT PREVIEW (First 500 characters)")
        print("=" * 70)
        print()
        print(result['transcript'][:500])
        if len(result['transcript']) > 500:
            print("...")

        # Show chunks if available
        if "chunks" in result and result["chunks"]:
            print()
            print("=" * 70)
            print(f"CHUNKS PREVIEW (Showing first 2 of {len(result['chunks'])} chunks)")
            print("=" * 70)

            for i, chunk in enumerate(result["chunks"][:2], 1):
                print()
                print(f"--- Chunk {i} ---")
                print(chunk[:200] + ("..." if len(chunk) > 200 else ""))

        # Save to file option
        print()
        save = input("Save full transcript to file? (y/n): ").strip().lower()
        if save == 'y':
            filename = f"transcript_{metadata['video_id']}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Video: {metadata['video_url']}\n")
                f.write(f"Language: {metadata['language']}\n")
                f.write(f"Duration: {metadata['duration_seconds']:.1f}s\n")
                f.write("\n" + "=" * 70 + "\n\n")
                f.write(result['transcript'])

            print(f"Saved to: {filename}")

    else:
        print("FAILED!")
        print()
        print(f"Error: {result['error']}")
        print(f"Error Type: {result.get('error_type', 'Unknown')}")

        if result.get('video_id'):
            print(f"Video ID: {result['video_id']}")

        print()
        print("Troubleshooting tips:")
        print("  1. Check if the video has captions (click CC button on YouTube)")
        print("  2. Run test_advanced.py and select option 5 to see available transcripts")
        print("  3. Try a different video to verify the setup works")

    print()
    print("=" * 70)


if __name__ == "__main__":
    try:
        quick_test()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
