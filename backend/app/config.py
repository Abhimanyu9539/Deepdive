"""All settings in one place. Values come from `.env`; anything not set there uses the default below."""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND = Path(__file__).parent.parent  # the backend folder, so it works wherever you run from


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # a key left blank in .env counts as missing
        extra="ignore",  # other names in .env are fine
    )

    # Keys. SecretStr hides the value if it is ever printed.
    open_router_api_key: SecretStr | None = None
    tavily_api_key: SecretStr | None = None

    # Models, all reached through OpenRouter with one key.
    # The checker is a different model from the writer, so it is less likely to repeat its mistakes.
    writer_model: str = "anthropic/claude-sonnet-5.6"
    checker_model: str = "anthropic/claude-haiku-5.5"
    embedding_model: str = "openai/text-embedding-3-small"
    embedding_size: int = 1536

    # Addresses and folders
    open_router_url: str = "https://openrouter.ai/api/v1"
    qdrant_url: str = "http://localhost:6333"
    mlflow_url: str = "http://localhost:5000"
    data_dir: Path = BACKEND / "data"


settings = Settings()
