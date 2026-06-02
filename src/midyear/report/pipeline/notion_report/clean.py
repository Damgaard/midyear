"""Stage 2 — Clean: deterministically extract the three presentation sections.

Finds "Things We Are Watching", "Updates Since Last Review", and
"What Needs a Decision This Year" by exact H2 heading match. Raises
``ValueError`` if any required section is absent or empty — the downstream
inference stage depends on all three being present.
"""

from pydantic import BaseModel

from midyear.integrations.notion import NotionReport

_REQUIRED_SECTIONS = (
    "Things We Are Watching",
    "Updates Since Last Review",
    "What Needs a Decision This Year",
)


class ExtractedSections(BaseModel):
    """The three presentation-relevant section bodies from the Notion report.

    Attributes:
        things_watching: Raw body text of the "Things We Are Watching" section.
        updates: Raw body text of the "Updates Since Last Review" section.
        decisions: Raw body text of the "What Needs a Decision This Year" section.

    """

    things_watching: str
    updates: str
    decisions: str


def run_clean(report: NotionReport) -> ExtractedSections:
    """Extract the three required sections from the Notion report.

    Args:
        report: Parsed Notion report from the fetch stage.

    Returns:
        An ``ExtractedSections`` with the raw body text of each section.

    Raises:
        ValueError: If a required section heading is missing from the document.
        ValueError: If a required section is present but has an empty body.

    """
    missing = [h for h in _REQUIRED_SECTIONS if h not in report.sections]
    if missing:
        raise ValueError(
            f"Notion report is missing required section(s): {missing}. Available sections: {list(report.sections)}",
        )

    empty = [h for h in _REQUIRED_SECTIONS if not report.sections[h].strip()]
    if empty:
        raise ValueError(f"Required section(s) are present but empty: {empty}")

    return ExtractedSections(
        things_watching=report.sections["Things We Are Watching"],
        updates=report.sections["Updates Since Last Review"],
        decisions=report.sections["What Needs a Decision This Year"],
    )
