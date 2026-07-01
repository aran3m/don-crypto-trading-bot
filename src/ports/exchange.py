"""Abstract exchange port.

The core (strategies + risk management) depends ONLY on this interface,
never on a concrete exchange. Adapters (paper simulator, Bitunix, ...)
implement it. This is the seam that keeps the execution backend swappable.
"""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from src.core.models import Candle, Position, Signal, Timeframe


@runtime_checkable
class IExchange(Protocol):
    """Everything the core needs from an execution/data backend."""

    def get_candles(
        self, symbol: str, timeframe: Timeframe, limit: int = 200
    ) -> list[Candle]:
        """Return the most recent candles for a symbol/timeframe."""
        ...

    def get_price(self, symbol: str) -> float:
        """Return the latest traded price for a symbol."""
        ...

    def get_balance(self) -> float:
        """Return available quote-currency balance (e.g. USDT)."""
        ...

    def open_position(self, signal: Signal, quantity: float) -> Position:
        """Open a position sized to `quantity` based on the signal."""
        ...

    def close_position(self, position: Position, price: float | None = None) -> Position:
        """Close an open position, optionally at a given price."""
        ...

    def get_open_positions(self) -> list[Position]:
        """Return all currently open positions."""
        ...
