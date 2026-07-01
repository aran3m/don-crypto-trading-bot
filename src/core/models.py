"""Core domain models shared across the system."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Side(str, Enum):
    LONG = "long"
    SHORT = "short"


class Timeframe(str, Enum):
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"


@dataclass(frozen=True)
class Candle:
    """A single OHLCV candlestick."""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class Signal:
    """A trade signal produced by a strategy."""
    symbol: str
    side: Side
    timeframe: Timeframe
    entry: float
    stop_loss: float
    take_profit: float
    reason: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def risk_per_unit(self) -> float:
        """Absolute price distance between entry and stop loss."""
        return abs(self.entry - self.stop_loss)

    @property
    def reward_per_unit(self) -> float:
        return abs(self.take_profit - self.entry)

    @property
    def rr_ratio(self) -> float:
        risk = self.risk_per_unit
        return (self.reward_per_unit / risk) if risk else 0.0


@dataclass
class Position:
    """An open position (paper or live)."""
    symbol: str
    side: Side
    entry_price: float
    quantity: float
    stop_loss: float
    take_profit: float
    opened_at: datetime = field(default_factory=datetime.utcnow)
    closed_at: datetime | None = None
    exit_price: float | None = None

    @property
    def is_open(self) -> bool:
        return self.closed_at is None

    def pnl(self, price: float | None = None) -> float:
        """Profit/loss in quote currency at the given (or exit) price."""
        ref = price if price is not None else self.exit_price
        if ref is None:
            return 0.0
        direction = 1 if self.side == Side.LONG else -1
        return (ref - self.entry_price) * self.quantity * direction
