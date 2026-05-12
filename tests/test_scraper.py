"""
test_scraper.py
---------------
Unit tests for the HeadlineScraper and Headline model.

Run with:  pytest tests/ -v

Author  : Syntech Intern
Version : 1.0.0
"""

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

from src.scraper import Headline, HeadlineScraper, RobotsChecker


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Test Feed</title>
    <item>
      <title>AI Breakthrough Announced</title>
      <link>https://example.com/ai-article</link>
      <description>A new AI model achieves SOTA results.</description>
      <pubDate>Mon, 12 May 2026 08:00:00 +0000</pubDate>
    </item>
    <item>
      <title>Climate Summit 2026</title>
      <link>https://example.com/climate</link>
      <description>World leaders meet to discuss climate policy.</description>
    </item>
  </channel>
</rss>"""


@pytest.fixture
def sample_headlines():
    """Return a small list of Headline objects for testing."""
    return [
        Headline(
            title="AI Breakthrough Announced",
            url="https://example.com/ai-article",
            source="TEST",
            published=datetime(2026, 5, 12, 8, 0),
            summary="A new AI model achieves SOTA results.",
        ),
        Headline(
            title="Climate Summit 2026",
            url="https://example.com/climate",
            source="TEST",
            summary="World leaders meet to discuss climate policy.",
        ),
    ]


# ---------------------------------------------------------------------------
# Headline model tests
# ---------------------------------------------------------------------------

class TestHeadline:
    """Tests for the Headline dataclass."""

    def test_to_dict_has_required_keys(self, sample_headlines):
        """to_dict() should return all expected keys."""
        d = sample_headlines[0].to_dict()
        assert "title"      in d
        assert "url"        in d
        assert "source"     in d
        assert "published"  in d
        assert "summary"    in d
        assert "scraped_at" in d

    def test_to_dict_published_is_iso_string(self, sample_headlines):
        """Published date should be serialised to ISO 8601 string."""
        d = sample_headlines[0].to_dict()
        assert isinstance(d["published"], str)
        assert "2026-05-12" in d["published"]

    def test_to_dict_none_published(self, sample_headlines):
        """Headlines without a publish date should have None in dict."""
        d = sample_headlines[1].to_dict()
        assert d["published"] is None

    def test_scraped_at_auto_set(self):
        """scraped_at should be auto-populated by default."""
        h = Headline(title="Test", url="https://x.com", source="X")
        assert h.scraped_at is not None
        assert isinstance(h.scraped_at, datetime)


# ---------------------------------------------------------------------------
# HeadlineScraper tests
# ---------------------------------------------------------------------------

class TestHeadlineScraper:
    """Tests for the HeadlineScraper class."""

    def test_source_name_extraction(self):
        """_source_name() should strip prefixes and return uppercase name."""
        scraper = HeadlineScraper()
        assert scraper._source_name("https://feeds.bbci.co.uk/news/rss.xml") == "BBCI"
        assert scraper._source_name("https://rss.nytimes.com/rss/homepage.xml") == "NYTIMES"

    def test_parse_feed_returns_headlines(self):
        """_parse_feed() should correctly parse a valid RSS XML string."""
        scraper = HeadlineScraper()
        headlines = scraper._parse_feed(SAMPLE_RSS, "https://example.com/rss")
        assert len(headlines) == 2
        assert headlines[0].title == "AI Breakthrough Announced"
        assert headlines[1].title == "Climate Summit 2026"

    def test_parse_feed_strips_html_from_summary(self):
        """Summaries with HTML tags should have tags stripped."""
        rss_with_html = SAMPLE_RSS.replace(
            "A new AI model achieves SOTA results.",
            "<p>A new <b>AI</b> model achieves <em>SOTA</em> results.</p>",
        )
        scraper = HeadlineScraper()
        headlines = scraper._parse_feed(rss_with_html, "https://example.com/rss")
        assert "<p>" not in headlines[0].summary
        assert "<b>"  not in headlines[0].summary

    @patch("src.scraper.requests.Session.get")
    def test_fetch_with_retry_returns_text_on_success(self, mock_get):
        """_fetch_with_retry() should return response text on 200 OK."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = SAMPLE_RSS
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        scraper = HeadlineScraper()
        result = scraper._fetch_with_retry("https://example.com/rss")
        assert result == SAMPLE_RSS

    @patch("src.scraper.requests.Session.get")
    def test_fetch_with_retry_returns_none_on_failure(self, mock_get):
        """_fetch_with_retry() should return None after all retries fail."""
        import requests as req
        mock_get.side_effect = req.exceptions.ConnectionError("Network error")

        scraper = HeadlineScraper()
        # Patch config to speed up test (no actual sleep)
        with patch("src.scraper.time.sleep"):
            with patch("src.scraper.config") as mock_cfg:
                mock_cfg.max_retries = 2
                mock_cfg.request_timeout = 5
                mock_cfg.user_agent = "test"
                result = scraper._fetch_with_retry("https://broken-url.com")
        assert result is None


# ---------------------------------------------------------------------------
# RobotsChecker tests
# ---------------------------------------------------------------------------

class TestRobotsChecker:
    """Tests for the RobotsChecker class."""

    @patch("src.scraper.RobotFileParser.read")
    @patch("src.scraper.RobotFileParser.can_fetch", return_value=True)
    def test_allowed_url(self, mock_can_fetch, mock_read):
        """is_allowed() should return True when robots.txt permits."""
        checker = RobotsChecker()
        result = checker.is_allowed("https://example.com/page")
        assert result is True

    @patch("src.scraper.RobotFileParser.read")
    @patch("src.scraper.RobotFileParser.can_fetch", return_value=False)
    def test_blocked_url(self, mock_can_fetch, mock_read):
        """is_allowed() should return False when robots.txt blocks."""
        checker = RobotsChecker()
        result = checker.is_allowed("https://blocked-site.com/private")
        assert result is False
