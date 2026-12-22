import pytest

from web_info_extractor import parse_html

BASE_URL = "https://example.com/docs/page.html"


def test_parse_html_extracts_title_and_unique_links_in_first_seen_order():
    html = """
    <html>
      <head><title>  Example Page  </title></head>
      <body>
        <a href="/docs">Docs</a>
        <a href="https://other.example/start">Other</a>
        <a href="/docs">Duplicate</a>
        <a href="http://plain.example/path">Plain HTTP</a>
        <a href=" //cdn.example.com/app.js ">CDN</a>
        <a href="../guide">Guide</a>
        <a href="https://other.example/start">Duplicate again</a>
        <a href="mailto:test@example.com">Mail</a>
        <a href="javascript:alert(1)">JS</a>
        <a href="">Empty</a>
        <a href="   ">Blank</a>
        <a href="http:///no-host">No host</a>
        <a href="http://[::1">Malformed</a>
      </body>
    </html>
    """

    result = parse_html(html, base_url=BASE_URL)

    assert result.title == "Example Page"
    assert result.links == [
        "https://example.com/docs",
        "https://other.example/start",
        "http://plain.example/path",
        "https://cdn.example.com/app.js",
        "https://example.com/guide",
    ]
    assert result.link_count == 5


def test_parse_html_returns_empty_title_when_title_missing():
    html = "<html><body><p>No title here</p></body></html>"

    result = parse_html(html, base_url=BASE_URL)

    assert result.title == ""
    assert result.links == []
    assert result.link_count == 0


def test_parse_html_returns_empty_title_when_title_is_blank():
    html = "<html><head><title>   </title></head><body></body></html>"

    result = parse_html(html, base_url=BASE_URL)

    assert result.title == ""


def test_parse_html_returns_no_links_when_no_valid_href_exists():
    html = """
    <a>No href</a>
    <a href="">Empty</a>
    <a href="   ">Blank</a>
    <a href="mailto:user@example.com">Mail</a>
    <a href="javascript:alert(1)">JS</a>
    <a href="http:///missing-host">No host</a>
    <a href="http://[::1">Malformed</a>
    """

    result = parse_html(html, base_url=BASE_URL)

    assert result.links == []
    assert result.link_count == 0


@pytest.mark.parametrize(
    ("base_url", "expected_prefix"),
    [
        ("http://example.com/dir/page.html", "http://"),
        ("https://example.com/dir/page.html", "https://"),
    ],
)
def test_parse_html_resolves_relative_and_protocol_relative_links(
    base_url, expected_prefix
):
    html = """
    <a href="next.html">Relative</a>
    <a href="//cdn.example.net/app.js">Protocol relative</a>
    <a href="/root">Root relative</a>
    <a href="http://plain.example/a">HTTP</a>
    <a href="https://secure.example/b">HTTPS</a>
    """

    result = parse_html(html, base_url)

    assert result.links == [
        f"{expected_prefix}example.com/dir/next.html",
        f"{expected_prefix}cdn.example.net/app.js",
        f"{expected_prefix}example.com/root",
        "http://plain.example/a",
        "https://secure.example/b",
    ]


def test_parse_html_ignores_links_when_base_url_is_malformed():
    result = parse_html('<a href="/docs">Docs</a>', "https://[invalid")

    assert result.title == ""
    assert result.links == []
