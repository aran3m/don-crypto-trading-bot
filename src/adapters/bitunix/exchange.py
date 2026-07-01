"""Bitunix production exchange adapter (LIVE execution).

This is intentionally left as a stub for the final phase. It will implement the
`IExchange` port against Bitunix's private REST API (signed with api-key + nonce
+ timestamp + double SHA-256). Do NOT wire this up until paper trading is proven.

Docs: https://www.bitunix.com/api-docs/futures/common/introduction.html
"""
from __future__ import annotations

from src.core.models import Candle, Position, Signal, Timeframe


class BitunixExchange:
    """Live adapter. Not implemented yet (paper trading comes first)."""

    def __init__(self, api_key: str, api_secret: str) -> None:
        self._api_key = api_key
        self._api_secret = api_secret

    def get_candles(self, symbol: str, timeframe: Timeframe, limit: int = 200) -> list[Candle]:
        raise NotImplementedError("Live Bitunix adapter not implemented yet")

    def get_price(self, symbol: str) -> float:
        raise NotImplementedError("Live Bitunix adapter not implemented yet")

    def get_balance(self) -> float:
        raise NotImplementedError("Live Bitunix adapter not implemented yet")

    def open_position(self, signal: Signal, quantity: float) -> Position:
        raise NotImplementedError("Live Bitunix adapter not implemented yet")

    def close_position(self, position: Position, price: float | None = None) -> Position:
        raise NotImplementedError("Live Bitunix adapter not implemented yet")

    def get_open_positions(self) -> list[Position]:
        raise NotImplementedError("Live Bitunix adapter not implemented yet")
