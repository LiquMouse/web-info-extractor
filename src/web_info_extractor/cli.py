import sys

from .extractor import FetchError, WebInfoExtractor
from .models import ExtractionResult


def format_result(result: ExtractionResult) -> str:
    """Format an extraction result for terminal output."""
    lines = [f"Title: {result.title}", f"Links: {result.link_count}"]
    lines.extend(f"- {link}" for link in result.links)
    return "\n".join(lines)


def main() -> None:
    """Prompt for a URL and print the extracted title and links."""
    url = input("URL: ").strip()
    try:
        result = WebInfoExtractor().extract(url)
    except FetchError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print(format_result(result))
