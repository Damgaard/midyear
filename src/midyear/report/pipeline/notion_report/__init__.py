"""Notion report pipeline: Fetch → Clean → Infer → Validate.

Source: Full internal Notion midyear report.
Extracts "Things We Are Watching", "Updates Since Last Review", and
"What Needs a Decision This Year" as structured presentation copy.
"""

from pydantic import BaseModel

from midyear.common.settings import Settings
from midyear.report.pipeline.notion_report.clean import ExtractedSections, run_clean
from midyear.report.pipeline.notion_report.fetch import NotionFetchResult, run_fetch
from midyear.report.pipeline.notion_report.infer import (
    DecisionItem,
    InferredPoints,
    UpdateItem,
    WatchItem,
    run_infer,
)
from midyear.report.pipeline.notion_report.validate import ValidationResult, run_validate

__all__ = [
    "DecisionItem",
    "ExtractedSections",
    "InferredPoints",
    "NotionFetchResult",
    "NotionReportResult",
    "UpdateItem",
    "ValidationResult",
    "WatchItem",
    "run_notion_report_pipeline",
]


class NotionReportResult(BaseModel):
    """Output of the Notion report pipeline.

    Attributes:
        watching: Extracted watch items, ordered by descending severity.
        updates: Extracted update items, most consequential first.
        decisions: Extracted decision items, ordered by urgency.
        validation: LLM copy-quality check outcome.

    """

    watching: list[WatchItem]
    updates: list[UpdateItem]
    decisions: list[DecisionItem]
    validation: ValidationResult


def run_notion_report_pipeline(settings: Settings) -> NotionReportResult:
    """Execute all Notion report pipeline stages and return validated output.

    Args:
        settings: Application settings (API key required when ``mock_llm`` is ``False``).

    Returns:
        A ``NotionReportResult`` with structured presentation copy and the validation verdict.

    """
    fetched = run_fetch()
    sections = run_clean(fetched.report)
    points = run_infer(sections, settings)
    validation = run_validate(points, settings)
    if not validation.passed:
        validation = run_validate(points, settings)
        if not validation.passed:
            raise ValueError(f"Notion copy validation failed after retry: {validation.explanation}")
    return NotionReportResult(
        watching=points.watching,
        updates=points.updates,
        decisions=points.decisions,
        validation=validation,
    )
