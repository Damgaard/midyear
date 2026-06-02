"""Notion integration for the family client profile document.

Provides a mock implementation that reads the family bio from a local
markdown file simulating a Notion page export.
"""

from pathlib import Path

from pydantic import BaseModel

_MOCK_PATH = Path(__file__).parent / "mock_data" / "family_bio.md"

_SECTION_TO_FIELD: dict[str, str] = {
    "Family": "family",
    "Wealth 2025": "wealth_2025",
    "Origin": "origin",
    "Start of Fortune": "start_of_fortune",
    "Intent": "intent",
    "Target Above Inflation": "target_above_inflation_pct",
}


class FamilyBio(BaseModel):
    """Structured client profile extracted from the family's Notion bio page.

    Attributes:
        family: Family name.
        wealth_2025: Approximate total wealth as of 2025 (free-form string, e.g. "180 Billion").
        origin: Country of origin.
        start_of_fortune: How the primary wealth was created.
        intent: High-level wealth management intent.
        target_above_inflation_pct: Long-term target return above inflation (e.g. "5%").

    """

    family: str
    wealth_2025: str
    origin: str
    start_of_fortune: str
    intent: str
    target_above_inflation_pct: str


def fetch_family_bio() -> FamilyBio:
    """Load and parse the mock family bio from the Notion export on disk.

    Returns:
        A ``FamilyBio`` instance populated from the markdown section values.

    Raises:
        FileNotFoundError: If the mock data file cannot be found.
        KeyError: If a required section heading is missing from the document.

    """
    markdown = _MOCK_PATH.read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    current_heading: str | None = None
    current_lines: list[str] = []

    for line in markdown.splitlines():
        if line.startswith("## "):
            if current_heading is not None:
                sections[current_heading] = "\n".join(current_lines).strip()
            current_heading = line[3:].strip()
            current_lines = []
        elif current_heading is not None:
            current_lines.append(line)

    if current_heading is not None:
        sections[current_heading] = "\n".join(current_lines).strip()

    fields = {field: sections[heading] for heading, field in _SECTION_TO_FIELD.items()}
    return FamilyBio.model_validate(fields)
