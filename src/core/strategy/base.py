"""Base class for all trading strategies.

Concrete strategies are extracted from the trading books/plans and implement
`generate_signal`. They are pure: given candles, they return a Signal or None.
They do NOT know about exchanges, money, or execution.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from src.core.models import Candle, Signal, Timeframe


class Strategy(ABC):
    #: Human-readable strategy name.
    name: str = "unnamed"

    def __init__(self, timeframe: Timeframe, **params) -> None:
        self.timeframe = timeframe
        self.params = params

    @abstractmethod
    def generate_signal(self, symbol: str, candles: list[Candle]) -> Signal | None:
        """Analyse candles and return a Signal, or None if no setup."""
        raise NotImplementedError

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Strategy {self.name} tf={self.timeframe.value} params={self.params}>"
