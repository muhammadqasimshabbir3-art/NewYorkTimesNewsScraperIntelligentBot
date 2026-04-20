"""
Unit tests for libraries.config module.
"""
import os
from pathlib import Path
from unittest.mock import patch

from libraries import config


class TestConfig:
    """Test cases for configuration constants."""

    def test_browser_url_default(self):
        """Test default browser URL."""
        assert config.BROWSER_URL == "https://www.nytimes.com"

    @patch.dict(os.environ, {"BROWSER_URL": "https://test.com"})
    def test_browser_url_from_env(self):
        """Test browser URL from environment variable."""
        # Reload config to pick up env var
        import importlib

        importlib.reload(config)
        assert config.BROWSER_URL == "https://test.com"

    def test_data_sheet(self):
        """Test data sheet name."""
        assert config.DATA_SHEET == "Data"

    def test_image_sheet(self):
        """Test image sheet name."""
        assert config.IMAGE_SHEET == "Image"

    def test_header_data_sheet(self):
        """Test header data sheet structure."""
        expected_headers = ["Date", "Region", "Title", "Description", "Authors", "Image URL"]
        assert config.HEADER_DATA_SHEET == expected_headers

    def test_output_dir_is_path(self):
        """Test that OUTPUT_DIR is a Path object."""
        assert isinstance(config.OUTPUT_DIR, Path)

    def test_workbook_path(self):
        """Test workbook path structure."""
        assert config.WORKBOOK_PATH == config.OUTPUT_DIR / "search_results.xlsx"

    def test_files_output_path(self):
        """Test files output path structure."""
        assert config.FILES_OUTPUT_PATH == config.OUTPUT_DIR / "download_images"

    def test_images_path(self):
        """Test images path structure."""
        assert config.IMAGES_PATH == config.FILES_OUTPUT_PATH / "image_"

    def test_log_file_path(self):
        """Test log file path structure."""
        assert config.LOG_FILE_PATH == config.OUTPUT_DIR / "bot_task_log.log"

    def test_default_search_query(self):
        """Test default search query."""
        assert config.DEFAULT_SEARCH_QUERY == "Pakistan Political news"

    @patch.dict(os.environ, {"SEARCH_QUERY": "Test Query"})
    def test_search_query_from_env(self):
        """Test search query from environment variable."""
        import importlib

        importlib.reload(config)
        assert config.DEFAULT_SEARCH_QUERY == "Test Query"

    def test_default_sort_option(self):
        """Test default sort option."""
        assert config.DEFAULT_SORT_OPTION == "2"

    def test_default_date_range_selection(self):
        """Test default date range selection."""
        assert isinstance(config.DEFAULT_DATE_RANGE_SELECTION, int)
        assert config.DEFAULT_DATE_RANGE_SELECTION == 4
