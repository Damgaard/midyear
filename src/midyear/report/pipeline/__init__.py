"""Four-stage data pipeline: Fetch → Clean → (LLM Inference) → Validate.

Stages
------
fetch   Pull raw data from external sources (mocked integrations).
clean   Deterministic normalisation — strip noise columns, reorder fields.
infer   LLM extraction / summarisation (not required for wealth history).
validate LLM sanity-check against the family bio before the data reaches humans.
"""

from pydantic import BaseModel

from midyear.common.settings import Settings
from midyear.report.pipeline.clean import CleanWealthRow, run_clean
from midyear.report.pipeline.fetch import FetchResult, run_fetch
from midyear.report.pipeline.validate import ValidationResult, run_validate

__all__ = [
    "CleanWealthRow",
    "FetchResult",
    "PipelineResult",
    "ValidationResult",
    "run_pipeline",
]


class PipelineResult(BaseModel):
    """Result of a complete pipeline run.

    Attributes:
        rows: Cleaned annual wealth records ready for use.
        validation: LLM sanity-check outcome.

    """

    rows: list[CleanWealthRow]
    validation: ValidationResult


def run_pipeline(settings: Settings) -> PipelineResult:
    """Execute all pipeline stages and return the validated output.

    Args:
        settings: Application settings (API key required for validation).

    Returns:
        A ``PipelineResult`` with cleaned rows and the validation verdict.

    """
    fetched = run_fetch()
    rows = run_clean(fetched.wealth_history)
    validation = run_validate(rows, fetched.family_bio, settings)
    return PipelineResult(rows=rows, validation=validation)
