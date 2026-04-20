"""Data extraction service for parsing HTML content."""

from bs4 import BeautifulSoup

from libraries.locators import (
    RESULT_AUTHORS_CLASS,
    RESULT_DATE_CLASS,
    RESULT_DESCRIPTION_CLASS,
    RESULT_IMAGE_CLASS,
    RESULT_REGION_CLASS,
    RESULT_TITLE_CLASS,
)
from libraries.logging_file import logger
from models.article import Article


class DataExtractionService:
    """Service for extracting data from HTML content."""

    @staticmethod
    def extract_articles(html_content: str) -> list[Article]:
        """
        Extract articles from HTML content.

        Args:
            html_content: HTML content to parse

        Returns:
            List[Article]: List of extracted articles
        """
        logger.info("Extracting articles from HTML content.")
        soup = BeautifulSoup(html_content, "html.parser")

        search_results_container = soup.find("ol", {"data-testid": "search-results"})
        if not search_results_container:
            logger.error("Search results container not found")
            return []
        li_elements = search_results_container.find_all("li", class_="css-1l4w6pd")  # type: ignore[union-attr]
        articles = []
        for index, li in enumerate(li_elements, start=1):
            try:
                date = (
                    li.find("span", class_=RESULT_DATE_CLASS).text
                    if li.find("span", class_=RESULT_DATE_CLASS)
                    else "N/A"
                )
                region = (
                    li.find("p", class_=RESULT_REGION_CLASS).text
                    if li.find("p", class_=RESULT_REGION_CLASS)
                    else "N/A"
                )
                title = (
                    li.find("h4", class_=RESULT_TITLE_CLASS).text
                    if li.find("h4", class_=RESULT_TITLE_CLASS)
                    else "N/A"
                )
                description = (
                    li.find("p", class_=RESULT_DESCRIPTION_CLASS).text
                    if li.find("p", class_=RESULT_DESCRIPTION_CLASS)
                    else "N/A"
                )
                authors = (
                    li.find("p", class_=RESULT_AUTHORS_CLASS).text
                    if li.find("p", class_=RESULT_AUTHORS_CLASS)
                    else "N/A"
                )
                image_element = li.find("img", class_=RESULT_IMAGE_CLASS)
                image_url = image_element["src"] if image_element else "N/A"
                article = Article(
                    date=date,
                    region=region,
                    title=title,
                    description=description,
                    authors=authors,
                    image_url=image_url,
                    index=index,
                )
                articles.append(article)
                logger.debug(f"Extracted article {index}: {title}")
            except Exception as e:
                logger.error(f"Error extracting article {index}: {e}")
                continue
        logger.info(f"Extracted {len(articles)} articles.")
        return articles
