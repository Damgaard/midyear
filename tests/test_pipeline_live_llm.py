"""Live LLM integration tests — requires ALLOW_LIVE_LLM_CALLS=true to run."""

from midyear.common.settings import Settings
from midyear.integrations.assets import fetch_asset_register
from midyear.integrations.family_bio import fetch_family_bio
from midyear.report.pipeline.assets.clean import run_clean
from midyear.report.pipeline.assets.validate import run_validate

from .conftest import require_live_llm


@require_live_llm
def test_assets_validate_live_llm_passes() -> None:
    settings = Settings(mock_llm=False, use_local_llm=False)
    register = fetch_asset_register()
    bio = fetch_family_bio()
    assets = run_clean(register)
    result = run_validate(assets, bio, settings)
    assert result.passed
    assert len(result.explanation) > 0
