"""Assets pipeline: Fetch → Clean → Validate.

Source: Asset register (current individual holdings) + Notion family bio (for validation context).
"""

from pydantic import BaseModel

from midyear.common.settings import Settings
from midyear.report.pipeline.assets.clean import CleanAsset, run_clean
from midyear.report.pipeline.assets.fetch import AssetsFetchResult, run_fetch
from midyear.report.pipeline.assets.validate import ValidationResult, run_validate

__all__ = [
    "AssetsResult",
    "AssetsFetchResult",
    "CleanAsset",
    "ValidationResult",
    "run_assets_pipeline",
]


class AssetsResult(BaseModel):
    """Output of the assets pipeline.

    Attributes:
        assets: Cleaned individual holdings ready for use.
        validation: LLM sanity-check outcome.

    """

    assets: list[CleanAsset]
    validation: ValidationResult


def run_assets_pipeline(settings: Settings) -> AssetsResult:
    """Execute all assets pipeline stages and return validated output.

    Args:
        settings: Application settings (API key required when ``mock_llm`` is ``False``).

    Returns:
        An ``AssetsResult`` with cleaned assets and the validation verdict.

    """
    fetched = run_fetch()
    assets = run_clean(fetched.asset_register)
    validation = run_validate(assets, fetched.family_bio, settings)
    if not validation.passed:
        validation = run_validate(assets, fetched.family_bio, settings)
        if not validation.passed:
            raise ValueError(f"Assets validation failed after retry: {validation.explanation}")
    return AssetsResult(assets=assets, validation=validation)
