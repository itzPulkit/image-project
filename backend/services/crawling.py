"""
Step 5: Web Scraping and Crawling System
Ethical crawling with respect for robots.txt and ToS
"""

import asyncio
import aiohttp
import logging
from typing import List, Dict, Optional, AsyncIterator, Set
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin, urlparse, quote
import json
import hashlib
import time
import random
import base64

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import yt_dlp
from urllib.robotparser import RobotFileParser

# Import our configuration
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_search_engine_credentials, get_social_media_credentials

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ImageFound:
    """Represents an image found during crawling"""
    url: str
    source_page_url: str
    platform: str
    image_content: Optional[bytes] = None
    alt_text: Optional[str] = None
    context_text: Optional[str] = None
    found_at: datetime = None
    file_size: Optional[int] = None
    content_type: Optional[str] = None


@dataclass
class CrawlConfig:
    """Configuration for crawling operations"""
    max_pages_per_site: int = 100
    max_images_per_page: int = 20
    delay_between_requests: float = 1.0
    user_agent: str = "ImageLeakDetector/1.0 (Educational Research)"
    respect_robots_txt: bool = True
    allowed_image_extensions: Set[str] = None
    
    def __post_init__(self):
        if self.allowed_image_extensions is None:
            self.allowed_image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}


class PlatformCrawler:
    """Base class for platform-specific crawlers"""
    
    def __init__(self, config: CrawlConfig):
        self.config = config
        self.session = None
        self.robots_cache = {}
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={'User-Agent': self.config.user_agent}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def can_fetch(self, url: str) -> bool:
        """Check if URL can be fetched according to robots.txt"""
        if not self.config.respect_robots_txt:
            return True
        
        try:
            parsed = urlparse(url)
            base_url = f"{parsed.scheme}://{parsed.netloc}"
            
            if base_url not in self.robots_cache:
                robots_url = urljoin(base_url, '/robots.txt')
                rp = RobotFileParser()
                rp.set_url(robots_url)
                try:
                    rp.read()
                    self.robots_cache[base_url] = rp
                except:
                    # If robots.txt can't be read, assume crawling is allowed
                    self.robots_cache[base_url] = None
            
            rp = self.robots_cache[base_url]
            if rp:
                return rp.can_fetch(self.config.user_agent, url)
            
        except Exception as e:
            logger.warning(f"Error checking robots.txt for {url}: {str(e)}")
        
        return True
    
    async def fetch_page(self, url: str) -> Optional[str]:
        """Fetch a web page"""
        if not self.can_fetch(url):
            logger.info(f"Blocked by robots.txt: {url}")
            return None
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.text()
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
        
        return None
    
    async def crawl_images(self, search_query: str, max_results: int = 50) -> AsyncIterator[ImageFound]:
        """Override in subclasses"""
        raise NotImplementedError


