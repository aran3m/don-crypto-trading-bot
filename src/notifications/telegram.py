"""Telegram notifier.

Sends trade notifications to the user. For the confirmation flow, the actual
inline-keyboard handling is orchestrated via n8n; this module covers direct
notifications from the bot itself.
"""
from __future__ import annotations

import httpx

from src.config.settings import settings


class TelegramNotifier:
    def __init__(self, token: str | None = None, chat_id: str | None = None) -> None:
        self._token = token or settings.telegram_bot_token
        self._chat_id = chat_id or settings.telegram_chat_id

    @property
    def enabled(self) -> bool:
        return bool(self._token and self._chat_id)

    def send(self, text: str) -> None:
        """Send a plain-text message. No-op if not configured."""
        if not self.enabled:
            return
        url = f"https://api.telegram.org/bot{self._token}/sendMessage"
        httpx.post(url, json={"chat_id": self._chat_id, "text": text}, timeout=10)
