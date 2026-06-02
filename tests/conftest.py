import pytest


@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure all tests run with required environment variables set."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-api-key")
