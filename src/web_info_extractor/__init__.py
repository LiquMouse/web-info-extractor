from .models import ExtractionResult
from .parsing import parse_html
from .extractor import FetchError, WebInfoExtractor
from .cli import format_result, main

__all__ = [
    "ExtractionResult",
    "FetchError",
    "WebInfoExtractor",
    "format_result",
    "main",
    "parse_html",
]
