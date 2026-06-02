"""Tests for the Notion integration module."""

from midyear.integrations.notion import NotionReport, fetch_notion_report

_REQUIRED_SECTIONS = [
    "Things We Are Watching",
    "Updates Since Last Review",
    "What Needs a Decision This Year",
]


def test_fetch_notion_report_returns_model() -> None:
    """fetch_notion_report should return a NotionReport instance."""
    report = fetch_notion_report()
    assert isinstance(report, NotionReport)


def test_raw_content_is_non_empty() -> None:
    """raw_content should contain at least 500 characters of prose."""
    report = fetch_notion_report()
    assert len(report.raw_content) >= 500


def test_sections_contains_required_keys() -> None:
    """sections dict should contain the three mandatory section headings."""
    report = fetch_notion_report()
    for key in _REQUIRED_SECTIONS:
        assert key in report.sections, f"Missing section: {key!r}"


def test_each_section_has_non_empty_content() -> None:
    """Each required section should have non-empty body text."""
    report = fetch_notion_report()
    for key in _REQUIRED_SECTIONS:
        assert report.sections[key].strip(), f"Section {key!r} has empty content"


def test_watching_section_mentions_concentration() -> None:
    """The 'Things We Are Watching' section must reference concentration risk."""
    report = fetch_notion_report()
    assert "concentration" in report.sections["Things We Are Watching"].lower()


def test_decisions_section_mentions_bonds() -> None:
    """The 'What Needs a Decision This Year' section must reference bonds."""
    report = fetch_notion_report()
    assert "bonds" in report.sections["What Needs a Decision This Year"].lower()
