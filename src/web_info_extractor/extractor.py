import codecs

import requests

from .models import ExtractionResult
from .parsing import parse_html

DEFAULT_TIMEOUT = 10.0


class FetchError(Exception):
    """Raised when fetching a web page fails."""


def _declared_charset(response: requests.Response) -> str | None:
    """Return the charset declared in the Content-Type header, if present."""
    content_type = response.headers.get(
        "Content-Type", response.headers.get("content-type", "")
    )
    if not isinstance(content_type, str):
        return None
    for parameter in content_type.split(";")[1:]:
        name, separator, value = parameter.partition("=")
        if separator and name.strip().lower() == "charset":
            charset = value.strip().strip("\"'").strip()
            return charset or None
    return None


def _detected_encoding(response: requests.Response) -> str | None:
    """Return a valid detected encoding, or None when detection is unavailable."""
    try:
        detected = response.apparent_encoding
    except (AttributeError, LookupError, TypeError, ValueError):
        return None
    if not isinstance(detected, str) or not detected:
        return None
    try:
        codecs.lookup(detected)
    except LookupError:
        return None
    return detected


def _decode_response(response: requests.Response) -> str:
    """Decode response text using a declared charset or detected encoding."""
    declared = _declared_charset(response)
    if declared is not None:
        response.encoding = declared
    else:
        detected = _detected_encoding(response)
        if detected is not None:
            response.encoding = detected
    return response.text


class WebInfoExtractor:
    """Fetch a web page with requests and extract its title and links."""

    def __init__(
        self,
        session: requests.Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._session = session if session is not None else requests.Session()
        self._timeout = timeout

    def fetch_html(self, url: str) -> str:
        """Fetch the HTML content of url, raising FetchError on failure."""
        try:
            response = self._session.get(url, timeout=self._timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise FetchError(f"Failed to fetch {url}: {exc}") from exc
        return _decode_response(response)

    def extract(self, url: str) -> ExtractionResult:
        """Fetch url and extract its title and unique HTTP(S) links."""
        return parse_html(self.fetch_html(url), base_url=url)
