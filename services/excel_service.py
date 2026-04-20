"""Excel file service for handling workbook operations."""
from io import BytesIO
from pathlib import Path

import requests
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from PIL import Image as PILImage

from libraries.config import (
    DATA_SHEET,
    FILES_OUTPUT_PATH,
    HEADER_DATA_SHEET,
    IMAGE_SHEET,
    IMAGES_PATH,
    WORKBOOK_PATH,
)
from libraries.logging_file import logger
from models.article import Article


class ExcelService:
    """Service for handling Excel workbook operations."""

    def __init__(self):
        """Initialize Excel service with workbook."""
        logger.info("Initializing ExcelService.")
        self.workbook = Workbook()
        self.data_sheet = self.workbook.active
        self.data_sheet.title = DATA_SHEET
        self.data_sheet.append(HEADER_DATA_SHEET)
        self.image_sheet = self.workbook.create_sheet(title=IMAGE_SHEET)
        self.image_count = 0
        logger.info("ExcelService initialized.")

    def add_article(self, article: Article) -> None:
        """
        Add article to Excel workbook.

        Args:
            article: Article object to add
        """
        self.data_sheet.append(article.to_list())
        if article.image_url != "N/A":
            self.save_image(article.image_url, article.index or self.image_count + 1)

    def add_articles(self, articles: list[Article]) -> None:
        """
        Add multiple articles to Excel workbook.

        Args:
            articles: List of Article objects
        """
        for article in articles:
            self.add_article(article)

    def save_image(self, image_url: str, index: int) -> None:
        """
        Download and save image to Excel.

        Args:
            image_url: URL of the image to download
            index: Index number for the image
        """
        try:
            response = requests.get(image_url, timeout=40)
            response.raise_for_status()
            img = PILImage.open(BytesIO(response.content))
            img_path = f"{IMAGES_PATH}{index}.png"
            FILES_OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
            img.save(img_path)

            img_cell = self.image_sheet.cell(row=index, column=1)
            img_cell.value = f"Image {index}"
            img_anchor = Image(img_path)
            self.image_sheet.add_image(img_anchor, f"B{index}")
            self.image_count = index
            logger.info(f"Saved image {index}.")
        except Exception as e:
            logger.error(f"Error downloading or saving image {index}: {e}")

    def save(self, file_path: Path = None) -> None:  # type: ignore[assignment]
        """
        Save workbook to file.

        Args:
            file_path: Optional custom file path (defaults to WORKBOOK_PATH)
        """
        file_path = file_path or WORKBOOK_PATH
        file_path.parent.mkdir(parents=True, exist_ok=True)
        self.workbook.save(file_path)
        logger.info(f"Workbook saved to {file_path}")
