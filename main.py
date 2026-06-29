#!/usr/bin/env python3
"""
main.py – Entry point for the batch video downloader.

Usage: python main.py <website_url>
"""

import asyncio
import sys
from pathlib import Path

# Import our custom modules
from parser import VideoLinkParser
from downloader import VideoDownloader


async def main():
    """
    Asynchronous main function that orchestrates parsing and downloading.
    """
    # Check command‑line arguments
    if len(sys.argv) < 2:
        print("Usage: python main.py <website_url>")
        print("Example: python main.py https://example.com/video-page")
        sys.exit(1)

    url = sys.argv[1]
    print(f"🔍 Parsing: {url}")

    # Step 1: Extract all video URLs from the given page
    parser = VideoLinkParser()
    video_urls = parser.extract_video_links(url)

    if not video_urls:
        print("⚠️ No video links found on the page.")
        return

    # Show a preview of the first few URLs
    print(f"📋 Found {len(video_urls)} video link(s):")
    for i, v in enumerate(video_urls[:5], 1):
        print(f"  {i}. {v}")
    if len(video_urls) > 5:
        print(f"  ... and {len(video_urls) - 5} more")

    # Step 2: Download all videos using the downloader
    downloader = VideoDownloader()
    result = await downloader.download_batch(video_urls)

    # Step 3: Display final summary
    print("\n" + "=" * 50)
    print(f"✅ Successfully downloaded: {result['success']}")
    print(f"❌ Failed: {result['failed']}")

    if result['downloaded']:
        print("\n📁 Downloaded files:")
        for item in result['downloaded']:
            print(f"  - {item['title']}")

if __name__ == "__main__":
    # Run the asynchronous main function
    asyncio.run(main())
