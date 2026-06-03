"""Notion integration module for the midyear report generator.

Loads and parses the mock Notion export representing the family office's
dense internal midyear report written for the first-generation principals.
"""

from pathlib import Path

from pydantic import BaseModel

_MOCK_PATH = Path(__file__).parent / "mock_data" / "notion_report.md"


class NotionReport(BaseModel):
    """Parsed representation of a Notion page export.

    Attributes:
        title: The page title extracted from the first H1 heading.
        last_updated: ISO date string for when the report was last updated.
        raw_content: The full markdown text of the page.
        sections: Mapping from H2 section heading to that section's body text.

    """

    title: str
    last_updated: str
    raw_content: str
    sections: dict[str, str]


def _get_notion_sections(markdown: str) -> dict[str, str]:
    """Split markdown text into sections keyed by H2 heading.

    Args:
        markdown: The full markdown text to parse.

    Returns:
        A dict mapping each H2 heading (without the leading ``## ``) to the
        body text that follows it, stripped of leading and trailing whitespace.

    """
    sections: dict[str, str] = {}
    current_heading: str | None = None
    current_lines: list[str] = []

    for line in markdown.splitlines():
        if line.startswith("## "):
            if current_heading is not None:
                sections[current_heading] = "\n".join(current_lines).strip()
            current_heading = line[3:].strip()
            current_lines = []
        else:
            if current_heading is not None:
                current_lines.append(line)

    if current_heading is not None:
        sections[current_heading] = "\n".join(current_lines).strip()

    return sections


def _extract_last_updated(markdown: str) -> str:
    """Extract the ISO date from a ``**Last Updated:** YYYY-MM-DD`` line.

    Args:
        markdown: The full markdown text to search.

    Returns:
        The date string if found, or an empty string if the pattern is absent.

    """
    for line in markdown.splitlines():
        if line.startswith("**Last Updated:**"):
            return line.split("**Last Updated:**", 1)[1].strip()
    return ""


def _extract_title(markdown: str) -> str:
    """Extract the page title from the first H1 heading.

    Args:
        markdown: The full markdown text to search.

    Returns:
        The title text if found, or an empty string if no H1 is present.

    """
    for line in markdown.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def fetch_notion_report() -> NotionReport:
    """Load and parse the mock Notion report from disk.

    Reads the bundled markdown file that simulates a Notion export of the
    family office's internal midyear report, then splits it into named
    sections and returns a validated ``NotionReport`` model.

    Returns:
        A ``NotionReport`` containing the full raw content and a dict of
        parsed sections keyed by H2 heading.

    Raises:
        FileNotFoundError: If the mock data file cannot be found.

    """
    raw_content = _MOCK_PATH.read_text(encoding="utf-8")
    title = _extract_title(raw_content)
    last_updated = _extract_last_updated(raw_content)
    sections = _get_notion_sections(raw_content)

    return NotionReport(
        title=title,
        last_updated=last_updated,
        raw_content=raw_content,
        sections=sections,
    )
