"""Stage 1 — Fetch: pull the full midyear Notion report from the mocked integration."""

from pydantic import BaseModel

from midyear.integrations.notion import NotionReport, fetch_notion_report


class NotionFetchResult(BaseModel):
    """Raw data retrieved from the Notion integration.

    Attributes:
        report: The full parsed Notion midyear report.

    """

    report: NotionReport


def run_fetch() -> NotionFetchResult:
    """Fetch the full midyear Notion report from the mocked integration.

    Returns:
        A ``NotionFetchResult`` wrapping the parsed report.

    """
    return NotionFetchResult(report=fetch_notion_report())