class GoogleSearchCrawler(PlatformCrawler):
    """Crawler using Google Custom Search API (FREE: 100 searches/day)"""
    
    def __init__(self, config: CrawlConfig):
        super().__init__(config)
        self.platform = "google_search"
        self.credentials = get_search_engine_credentials()['google']
    
    async def crawl_images(self, search_query: str, max_results: int = 50) -> AsyncIterator[ImageFound]:
        """Search for images using Google Custom Search API"""
        
        if not self.credentials['enabled']:
            logger.warning("Google Custom Search API not configured")
            return
        
        try:
            # Google Custom Search API endpoint
            base_url = "https://customsearch.googleapis.com/customsearch/v1"
            
            results_per_page = min(10, max_results)  # Google allows max 10 per request
            start_index = 1
            
            while max_results > 0:
                params = {
                    'key': self.credentials['api_key'],
                    'cx': self.credentials['search_engine_id'],
                    'q': search_query,
                    'searchType': 'image',
                    'num': min(results_per_page, max_results),
                    'start': start_index
                }
                
                async with self.session.get(base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        items = data.get('items', [])
                        
                        if not items:
                            break
                        
                        for item in items:
                            if max_results <= 0:
                                break
                            
                            yield ImageFound(
                                url=item.get('link', ''),
                                source_page_url=item.get('image', {}).get('contextLink', ''),
                                platform=self.platform,
                                alt_text=item.get('title', ''),
                                context_text=item.get('snippet', ''),
                                found_at=datetime.now()
                            )
                            max_results -= 1
                        
                        start_index += len(items)
                        
                        # Rate limiting
                        await asyncio.sleep(1)
                    
                    elif response.status == 403:
                        logger.error("Google API quota exceeded or invalid credentials")
                        break
                    else:
                        logger.error(f"Google Search API error: {response.status}")
                        break
                        
        except Exception as e:
            logger.error(f"Error with Google Custom Search: {str(e)}")


class BingSearchCrawler(PlatformCrawler):
    """Crawler using Bing Search API (FREE: 1,000 calls/month)"""
    
    def __init__(self, config: CrawlConfig):
        super().__init__(config)
        self.platform = "bing_search"
        self.credentials = get_search_engine_credentials()['bing']
    
    async def crawl_images(self, search_query: str, max_results: int = 50) -> AsyncIterator[ImageFound]:
        """Search for images using Bing Search API"""
        
        if not self.credentials['enabled']:
            logger.warning("Bing Search API not configured")
            return
        
        try:
            # Bing Image Search API endpoint
            url = f"{self.credentials['endpoint']}images/search"
            
            headers = {
                'Ocp-Apim-Subscription-Key': self.credentials['api_key'],
                'User-Agent': self.config.user_agent
            }
            
            offset = 0
            count = min(50, max_results)  # Bing allows max 150 per request
            
            while max_results > 0:
                params = {
                    'q': search_query,
                    'count': min(count, max_results),
                    'offset': offset
                }
                
                async with self.session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        images = data.get('value', [])
                        
                        if not images:
                            break
                        
                        for image in images:
                            if max_results <= 0:
                                break
                            
                            yield ImageFound(
                                url=image.get('contentUrl', ''),
                                source_page_url=image.get('hostPageUrl', ''),
                                platform=self.platform,
                                alt_text=image.get('name', ''),
                                context_text=image.get('hostPageDisplayUrl', ''),
                                found_at=datetime.now()
                            )
                            max_results -= 1
                        
                        offset += len(images)
                        
                        # Rate limiting
                        await asyncio.sleep(0.5)
                    
                    elif response.status == 403:
                        logger.error("Bing API quota exceeded or invalid credentials")
                        break
                    else:
                        logger.error(f"Bing Search API error: {response.status}")
                        break
                        
        except Exception as e:
            logger.error(f"Error with Bing Search: {str(e)}")


class RedditCrawler(PlatformCrawler):
    """Crawler for Reddit using official API (FREE: 1,000 requests/minute)"""
    
    def __init__(self, config: CrawlConfig):
        super().__init__(config)
        self.platform = "reddit"
        self.credentials = get_social_media_credentials()['reddit']
        self.access_token = None
    
    async def crawl_images(self, search_query: str, max_results: int = 50) -> AsyncIterator[ImageFound]:
        """Crawl Reddit for images using official API or public endpoints"""
        
        # Note: In production, use official Reddit API with proper authentication
        # This is a simplified version for educational purposes
        
        try:
            # Search subreddits that might contain the content
            subreddits = ['pics', 'images', 'photography', 'mildlyinteresting']
            
            for subreddit in subreddits:
                if max_results <= 0:
                    break
                
                # Use Reddit's JSON API (public, no auth required for basic access)
                url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=25"
                
                page_content = await self.fetch_page(url)
                if not page_content:
                    continue
                
                try:
                    data = json.loads(page_content)
                    posts = data.get('data', {}).get('children', [])
                    
                    for post in posts:
                        if max_results <= 0:
                            break
                        
                        post_data = post.get('data', {})
                        post_url = post_data.get('url', '')
                        title = post_data.get('title', '')
                        
                        # Check if URL is an image
                        if self._is_image_url(post_url):
                            yield ImageFound(
                                url=post_url,
                                source_page_url=f"https://reddit.com{post_data.get('permalink', '')}",
                                platform=self.platform,
                                alt_text=title,
                                context_text=post_data.get('selftext', ''),
                                found_at=datetime.now()
                            )
                            max_results -= 1
                        
                        # Add delay
                        await asyncio.sleep(self.config.delay_between_requests)
                
                except json.JSONDecodeError as e:
                    logger.error(f"Error parsing Reddit JSON: {str(e)}")
                
        except Exception as e:
            logger.error(f"Error crawling Reddit: {str(e)}")
    
    def _is_image_url(self, url: str) -> bool:
        """Check if URL points to an image"""
        parsed = urlparse(url.lower())
        path = parsed.path
        return any(path.endswith(ext) for ext in self.config.allowed_image_extensions)


class PublicForumCrawler(PlatformCrawler):
    """Generic crawler for public forums and image boards"""
    
    def __init__(self, config: CrawlConfig, target_sites: List[str]):
        super().__init__(config)
        self.platform = "public_forum"
        self.target_sites = target_sites
    
    async def crawl_images(self, search_query: str, max_results: int = 50) -> AsyncIterator[ImageFound]:
        """Crawl public forums for images"""
        
        for site_url in self.target_sites:
            if max_results <= 0:
                break
            
            try:
                # Fetch main page
                page_content = await self.fetch_page(site_url)
                if not page_content:
                    continue
                
                soup = BeautifulSoup(page_content, 'html.parser')
                
                # Find all images
                img_tags = soup.find_all('img', src=True)
                
                for img in img_tags:
                    if max_results <= 0:
                        break
                    
                    img_url = img['src']
                    
                    # Convert relative URLs to absolute
                    if not img_url.startswith(('http://', 'https://')):
                        img_url = urljoin(site_url, img_url)
                    
                    # Check if it's a valid image URL
                    if self._is_valid_image(img_url):
                        yield ImageFound(
                            url=img_url,
                            source_page_url=site_url,
                            platform=self.platform,
                            alt_text=img.get('alt', ''),
                            context_text=self._extract_context(img, soup),
                            found_at=datetime.now()
                        )
                        max_results -= 1
                    
                    # Add delay
                    await asyncio.sleep(self.config.delay_between_requests)
                    
            except Exception as e:
                logger.error(f"Error crawling {site_url}: {str(e)}")
    
    def _is_valid_image(self, url: str) -> bool:
        """Check if URL is a valid image"""
        try:
            parsed = urlparse(url.lower())
            path = parsed.path
            
            # Check file extension
            if any(path.endswith(ext) for ext in self.config.allowed_image_extensions):
                return True
            
            # Check if it's a dynamic image URL (common in forums)
            if 'image' in url.lower() or 'img' in url.lower():
                return True
                
        except:
            pass
        
        return False
    
    def _extract_context(self, img_tag, soup) -> str:
        """Extract context text around an image"""
        try:
            # Find parent elements and extract text
            parent = img_tag.parent
            if parent:
                text = parent.get_text(strip=True)
                # Limit context length
                return text[:200] if text else ""
        except:
            pass
        
        return ""


class YouTubeCrawler:
    """Crawler for YouTube using yt-dlp for educational purposes"""
    
    def __init__(self, config: CrawlConfig):
        self.config = config
        self.platform = "youtube"
    
    async def extract_video_thumbnails(self, search_query: str, max_results: int = 10) -> AsyncIterator[ImageFound]:
        """Extract thumbnails from YouTube videos (educational use only)"""
        
        try:
            # Configure yt-dlp
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
                'default_search': 'ytsearch:',
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Search for videos
                search_results = ydl.extract_info(
                    f"ytsearch{max_results}:{search_query}",
                    download=False
                )
                
                if 'entries' in search_results:
                    for entry in search_results['entries']:
                        if not entry:
                            continue
                        
                        # Get video info
                        video_info = ydl.extract_info(
                            entry['url'],
                            download=False
                        )
                        
                        # Extract thumbnails
                        thumbnails = video_info.get('thumbnails', [])
                        for thumb in thumbnails[-3:]:  # Get last 3 (usually highest quality)
                            if 'url' in thumb:
                                yield ImageFound(
                                    url=thumb['url'],
                                    source_page_url=video_info.get('webpage_url', entry['url']),
                                    platform=self.platform,
                                    alt_text=video_info.get('title', ''),
                                    context_text=video_info.get('description', '')[:200],
                                    found_at=datetime.now()
                                )
                        
                        # Add delay
                        await asyncio.sleep(self.config.delay_between_requests)
                        
        except Exception as e:
            logger.error(f"Error extracting YouTube thumbnails: {str(e)}")


class CrawlingService:
    """Main service for coordinating web crawling operations"""
    
    def __init__(self):
        self.config = CrawlConfig()
        self.crawlers = {}
        self._setup_crawlers()
    
    def _setup_crawlers(self):
        """Initialize platform-specific crawlers"""
        self.crawlers = {
            'reddit': RedditCrawler(self.config),
            'public_forums': PublicForumCrawler(
                self.config,
                target_sites=[
                    # Add public forums (ensure they allow crawling)
                    # These are examples - always check robots.txt and ToS
                ]
            ),
            'youtube': YouTubeCrawler(self.config)
        }
    
    async def search_across_platforms(
        self, 
        search_query: str, 
        platforms: List[str] = None,
        max_results_per_platform: int = 50
    ) -> AsyncIterator[ImageFound]:
        """Search for images across multiple platforms"""
        
        if platforms is None:
            platforms = list(self.crawlers.keys())
        
        logger.info(f"Starting search for '{search_query}' across platforms: {platforms}")
        
        # Create tasks for each platform
        tasks = []
        
        for platform in platforms:
            if platform in self.crawlers:
                crawler = self.crawlers[platform]
                if hasattr(crawler, 'crawl_images'):
                    tasks.append(self._crawl_platform(crawler, search_query, max_results_per_platform))
                elif hasattr(crawler, 'extract_video_thumbnails'):
                    tasks.append(self._crawl_youtube(crawler, search_query, max_results_per_platform))
        
        # Execute tasks concurrently with limited concurrency
        semaphore = asyncio.Semaphore(3)  # Limit concurrent crawlers
        
        async def crawl_with_semaphore(crawler_task):
            async with semaphore:
                async for result in crawler_task:
                    yield result
        
        # Merge results from all platforms
        for task in tasks:
            async for image in crawl_with_semaphore(task):
                yield image
    
    async def _crawl_platform(self, crawler, search_query: str, max_results: int) -> AsyncIterator[ImageFound]:
        """Crawl a specific platform"""
        try:
            async with crawler:
                async for image in crawler.crawl_images(search_query, max_results):
                    yield image
        except Exception as e:
            logger.error(f"Error crawling platform {crawler.platform}: {str(e)}")
    
    async def _crawl_youtube(self, crawler, search_query: str, max_results: int) -> AsyncIterator[ImageFound]:
        """Crawl YouTube thumbnails"""
        try:
            async for image in crawler.extract_video_thumbnails(search_query, max_results):
                yield image
        except Exception as e:
            logger.error(f"Error crawling YouTube: {str(e)}")
    
    async def download_image_content(self, image: ImageFound) -> ImageFound:
        """Download the actual image content"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image.url) as response:
                    if response.status == 200:
                        content = await response.read()
                        image.image_content = content
                        image.file_size = len(content)
                        image.content_type = response.headers.get('content-type', '')
                        
                        logger.debug(f"Downloaded image: {image.url} ({len(content)} bytes)")
                    else:
                        logger.warning(f"Failed to download {image.url}: HTTP {response.status}")
                        
        except Exception as e:
            logger.error(f"Error downloading {image.url}: {str(e)}")
        
        return image
    
    async def batch_download_images(self, images: List[ImageFound], max_concurrent: int = 5) -> List[ImageFound]:
        """Download multiple images concurrently"""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def download_with_semaphore(img):
            async with semaphore:
                return await self.download_image_content(img)
        
        tasks = [download_with_semaphore(img) for img in images]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    def get_crawl_statistics(self) -> Dict[str, Any]:
        """Get statistics about crawling operations"""
        return {
            'available_platforms': list(self.crawlers.keys()),
            'config': {
                'max_pages_per_site': self.config.max_pages_per_site,
                'delay_between_requests': self.config.delay_between_requests,
                'respect_robots_txt': self.config.respect_robots_txt,
                'allowed_extensions': list(self.config.allowed_image_extensions)
            },
            'user_agent': self.config.user_agent
        }


# Singleton instance
crawling_service = CrawlingService()