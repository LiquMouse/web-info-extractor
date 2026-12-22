import requests

from .models import ExtractionResult
from .parsing import parse_html

DEFAULT_TIMEOUT = 10.0


class FetchError(Exception):
    """Raised when fetching a web page fails."""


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
        return response.text

    def extract(self, url: str) -> ExtractionResult:
        """Fetch url and extract its title and unique HTTP(S) links."""
        return parse_html(self.fetch_html(url), base_url=url)
