import pytest

import web_info_extractor.cli as cli_module
from web_info_extractor import ExtractionResult, FetchError, format_result, main


def test_format_result_with_links():
    result = ExtractionResult(
        title="Example Page",
        links=["https://example.com/", "https://example.com/about"],
    )

    assert format_result(result) == (
        "Title: Example Page\n"
        "Links: 2\n"
        "- https://example.com/\n"
        "- https://example.com/about"
    )


def test_format_result_without_links():
    result = ExtractionResult(title="Empty Page")

    assert format_result(result) == "Title: Empty Page\nLinks: 0"


def test_main_prints_formatted_result(monkeypatch, capsys):
    result = ExtractionResult(
        title="Example Page",
        links=["https://example.com/a", "https://example.com/b"],
    )
    extracted_urls = []

    class FakeExtractor:
        def extract(self, url):
            extracted_urls.append(url)
            return result

    prompts = []

    def fake_input(prompt):
        prompts.append(prompt)
        return "  https://example.com/start  "

    monkeypatch.setattr(cli_module, "WebInfoExtractor", FakeExtractor)
    monkeypatch.setattr("builtins.input", fake_input)

    main()

    assert prompts == ["URL: "]
    assert extracted_urls == ["https://example.com/start"]
    captured = capsys.readouterr()
    assert captured.out == (
        "Title: Example Page\n"
        "Links: 2\n"
        "- https://example.com/a\n"
        "- https://example.com/b\n"
    )
    assert captured.err == ""


def test_main_reports_fetch_error_and_exits(monkeypatch, capsys):
    error = FetchError("Failed to fetch https://example.com/: down")

    class FakeExtractor:
        def extract(self, url):
            raise error

    monkeypatch.setattr(cli_module, "WebInfoExtractor", FakeExtractor)
    monkeypatch.setattr("builtins.input", lambda prompt: "https://example.com/")

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    assert exc_info.value.__cause__ is error
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Error: {error}\n"
