"""Application settings, loaded from environment / .env file."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Bitunix (only required for live execution)
    bitunix_api_key: str = ""
    bitunix_api_secret: str = ""

    # Telegram
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    # Runtime: "paper" or "live"
    trading_mode: str = "paper"

    # n8n
    n8n_webhook_url: str = ""


settings = Settings()
