"""Article data model."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Article:
    """Represents a New York Times article."""

    date: str
    region: str
    title: str
    description: str
    authors: str
    image_url: str
    index: Optional[int] = None

    def to_list(self) -> list:
        """Convert article to list format for Excel."""
        return [self.date, self.region, self.title, self.description, self.authors, self.image_url]

    def __str__(self) -> str:
        """String representation of article."""
        return f"Article(title='{self.title}', date='{self.date}', region='{self.region}')"
