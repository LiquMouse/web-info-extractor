import pytest

from web_info_extractor import ExtractionResult


def test_extraction_result_defaults_to_no_links():
    result = ExtractionResult(title="No links")

    assert result.links == []
    assert result.link_count == 0


@pytest.mark.parametrize(
    ("links", "expected"),
    [
        ([], 0),
        (["https://example.com/"], 1),
        (["https://a.example/", "https://b.example/"], 2),
    ],
)
def test_link_count_matches_links(links, expected):
    result = ExtractionResult(title="Page", links=links)

    assert result.link_count == expected
