"""A minimal event-driven backtest engine.

Feeds historical candles to a strategy one bar at a time, routes signals through
the RiskManager, executes on a PaperExchange, and collects basic metrics.
This is a starting point; it will grow as strategies are added.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from src.adapters.paper.paper_exchange import PaperExchange
from src.core.models import Candle, Position
from src.core.risk.risk_manager import RiskManager
from src.core.strategy.base import Strategy


@dataclass
class BacktestResult:
    symbol: str
    strategy: str
    trades: list[Position] = field(default_factory=list)
    starting_balance: float = 0.0
    ending_balance: float = 0.0

    @property
    def total_return_pct(self) -> float:
        if not self.starting_balance:
            return 0.0
        return (self.ending_balance - self.starting_balance) / self.starting_balance * 100

    @property
    def win_rate(self) -> float:
        closed = [t for t in self.trades if t.exit_price is not None]
        if not closed:
            return 0.0
        wins = sum(1 for t in closed if t.pnl() > 0)
        return wins / len(closed) * 100

    @property
    def num_trades(self) -> int:
        return len([t for t in self.trades if t.exit_price is not None])


class BacktestEngine:
    def __init__(self, strategy: Strategy, risk: RiskManager) -> None:
        self.strategy = strategy
        self.risk = risk

    def run(self, symbol: str, candles: list[Candle], warmup: int = 100) -> BacktestResult:
        exchange = PaperExchange(starting_balance=self.risk.params.total_capital)
        result = BacktestResult(
            symbol=symbol,
            strategy=self.strategy.name,
            starting_balance=self.risk.params.total_capital,
        )

        for i in range(warmup, len(candles)):
            window = candles[: i + 1]
            price = window[-1].close
            exchange.set_price(symbol, price)

            # First, resolve exits on existing positions.
            for closed in exchange.check_exits(symbol, price):
                self.risk.state.open_positions -= 1
                self.risk.state.realized_pnl_today += closed.pnl()
                result.trades.append(closed)

            # Then, look for a new entry.
            signal = self.strategy.generate_signal(symbol, window)
            if signal is None:
                continue
            ok, _reason = self.risk.can_open(signal)
            if not ok:
                continue
            qty = self.risk.position_size(signal)
            if qty <= 0:
                continue
            exchange.open_position(signal, qty)
            self.risk.state.open_positions += 1

        result.ending_balance = exchange.get_balance()
        return result
