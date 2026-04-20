"""
Selenium locators for New York Times website elements.
Uses proper Selenium By classes for better maintainability and type safety.
"""

from selenium.webdriver.common.by import By


class Locator:
    """Wrapper class for Selenium locators with By strategy and value."""

    def __init__(self, by: By, value: str):
        """
        Initialize locator.

        Args:
            by: Selenium By strategy (By.XPATH, By.CSS_SELECTOR, etc.)
            value: Locator value
        """
        self.by = by
        self.value = value

    def __str__(self) -> str:
        """Return locator value as string for RPA Framework compatibility."""
        return self.value

    def __repr__(self) -> str:
        """Return string representation."""
        return f"Locator(by={self.by}, value='{self.value}')"

    def to_tuple(self) -> tuple[By, str]:
        """Convert to tuple format (by, value) for Selenium WebDriver."""
        return (self.by, self.value)


# Search related locators
SEARCH_BUTTON = Locator(By.XPATH, "//button[@data-testid='search-button']")
SEARCH_INPUT = Locator(By.XPATH, "//input[@data-testid='search-input']")
SUBMIT_BUTTON = Locator(By.XPATH, "//button[@data-testid='search-submit']")

# Date range locators
DATE_RANGE_DROPDOWN = Locator(By.XPATH, "//button[@data-testid='search-date-dropdown-a']")
DATE_RANGE_OPTIONS = Locator(By.XPATH, "//ul[contains(@class, 'css-vh8n2n')]//li")
START_DATE_INPUT = Locator(By.XPATH, "//input[@data-testid='DateRange-startDate']")
END_DATE_INPUT = Locator(By.XPATH, "//input[@data-testid='DateRange-endDate']")

# Category and filter locators
CATEGORY_TYPE_OPTIONS = Locator(By.XPATH, "//ul[@data-testid='multi-select-dropdown-list']//li")
CATEGORY_SECTION_OPTIONS = Locator(By.XPATH, "//ul[@data-testid='multi-select-dropdown-list']//li")

# Action locators
SHOW_MORE_BUTTON = Locator(By.XPATH, "//button[@data-testid='search-show-more-button']")
SORT_BY_SELECT = Locator(By.XPATH, "//select[@data-testid='SearchForm-sortBy']")

# Search results locators
SEARCH_RESULTS_CONTAINER = Locator(By.CSS_SELECTOR, "ol[data-testid='search-results']")
SEARCH_RESULT_ITEM = Locator(By.CSS_SELECTOR, "ol[data-testid='search-results'] li.css-1l4w6pd")

# Individual result element locators (for BeautifulSoup parsing, kept as strings)
RESULT_DATE_CLASS = "css-17ubb9w"
RESULT_REGION_CLASS = "css-myxawk"
RESULT_TITLE_CLASS = "css-nsjm9t"
RESULT_DESCRIPTION_CLASS = "css-16nhkrn"
RESULT_AUTHORS_CLASS = "css-1engk30"
RESULT_IMAGE_CLASS = "css-rq4mmj"

# Backward compatibility - keeping old names as properties that return strings
SEARCH_BUTTON_SELECTOR_XPATH = SEARCH_BUTTON.value
SEARCH_INPUT_SELECTOR_XPATH = SEARCH_INPUT.value
SUBMIT_BUTTON_SELECTOR_XPATH = SUBMIT_BUTTON.value
DATE_RANGE_DROPDOWN_SELECTOR_XPATH = DATE_RANGE_DROPDOWN.value
DATE_RANGE_OPTIONS_LOCATOR_XPATH = DATE_RANGE_OPTIONS.value
START_DATE_INPUT_SELECTOR_XPATH = START_DATE_INPUT.value
END_DATE_INPUT_SELECTOR_XPATH = END_DATE_INPUT.value
CATEGORY_TYPE_SELECTOR_XPATH = CATEGORY_TYPE_OPTIONS.value
SELECT_CATEGORY_SECTION_XPATH = CATEGORY_SECTION_OPTIONS.value
SHOW_MORE_BUTTON_SELECTOR_XPATH = SHOW_MORE_BUTTON.value
SORT_BY_SELECTOR_XPATH = SORT_BY_SELECT.value
