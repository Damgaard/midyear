from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    anthropic_api_key: SecretStr | None = None
    log_level: str = "INFO"
    mock_llm: bool = True
    use_local_llm: bool = False
    llm_model: str = "claude-haiku-4-5-20251001"
