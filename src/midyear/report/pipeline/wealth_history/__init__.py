"""Wealth history pipeline: Fetch → Clean → Validate.

Source: Google Sheets annual ledger + Notion family bio (for validation context).
"""

from pydantic import BaseModel

from midyear.common.settings import Settings
from midyear.report.pipeline.wealth_history.clean import CleanWealthRow, run_clean
from midyear.report.pipeline.wealth_history.fetch import WealthHistoryFetchResult, run_fetch
from midyear.report.pipeline.wealth_history.validate import ValidationResult, run_validate

__all__ = [
    "CleanWealthRow",
    "WealthHistoryFetchResult",
    "WealthHistoryResult",
    "ValidationResult",
    "run_wealth_history_pipeline",
]


class WealthHistoryResult(BaseModel):
    """Output of the wealth history pipeline.

    Attributes:
        rows: Cleaned annual wealth records ready for use.
        validation: LLM sanity-check outcome.

    """

    rows: list[CleanWealthRow]
    validation: ValidationResult


def run_wealth_history_pipeline(settings: Settings) -> WealthHistoryResult:
    """Execute all wealth history pipeline stages and return validated output.

    Args:
        settings: Application settings (API key required when ``mock_llm`` is ``False``).

    Returns:
        A ``WealthHistoryResult`` with cleaned rows and the validation verdict.

    """
    fetched = run_fetch()
    rows = run_clean(fetched.wealth_history)
    validation = run_validate(rows, fetched.family_bio, settings)
    if not validation.passed:
        validation = run_validate(rows, fetched.family_bio, settings)
        if not validation.passed:
            raise ValueError(f"Wealth history validation failed after retry: {validation.explanation}")
    return WealthHistoryResult(rows=rows, validation=validation)
