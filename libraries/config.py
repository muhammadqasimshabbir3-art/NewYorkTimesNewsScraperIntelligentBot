"""Configuration constants and settings for the New York Times automation bot."""
import os
from pathlib import Path


class Config:
    """Configuration class for the automation bot."""

    # Browser settings
    BROWSER_URL: str = os.getenv("BROWSER_URL", "https://www.nytimes.com")
    BROWSER_HEADLESS: bool = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
    BROWSER_TIMEOUT: int = int(os.getenv("BROWSER_TIMEOUT", "30"))

    # Excel settings
    DATA_SHEET: str = "Data"
    IMAGE_SHEET: str = "Image"
    HEADER_DATA_SHEET: list[str] = [
        "Date",
        "Region",
        "Title",
        "Description",
        "Authors",
        "Image URL",
    ]

    # Output paths
    OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "output"))
    WORKBOOK_PATH: Path = OUTPUT_DIR / "search_results.xlsx"
    FILES_OUTPUT_PATH: Path = OUTPUT_DIR / "download_images"
    IMAGES_PATH: Path = FILES_OUTPUT_PATH / "image_"
    LOG_FILE_PATH: Path = OUTPUT_DIR / "bot_task_log.log"

    # Search settings
    DEFAULT_SEARCH_QUERY: str = os.getenv("SEARCH_QUERY", "Pakistan Political news")
    DEFAULT_SORT_OPTION: str = os.getenv("SORT_OPTION", "2")  # 1=best, 2=newest, 3=oldest
    DEFAULT_DATE_RANGE_SELECTION: int = int(os.getenv("DATE_RANGE_SELECTION", "4"))

    # Integration settings
    JIRA_PROJECT_KEY: str = os.getenv("JIRA_PROJECT_KEY", "AUTO")
    SHAREPOINT_REPORT_FOLDER: str = os.getenv("SHAREPOINT_REPORT_FOLDER", "Reports")

    @classmethod
    def initialize_directories(cls) -> None:
        """Initialize output directories."""
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.FILES_OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


# Initialize directories on import
Config.initialize_directories()

# Backward compatibility - export as module-level constants
BROWSER_URL = Config.BROWSER_URL
DATA_SHEET = Config.DATA_SHEET
IMAGE_SHEET = Config.IMAGE_SHEET
HEADER_DATA_SHEET = Config.HEADER_DATA_SHEET
OUTPUT_DIR = Config.OUTPUT_DIR
WORKBOOK_PATH = Config.WORKBOOK_PATH
FILES_OUTPUT_PATH = Config.FILES_OUTPUT_PATH
IMAGES_PATH = Config.IMAGES_PATH
LOG_FILE_PATH = Config.LOG_FILE_PATH
DEFAULT_SEARCH_QUERY = Config.DEFAULT_SEARCH_QUERY
DEFAULT_SORT_OPTION = Config.DEFAULT_SORT_OPTION
DEFAULT_DATE_RANGE_SELECTION = Config.DEFAULT_DATE_RANGE_SELECTION
