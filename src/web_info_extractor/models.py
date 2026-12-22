from dataclasses import dataclass, field


@dataclass
class ExtractionResult:
    """Extracted title and unique HTTP(S) links from a web page."""

    title: str
    links: list[str] = field(default_factory=list)

    @property
    def link_count(self) -> int:
        """Return the number of unique valid links."""
        return len(self.links)
