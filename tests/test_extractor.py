from unittest.mock import Mock

import pytest
import requests

import web_info_extractor.extractor as extractor_module
from web_info_extractor import ExtractionResult, FetchError, WebInfoExtractor


def _make_response(
    html: str,
    *,
    content_type: str,
    encoding: str,
    body_encoding: str,
) -> requests.Response:
    response = requests.Response()
    response.status_code = 200
    response.headers["Content-Type"] = content_type
    response.encoding = encoding
    response._content = html.encode(body_encoding)
    return response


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
    session.get.assert_called_once_with("https://example.com/broken", timeout=2.5)


def test_extract_decodes_utf8_when_response_has_no_charset():
    html = (
        '<html><head><meta charset="utf-8">'
        "<title>北京科技大学教务处</title></head>"
        '<body><a href="/tztg">通知公告</a></body></html>'
    )
    response = _make_response(
        html,
        content_type="text/html",
        encoding="ISO-8859-1",
        body_encoding="utf-8",
    )
    session = Mock()
    session.get.return_value = response

    result = WebInfoExtractor(session=session).extract(
        "https://jwc.ustb.edu.cn/tztg/index.htm"
    )

    assert result.title == "北京科技大学教务处"
    assert result.links == ["https://jwc.ustb.edu.cn/tztg"]
    assert response.encoding == "utf-8"


def test_extract_keeps_explicit_charset_from_header():
    html = "<html><head><title>北京科技大学教务处</title></head></html>"
    response = _make_response(
        html,
        content_type="text/html; charset=gbk",
        encoding="gbk",
        body_encoding="gbk",
    )
    session = Mock()
    session.get.return_value = response

    result = WebInfoExtractor(session=session).extract("https://example.com/gbk")

    assert result.title == "北京科技大学教务处"
    assert response.encoding == "gbk"


@pytest.mark.parametrize(
    ("content_type", "expected_encoding"),
    [
        ("text/html; foo", "utf-8"),
        ("text/html; boundary=x", "utf-8"),
        ("text/html; charset=", "utf-8"),
        ('text/html; CHARSET="gbk"', "gbk"),
    ],
)
def test_fetch_html_handles_content_type_parameters(content_type, expected_encoding):
    html = "<html><head><title>北京</title></head></html>"
    body_encoding = "utf-8" if expected_encoding == "utf-8" else "gbk"
    response = _make_response(
        html,
        content_type=content_type,
        encoding="ISO-8859-1" if body_encoding == "utf-8" else "gbk",
        body_encoding=body_encoding,
    )
    session = Mock()
    session.get.return_value = response

    result = WebInfoExtractor(session=session).extract("https://example.com/")

    assert result.title == "北京"
    assert response.encoding == expected_encoding


@pytest.mark.parametrize("detected_encoding", [None, ""])
def test_fetch_html_falls_back_when_detection_is_unavailable(
    monkeypatch, detected_encoding
):
    response = _make_response(
        "<html><head><title>Café</title></head></html>",
        content_type="text/html",
        encoding="ISO-8859-1",
        body_encoding="latin-1",
    )
    session = Mock()
    session.get.return_value = response
    monkeypatch.setattr(
        requests.Response,
        "apparent_encoding",
        property(lambda self: detected_encoding),
    )

    html = WebInfoExtractor(session=session).fetch_html("https://example.com/")

    assert "<title>Café</title>" in html
    assert response.encoding == "ISO-8859-1"


def test_fetch_html_falls_back_when_detected_encoding_is_invalid(monkeypatch):
    response = _make_response(
        "<html><head><title>Café</title></head></html>",
        content_type="text/html",
        encoding="ISO-8859-1",
        body_encoding="latin-1",
    )
    session = Mock()
    session.get.return_value = response
    monkeypatch.setattr(
        requests.Response,
        "apparent_encoding",
        property(lambda self: "not-a-real-encoding"),
    )

    html = WebInfoExtractor(session=session).fetch_html("https://example.com/")

    assert "<title>Café</title>" in html
    assert response.encoding == "ISO-8859-1"


def test_fetch_html_falls_back_when_response_lacks_detection():
    response = Mock(spec=["headers", "raise_for_status", "encoding", "text"])
    response.headers = {"Content-Type": "text/html"}
    response.encoding = "ISO-8859-1"
    response.text = "<title>Fallback</title>"
    session = Mock()
    session.get.return_value = response

    html = WebInfoExtractor(session=session).fetch_html("https://example.com/")

    assert html == "<title>Fallback</title>"
    assert response.encoding == "ISO-8859-1"
