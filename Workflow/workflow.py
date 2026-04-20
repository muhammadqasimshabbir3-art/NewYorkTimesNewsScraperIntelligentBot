"""
Workflow class for New York Times automation process.
Contains the main business logic for data extraction.
"""
from RPA.Browser.Selenium import Selenium

from libraries.config import OUTPUT_DIR, WORKBOOK_PATH
from libraries.exceptions import AutomationException
from libraries.logging_file import logger
from libraries.sites.nytimes.nytimes_site import NewYorkTimesSite
from models.search_result import SearchResult
from services.data_extraction_service import DataExtractionService
from services.excel_service import ExcelService


class NewYorkTimesWorkflow:
    """Workflow class for automating New York Times search and data extraction."""

    def __init__(self):
        """Initialize the workflow with browser and services."""
        logger.info("Initializing NewYorkTimesWorkflow class.")
        self.browser = Selenium()
        self.site = NewYorkTimesSite(self.browser)
        self.excel_service = ExcelService()
        self.data_extraction_service = DataExtractionService()
        self.saved_files = []
        logger.info("Workflow initialized.")

    def execute(self) -> dict:
        """
        Execute the complete workflow.

        Returns:
            dict: Dictionary with execution results including saved file paths
        """
        logger.info("Starting workflow execution.")
        try:
            # Open site
            self.site.open_site()
            # Perform search and filtering
            self.site.perform_search()
            self.site.select_sorting()
            self.site.select_date_range()
            self.site.select_section_category()
            self.site.select_type_category()
            self.site.click_show_more()
            self.site.wait_for_search_results()

            # Extract data
            page_source = self.site.get_page_source()
            articles = self.data_extraction_service.extract_articles(page_source)
            if not articles:
                logger.warning("No articles extracted from page.")
                return {
                    "success": False,
                    "articles_count": 0,
                    "saved_files": [],
                    "message": "No articles extracted",
                }
            # Save to Excel
            logger.info("Saving data to Excel file...")
            self.excel_service.add_articles(articles)
            self.excel_service.save()
            # Track saved files
            self.saved_files.append(WORKBOOK_PATH)
            # Get all image files
            images_dir = OUTPUT_DIR / "download_images"
            if images_dir.exists():
                image_files = list(images_dir.glob("*.png"))
                self.saved_files.extend(image_files)
                logger.info(f"Saved {len(image_files)} image files")
            # Create search result model
            search_result = SearchResult(
                articles=articles, total_count=len(articles), search_query="Pakistan Political news"
            )

            logger.info(f"Data saved successfully. Extracted {len(articles)} articles.")
            logger.info(f"Saved files: {len(self.saved_files)} files")

            return {
                "success": True,
                "articles_count": len(articles),
                "saved_files": [str(f) for f in self.saved_files],
                "excel_file": str(WORKBOOK_PATH),
                "output_dir": str(OUTPUT_DIR),
                "search_result": search_result,
            }
        except AutomationException as e:
            logger.error(f"Automation error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in workflow: {e}")
            raise AutomationException(f"Workflow execution failed: {e}") from e
