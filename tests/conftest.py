"""
Pytest configuration and shared fixtures.
"""
from pathlib import Path
from unittest.mock import Mock

import pytest


@pytest.fixture
def mock_browser():
    """Mock Selenium browser instance."""
    browser = Mock()
    browser.find_elements = Mock(return_value=[])
    browser.find_element = Mock(return_value=Mock())
    browser.click_button_when_visible = Mock()
    browser.input_text = Mock()
    browser.wait_until_element_is_visible = Mock()
    browser.click_element = Mock()
    browser.click_element_when_visible = Mock()
    browser.select_from_list_by_value = Mock()
    browser.get_source = Mock(return_value="<html></html>")
    browser.open_browser = Mock()
    return browser


@pytest.fixture
def mock_config():
    """Mock configuration for testing."""

    class MockConfig:
        BROWSER_URL = "https://www.nytimes.com"
        DATA_SHEET = "Data"
        IMAGE_SHEET = "Image"
        HEADER_DATA_SHEET = ["Date", "Region", "Title", "Description", "Authors", "Image URL"]
        WORKBOOK_PATH = Path("/tmp/test_output/search_results.xlsx")
        FILES_OUTPUT_PATH = Path("/tmp/test_output/download_images")
        IMAGES_PATH = Path("/tmp/test_output/download_images/image_")
        DEFAULT_SEARCH_QUERY = "Test Query"
        DEFAULT_SORT_OPTION = "2"
        DEFAULT_DATE_RANGE_SELECTION = 4

    return MockConfig()


@pytest.fixture
def temp_directory(tmp_path):
    """Create a temporary directory for tests."""
    return tmp_path
