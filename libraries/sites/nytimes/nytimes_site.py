"""New York Times site automation handler."""
import time
from typing import Optional, cast

from RPA.Browser.Selenium import Selenium
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys

from libraries.config import (
    BROWSER_URL,
    DEFAULT_DATE_RANGE_SELECTION,
    DEFAULT_SEARCH_QUERY,
    DEFAULT_SORT_OPTION,
)
from libraries.exceptions import BrowserException, SearchException
from libraries.locators import (
    CATEGORY_SECTION_OPTIONS,
    CATEGORY_TYPE_OPTIONS,
    DATE_RANGE_DROPDOWN,
    DATE_RANGE_OPTIONS,
    END_DATE_INPUT,
    SEARCH_BUTTON,
    SEARCH_INPUT,
    SEARCH_RESULTS_CONTAINER,
    SHOW_MORE_BUTTON,
    SORT_BY_SELECT,
    START_DATE_INPUT,
    SUBMIT_BUTTON,
    Locator,
)
from libraries.logging_file import logger
from libraries.utils import get_user_dates


class NewYorkTimesSite:
    """Handler for New York Times website automation."""

    def __init__(self, browser: Selenium):
        """
        Initialize NYTimes site handler.

        Args:
            browser: Selenium browser instance
        """
        self.browser = browser
        logger.info("NewYorkTimesSite initialized.")

    def open_site(self) -> None:
        """Open New York Times website in headless Chrome."""
        try:
            logger.info(f"Opening browser to {BROWSER_URL}")
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--headless=new")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-setuid-sandbox")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-software-rasterizer")
            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-features=TranslateUI,VizDisplayCompositor")
            chrome_options.add_argument("--disable-ipc-flooding-protection")
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_argument("--disable-infobars")
            chrome_options.add_argument("--disable-logging")
            chrome_options.add_argument("--log-level=3")
            chrome_options.add_argument("--silent")
            self.browser.open_browser(
                BROWSER_URL,
                browser="chrome",
                options=chrome_options,
            )
            logger.info("Browser opened successfully in headless mode.")
            # Handle cookie consent popup if present
            self.handle_cookie_consent()
        except Exception as e:
            raise BrowserException(f"Failed to open browser: {e}") from e

    def handle_cookie_consent(self) -> None:
        """Handle cookie consent popup by clicking 'Accept all' button."""
        try:
            logger.info("Checking for cookie consent popup...")
            time.sleep(3)
            accept_button_id = "fides-accept-all-button"
            try:
                button_found = self.browser.execute_javascript(
                    f"return document.getElementById('{accept_button_id}') !== null;"
                )
                if button_found:
                    logger.info("Cookie consent button found, clicking via JavaScript...")
                    # Click using JavaScript to bypass overlay interception
                    self.browser.execute_javascript(
                        f"document.getElementById('{accept_button_id}').click();"
                    )
                    logger.info("Cookie consent popup accepted successfully via JavaScript.")

                    # Wait for overlay to disappear with retries
                    max_wait = 10.0 # Maximum wait time in seconds
                    wait_interval = 0.5
                    waited = 0.0
                    overlay_gone = False

                    while waited < max_wait:
                        overlay_gone = self.browser.execute_javascript(
                            "return document.querySelector('.fides-modal-overlay') === null;"
                        )
                        if overlay_gone:
                            logger.info("Cookie consent overlay removed successfully.")
                            break
                        time.sleep(wait_interval)
                        waited += wait_interval

                    if not overlay_gone:
                        logger.warning("Overlay still present, attempting to remove it directly...")
                        # Try to remove overlay directly via JavaScript
                        self.browser.execute_javascript(
                            "var overlay = document.querySelector('.fides-modal-overlay'); "
                            "if (overlay) overlay.remove();"
                        )
                        time.sleep(1)
                else:
                    logger.info("Cookie consent popup not found.")
            except Exception as e:
                logger.warning(f"JavaScript click failed: {e}, trying direct click...")
                # Fallback: try direct click
                try:
                    self.browser.wait_until_element_is_visible(f"id:{accept_button_id}", timeout=5)
                    self.browser.click_button_when_visible(f"id:{accept_button_id}")
                    logger.info("Cookie consent popup accepted successfully via direct click.")
                    time.sleep(3)
                    # Try to remove overlay if still present
                    try:
                        self.browser.execute_javascript(
                            "var overlay = document.querySelector('.fides-modal-overlay'); "
                            "if (overlay) overlay.remove();"
                        )
                    except Exception:
                        pass
                except Exception:
                    logger.info("Cookie consent popup not found or already handled.")
        except Exception as e:
            logger.warning(f"Could not handle cookie consent popup: {e}. Continuing anyway...")

    def perform_search(self, search_query: Optional[str] = None) -> None:
        """
        Perform search on New York Times website.

        Args:
            search_query: Search query string (defaults to DEFAULT_SEARCH_QUERY)
        """
        try:
            logger.info("Starting search.")
            search_query = search_query or DEFAULT_SEARCH_QUERY
            time.sleep(5)  # Waiting for the page to load
            self.browser.click_button_when_visible(str(SEARCH_BUTTON))
            self.browser.input_text(str(SEARCH_INPUT), search_query)
            self.browser.click_button_when_visible(str(SUBMIT_BUTTON))
            logger.info("Search completed.")
        except Exception as e:
            raise SearchException(f"Failed to perform search: {e}") from e

    def select_date_range(self) -> None:
        """Select date range for search results."""
        try:
            logger.info("Selecting date range.")
            self.browser.wait_until_element_is_visible(str(DATE_RANGE_DROPDOWN), timeout=15)
            self.browser.click_button_when_visible(str(DATE_RANGE_DROPDOWN))
            logger.info("Date range dropdown opened.")
            date_range_options = self.browser.find_elements(str(DATE_RANGE_OPTIONS))
            date_range_names = [option.text for option in date_range_options]
            logger.info(f"Available Date Range options: {date_range_names}")
            selection = DEFAULT_DATE_RANGE_SELECTION
            if 1 <= selection <= len(date_range_options):
                self.browser.click_element(date_range_options[selection - 1])
                selected_option_text = date_range_names[selection - 1]
                logger.info(f"Selected date range: {selected_option_text}")
            else:
                raise SearchException("Invalid date range selection.")

            if "Specific Dates" in selected_option_text:
                # Create a dummy object for get_user_dates compatibility
                dummy_obj = type("obj", (object,), {"numbers": []})()
                start_date, end_date = get_user_dates(dummy_obj)
                self.browser.input_text(str(START_DATE_INPUT), start_date)
                self.browser.input_text(str(END_DATE_INPUT), end_date)
                end_date_input_element = self.browser.find_element(str(END_DATE_INPUT))
                end_date_input_element.send_keys(Keys.RETURN)
                logger.info(f"Selected specific date range from {start_date} to {end_date}.")
        except Exception as e:
            if isinstance(e, SearchException):
                raise
            raise SearchException(f"Failed to select date range: {e}") from e

    def select_category(self, label_text: str, list_locator: Locator) -> None:
        """
        Select category from dropdown.

        Args:
            label_text: Label text for the category type
            list_locator: Locator object for the category list
        """
        try:
            logger.info(f"Selecting category: {label_text}")
            self.browser.click_element_when_visible(f"//label[text()='{label_text}']")
            categories = self.browser.find_elements(str(list_locator))
            category_names = [cat.text for cat in categories]
            logger.info(f"Available {label_text} categories: {category_names}")
            category_option_list = [1]
            for index in category_option_list:
                if 1 <= index <= len(categories):
                    self.browser.click_element(categories[index - 1])
                    logger.info(f"Selected category: {category_names[index - 1]}")
                else:
                    logger.error(f"Invalid category index: {index}")
        except Exception as e:
            raise SearchException(f"Failed to select category {label_text}: {e}") from e

    def select_section_category(self) -> None:
        """Select section category."""
        logger.info("Selecting section category.")
        self.select_category("Type", CATEGORY_TYPE_OPTIONS)

    def select_type_category(self) -> None:
        """Select type category."""
        logger.info("Selecting type category.")
        self.select_category("Section", CATEGORY_SECTION_OPTIONS)

    def click_show_more(self) -> None:
        logger.info("Clicking 'Show More' button.")
        previous_height = 0  # store last page height
        while True:
            btn = None
            try:
                btn = self.browser.find_element(str(SHOW_MORE_BUTTON))
            except Exception:
                btn = None
            if btn:
                logger.info("Show More button found, clicking...")
                self.browser.click_element(btn)
                time.sleep(2)
                continue
            self.browser.execute_javascript("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = self.browser.execute_javascript("return document.body.scrollHeight")
            if new_height == previous_height:
                logger.info("Reached end of page. No more Show More button found.")
                break
            previous_height = new_height
        # Wait a bit more for all results to load
        time.sleep(2)

    def wait_for_search_results(self) -> None:
        """Wait for search results container to be visible and loaded."""
        try:
            logger.info("Waiting for search results to load...")
            self.browser.wait_until_element_is_visible(str(SEARCH_RESULTS_CONTAINER), timeout=30)
            # Wait a bit more for dynamic content to fully load
            time.sleep(2)
            logger.info("Search results container is visible.")
        except Exception as e:
            logger.warning(f"Search results container not found or timeout: {e}")
            # Try to continue anyway - maybe results are already loaded
            time.sleep(2)

    def select_sorting(self) -> None:
        """Select sorting option for search results."""
        try:
            logger.info("Selecting sorting option.")
            sorting_options = {"1": "best", "2": "newest", "3": "oldest"}
            choice = DEFAULT_SORT_OPTION
            if choice in sorting_options:
                self.browser.select_from_list_by_value(str(SORT_BY_SELECT), sorting_options[choice])
                logger.info(f"Selected {sorting_options[choice]} sorting.")
            else:
                raise SearchException("Invalid sort option selected.")
        except Exception as e:
            if isinstance(e, SearchException):
                raise
            raise SearchException(f"Failed to select sorting: {e}") from e

    def get_page_source(self) -> str:
        """
        Get the current page source safely with MyPy-compliant typing.

        Returns:
            str: HTML content of the current page
        """
        try:
            page_source = cast(str, self.browser.get_source())
            return page_source
        except Exception as e:
            raise BrowserException(f"Failed to get page source: {e}") from e
