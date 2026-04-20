"""Search result data model."""
from dataclasses import dataclass

from models.article import Article


@dataclass
class SearchResult:
    """Represents a search result containing multiple articles."""

    articles: list[Article]
    total_count: int
    search_query: str

    def __len__(self) -> int:
        """Return the number of articles."""
        return len(self.articles)

    def __iter__(self):
        """Make SearchResult iterable."""
        return iter(self.articles)
