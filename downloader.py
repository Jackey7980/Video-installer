"""
downloader.py – Download videos using asyncyt and yt‑dlp.

This module provides an asynchronous downloader that can handle batch downloads
with concurrency control. It uses asyncyt (async wrapper) and falls back to the
synchronous yt‑dlp if needed.
"""

import asyncio
import os
from pathlib import Path
from asyncyt import AsyncYT, DownloadConfig, Quality
import yt_dlp


class VideoDownloader:
    """
    Download videos from a list of URLs into a specified output directory.
    """

    def __init__(self, output_dir="./downloads"):
        """
        Initialize the downloader.

        :param output_dir: Directory where downloaded videos will be saved.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Keep track of successful and failed downloads
        self.downloaded = []
        self.failed = []

    async def download_video(self, url, quality="best"):
        """
        Download a single video with the given quality.

        :param url: The video URL.
        :param quality: Quality string (e.g., 'best', 'HD_1080P').
        :return: True if successful, False otherwise.
        """
        try:
            # Attempt asynchronous download using asyncyt
            config = DownloadConfig(quality=quality)
            downloader = AsyncYT()
            await downloader.setup_binaries()  # ensures yt‑dlp and ffmpeg are available

            info = await downloader.get_video_info(url)
            print(f"📥 Downloading: {info.title}")

            filename = await downloader.download(
                url,
                config,
                output_dir=str(self.output_dir)
            )
            print(f"✅ Completed: {filename}")
            self.downloaded.append({
                'url': url,
                'title': info.title,
                'file': filename
            })
            return True

        except Exception as e:
            # Fallback to synchronous yt‑dlp (more stable for some sites)
            try:
                return self._download_with_ytdlp(url)
            except Exception as e2:
                print(f"❌ Failed: {url} - {e2}")
                self.failed.append({
                    'url': url,
                    'error': str(e2)
                })
                return False

    def _download_with_ytdlp(self, url):
        """
        Synchronous fallback using the official yt‑dlp library.

        :param url: Video URL.
        :return: True if download succeeded.
        """
        ydl_opts = {
            'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
            'quiet': False,          # Show progress
            'no_warnings': False,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            self.downloaded.append({
                'url': url,
                'title': info.get('title', 'unknown'),
                'file': f"{info.get('title', 'unknown')}.{info.get('ext', 'mp4')}"
            })
            return True

    async def download_batch(self, urls, quality="best"):
        """
        Download multiple videos concurrently with a limited number of parallel tasks.

        :param urls: List of video URLs.
        :param quality: Desired quality.
        :return: A summary dictionary with counts and lists of successes/failures.
        """
        print(f"📋 Found {len(urls)} video link(s)")

        # Limit concurrency to avoid overwhelming the target server
        semaphore = asyncio.Semaphore(3)

        async def download_with_limit(url):
            async with semaphore:
                return await self.download_video(url, quality)

        tasks = [download_with_limit(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        success_count = sum(1 for r in results if r is True)
        print(f"\n📊 Download summary: {success_count}/{len(urls)} succeeded")

        return {
            'total': len(urls),
            'success': success_count,
            'failed': len(urls) - success_count,
            'downloaded': self.downloaded,
            'failed_list': self.failed
        }
