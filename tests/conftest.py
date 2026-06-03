import os

import pytest

_ALLOW_LIVE = os.getenv("ALLOW_LIVE_LLM_CALLS", "false").lower() == "true"

require_live_llm = pytest.mark.skipif(
    not _ALLOW_LIVE,
    reason="Set ALLOW_LIVE_LLM_CALLS=true to run live LLM tests",
)


@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure all tests run with required environment variables set."""
    if not _ALLOW_LIVE:
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-api-key")
