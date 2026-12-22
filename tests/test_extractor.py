from unittest.mock import Mock

import pytest
import requests

import web_info_extractor.extractor as extractor_module
from web_info_extractor import ExtractionResult, FetchError, WebInfoExtractor


def test_extract_uses_injected_session_and_passes_timeout():
    response = Mock()
    response.text = (
        '<title>Docs</title><a href="/guide">Guide</a>'
        '<a href="https://other.example/x">Other</a>'
    )
    session = Mock()
    session.get.return_value = response

    extractor = WebInfoExtractor(session=session, timeout=3.5)
    result = extractor.extract("https://example.com/docs/page.html")

    session.get.assert_called_once_with(
        "https://example.com/docs/page.html", timeout=3.5
    )
    response.raise_for_status.assert_called_once_with()
    assert result == ExtractionResult(
        title="Docs",
        links=[
            "https://example.com/guide",
            "https://other.example/x",
        ],
    )


def test_default_constructor_creates_requests_session(monkeypatch):
    response = Mock()
    response.text = "<title>Default</title>"
    session = Mock()
    session.get.return_value = response
    session_factory = Mock(return_value=session)
    monkeypatch.setattr(extractor_module.requests, "Session", session_factory)

    extractor = WebInfoExtractor()
    result = extractor.extract("https://example.com/")

    session_factory.assert_called_once_with()
    session.get.assert_called_once_with("https://example.com/", timeout=10.0)
    assert result.title == "Default"


def test_fetch_html_wraps_request_exception_and_keeps_cause():
    error = requests.Timeout("timed out")
    session = Mock()
    session.get.side_effect = error
    extractor = WebInfoExtractor(session=session)

    with pytest.raises(FetchError) as exc_info:
        extractor.fetch_html("https://example.com/page")

    assert str(exc_info.value) == (
        "Failed to fetch https://example.com/page: timed out"
    )
    assert exc_info.value.__cause__ is error
    session.get.assert_called_once_with("https://example.com/page", timeout=10.0)


def test_fetch_html_wraps_raise_for_status_error():
    error = requests.HTTPError("500 Server Error")
    response = Mock()
    response.raise_for_status.side_effect = error
    session = Mock()
    session.get.return_value = response
    extractor = WebInfoExtractor(session=session, timeout=2.5)

    with pytest.raises(FetchError) as exc_info:
        extractor.fetch_html("https://example.com/broken")

    assert str(exc_info.value) == (
        "Failed to fetch https://example.com/broken: 500 Server Error"
    )
    assert exc_info.value.__cause__ is error
    session.get.assert_called_once_with(
        "https://example.com/broken", timeout=2.5
    )
