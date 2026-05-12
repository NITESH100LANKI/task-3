"""
test_filter.py
--------------
Unit tests for the HeadlineFilter class.

Run with:  pytest tests/ -v
"""

import pytest
from datetime import datetime

from src.scraper import Headline
from src.filter import HeadlineFilter


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def headlines():
    return [
        Headline(title="AI beats chess champion", url="https://a.com/1", source="BBC",     summary="Deep learning success"),
        Headline(title="Climate deal reached",    url="https://a.com/2", source="NYTIMES", summary="Paris accord update"),
        Headline(title="AI in healthcare",        url="https://a.com/3", source="BBC",     summary="Hospitals adopt AI"),
        Headline(title="Stock market hits record",url="https://a.com/4", source="REUTERS", summary="Dow Jones rises"),
        Headline(title="AI beats chess champion", url="https://a.com/1", source="BBC",     summary="Duplicate entry"),  # duplicate URL
    ]


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestHeadlineFilter:

    def test_by_keyword_filters_correctly(self, headlines):
        """Only headlines containing 'AI' should be returned."""
        result = HeadlineFilter(headlines).by_keyword("AI").get()
        assert all("AI" in h.title or "AI" in h.summary for h in result)
        assert len(result) == 3  # includes duplicate

    def test_by_keyword_case_insensitive(self, headlines):
        """Keyword search should ignore case."""
        result = HeadlineFilter(headlines).by_keyword("climate").get()
        assert len(result) == 1
        assert result[0].title == "Climate deal reached"

    def test_by_keyword_no_match(self, headlines):
        """Non-existent keyword should return empty list."""
        result = HeadlineFilter(headlines).by_keyword("UFO").get()
        assert result == []

    def test_by_keyword_empty_string_returns_all(self, headlines):
        """Empty keyword should not filter anything."""
        result = HeadlineFilter(headlines).by_keyword("").get()
        assert len(result) == 5

    def test_by_source_filters_correctly(self, headlines):
        """Only BBC headlines should be returned."""
        result = HeadlineFilter(headlines).by_source("BBC").get()
        assert all(h.source == "BBC" for h in result)

    def test_by_source_case_insensitive(self, headlines):
        """Source filter should be case-insensitive."""
        result = HeadlineFilter(headlines).by_source("bbc").get()
        assert len(result) == 3  # 2 originals + 1 duplicate

    def test_deduplicate_removes_duplicate_urls(self, headlines):
        """Duplicate URLs should be removed."""
        result = HeadlineFilter(headlines).deduplicate().get()
        urls = [h.url for h in result]
        assert len(urls) == len(set(urls))  # all unique
        assert len(result) == 4

    def test_limit_restricts_count(self, headlines):
        """limit(2) should return exactly 2 headlines."""
        result = HeadlineFilter(headlines).limit(2).get()
        assert len(result) == 2

    def test_chaining_filters(self, headlines):
        """Multiple filters should chain correctly."""
        result = (
            HeadlineFilter(headlines)
            .deduplicate()
            .by_keyword("AI")
            .by_source("BBC")
            .get()
        )
        assert all("AI" in h.title for h in result)
        assert all(h.source == "BBC" for h in result)
        assert len(result) == 2  # 'AI beats chess' + 'AI in healthcare'
