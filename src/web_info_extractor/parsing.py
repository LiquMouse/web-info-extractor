from typing import cast
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from .models import ExtractionResult

_ALLOWED_SCHEMES = frozenset({"http", "https"})


def _normalize_link(base_url: str, href: str) -> str | None:
    """Resolve href against base_url and keep only valid HTTP(S) links."""
    cleaned = href.strip()
    if not cleaned:
        return None
    try:
        absolute = urljoin(base_url, cleaned)
        parts = urlsplit(absolute)
    except ValueError:
        return None
    if parts.scheme.lower() not in _ALLOWED_SCHEMES or not parts.netloc:
        return None
    return absolute


def parse_html(html: str, base_url: str) -> ExtractionResult:
    """Extract the page title and unique HTTP(S) links from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag is not None else ""

    links: list[str] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = cast(str, anchor.get("href"))
        absolute = _normalize_link(base_url, href)
        if absolute is None or absolute in seen:
            continue
        seen.add(absolute)
        links.append(absolute)

    return ExtractionResult(title=title, links=links)
