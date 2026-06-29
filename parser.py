"""
parser.py – Extract all video links from a given web page.

This module uses BeautifulSoup and regular expressions to find video sources
in HTML, including <video>, <source>, <a> tags, and embedded URLs in JavaScript.
"""

import re
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import requests


class VideoLinkParser:
    """
    Parse a web page and extract every video link (direct URLs or platform‑specific IDs).
    """

    # Common regex patterns for popular video platforms and direct file extensions.
    VIDEO_PATTERNS = [
        r'(?:youtube\.com|youtu\.be).+v=[\w-]+',          # YouTube
        r'(?:bilibili\.com).+BV[\w]+',                    # Bilibili
        r'(?:v\.qq\.com).+',                              # Tencent Video
        r'(?:douyin\.com).+',                             # Douyin
        r'(?:weibo\.com).+',                              # Weibo
        r'\.(mp4|m3u8|webm|flv)(?:\?|$)',                # Direct video files
    ]

    def __init__(self, headers=None):
        """
        Initialize the parser with optional HTTP headers.

        :param headers: Dictionary of HTTP headers (default: common User‑Agent).
        """
        self.headers = headers or {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def extract_video_links(self, url):
        """
        Fetch the web page and return a list of all video URLs found.

        :param url: The target web page URL.
        :return: List of absolute video URLs (unique).
        """
        response = self.session.get(url, timeout=30)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        video_links = set()  # Use a set to avoid duplicates

        # 1. Extract from <video> tags
        for video in soup.find_all('video'):
            src = video.get('src')
            if src:
                video_links.add(self._normalize_url(url, src))

        # 2. Extract from <source> tags (often used for multiple formats)
        for source in soup.find_all('source'):
            src = source.get('src')
            if src:
                video_links.add(self._normalize_url(url, src))

        # 3. Extract from <a> tags that point directly to video files
        for a in soup.find_all('a', href=True):
            href = a['href']
            if self._is_video_link(href):
                video_links.add(self._normalize_url(url, href))

        # 4. Extract video URLs embedded in the page source (JavaScript, JSON, etc.)
        for pattern in self.VIDEO_PATTERNS:
            matches = re.findall(pattern, response.text, re.IGNORECASE)
            for match in matches:
                # Ensure the URL has a scheme
                full_url = match if match.startswith('http') else f'https://{match}'
                video_links.add(full_url)

        return list(video_links)

    def _normalize_url(self, base_url, link):
        """
        Convert a relative URL to an absolute URL using the base page URL.

        :param base_url: The original page URL.
        :param link: The href or src value.
        :return: Absolute URL string.
        """
        return urljoin(base_url, link)

    def _is_video_link(self, url):
        """
        Check if a URL points to a video file based on its extension.

        :param url: The URL to check.
        :return: True if the URL ends with a known video extension.
        """
        video_extensions = ('.mp4', '.m3u8', '.webm', '.flv', '.avi', '.mov')
        parsed = urlparse(url)
        path = parsed.path.lower()
        return any(path.endswith(ext) for ext in video_extensions)
