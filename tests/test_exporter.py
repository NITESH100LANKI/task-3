"""
test_exporter.py
----------------
Unit tests for the HeadlineExporter class.

Run with:  pytest tests/ -v
"""

import json
import os
import tempfile

import pytest
import pandas as pd

from src.scraper import Headline
from src.exporter import HeadlineExporter
from src import config as cfg


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def headlines():
    return [
        Headline(title="Test Headline 1", url="https://a.com/1", source="BBC",  summary="Summary 1"),
        Headline(title="Test Headline 2", url="https://a.com/2", source="TEST", summary="Summary 2"),
    ]


@pytest.fixture
def temp_output_dir(tmp_path, monkeypatch):
    """Redirect exports to a temporary directory during tests."""
    monkeypatch.setattr(cfg.config, "output_dir", str(tmp_path))
    return tmp_path


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestHeadlineExporter:

    def test_to_csv_creates_file(self, headlines, temp_output_dir):
        """to_csv() should create a CSV file in the output directory."""
        exporter = HeadlineExporter(headlines)
        path = exporter.to_csv()
        assert os.path.isfile(path)
        assert path.endswith(".csv")

    def test_to_csv_correct_row_count(self, headlines, temp_output_dir):
        """CSV should have the same number of rows as input headlines."""
        exporter = HeadlineExporter(headlines)
        path = exporter.to_csv()
        df = pd.read_csv(path)
        assert len(df) == len(headlines)

    def test_to_csv_has_required_columns(self, headlines, temp_output_dir):
        """CSV should contain all required columns."""
        exporter = HeadlineExporter(headlines)
        path = exporter.to_csv()
        df = pd.read_csv(path)
        for col in ["title", "url", "source", "published", "summary", "scraped_at"]:
            assert col in df.columns

    def test_to_json_creates_file(self, headlines, temp_output_dir):
        """to_json() should create a valid JSON file."""
        exporter = HeadlineExporter(headlines)
        path = exporter.to_json()
        assert os.path.isfile(path)
        assert path.endswith(".json")

    def test_to_json_is_valid_json(self, headlines, temp_output_dir):
        """The exported JSON should be parseable and contain correct data."""
        exporter = HeadlineExporter(headlines)
        path = exporter.to_json()
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert isinstance(data, list)
        assert len(data) == len(headlines)
        assert data[0]["title"] == "Test Headline 1"

    def test_to_csv_empty_list_returns_empty_string(self, temp_output_dir):
        """Exporting an empty list to CSV should return empty string."""
        exporter = HeadlineExporter([])
        path = exporter.to_csv()
        assert path == ""

    def test_export_all_returns_dict(self, headlines, temp_output_dir, monkeypatch):
        """export_all() should return a dict with csv and json keys."""
        monkeypatch.setattr(cfg.config, "export_csv", True)
        monkeypatch.setattr(cfg.config, "export_json", True)
        exporter = HeadlineExporter(headlines)
        result = exporter.export_all()
        assert "csv"  in result
        assert "json" in result
        assert result["csv"].endswith(".csv")
        assert result["json"].endswith(".json")
