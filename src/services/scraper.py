import asyncio
import logging
from datetime import datetime
from typing import List, Optional

import aiohttp
import feedparser
from bs4 import BeautifulSoup
from src.config.settings import settings
from src.models.headline import Headline, SourceConfig

logger = logging.getLogger(__name__)

class AsyncScraper:
    """
    High-performance asynchronous scraper for news headlines.
    """
    def __init__(self, sources: List[SourceConfig]):
        self.sources = [s for s in sources if s.enabled]
        self.headers = {"User-Agent": settings.scraping.user_agent}

    async def fetch_all(self) -> List[Headline]:
        """
        Fetch headlines from all enabled sources concurrently.
        """
        async with aiohttp.ClientSession(headers=self.headers) as session:
            tasks = [self.fetch_source(session, source) for source in self.sources]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            all_headlines = []
            for res in results:
                if isinstance(res, list):
                    all_headlines.extend(res)
                elif isinstance(res, Exception):
                    logger.error(f"Scraping task failed: {res}")
            
            return all_headlines

    async def fetch_source(self, session: aiohttp.ClientSession, source: SourceConfig) -> List[Headline]:
        """
        Fetch headlines from a specific source.
        """
        logger.info(f"Scraping source: {source.name}")
        try:
            async with session.get(str(source.url), timeout=settings.scraping.timeout) as response:
                if response.status != 200:
                    logger.warning(f"Failed to fetch {source.name}: HTTP {response.status}")
                    return []
                
                content = await response.text()
                if source.type == "rss":
                    return self._parse_rss(content, source.name)
                else:
                    return self._parse_html(content, source.name)
        except Exception as e:
            logger.error(f"Error fetching {source.name}: {e}")
            return []

    def _parse_rss(self, xml_content: str, source_name: str) -> List[Headline]:
        """
        Parse RSS feed content.
        """
        feed = feedparser.parse(xml_content)
        headlines = []
        for entry in feed.entries:
            headlines.append(Headline(
                title=entry.get("title", "No Title"),
                url=entry.get("link", ""),
                source=source_name,
                published_at=self._parse_date(entry.get("published", "")),
                category=entry.get("category", "General")
            ))
        return headlines

    def _parse_html(self, html_content: str, source_name: str) -> List[Headline]:
        """
        Fallback HTML parser for non-RSS sources.
        """
        soup = BeautifulSoup(html_content, "lxml")
        # Basic heuristic for finding headlines (H1-H3 with links)
        headlines = []
        for tag in soup.find_all(["h1", "h2", "h3"]):
            a_tag = tag.find("a")
            if a_tag and a_tag.get("href"):
                headlines.append(Headline(
                    title=tag.get_text(strip=True),
                    url=a_tag["href"],
                    source=source_name
                ))
        return headlines

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """
        Attempt to parse various date formats.
        """
        if not date_str:
            return None
        try:
            # feedparser usually handles this, but we can add more robust logic here
            from dateutil import parser
            return parser.parse(date_str)
        except Exception:
            return None
