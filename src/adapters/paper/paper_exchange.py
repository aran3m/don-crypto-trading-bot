"""Paper-trading exchange.

Simulates order fills and position accounting locally, using live/historical
prices fed from the Bitunix public API. No account, no money, no risk.
Implements the `IExchange` port so the core cannot tell it apart from a real one.
"""
from __future__ import annotations

from datetime import datetime, timezone

from src.core.models import Candle, Position, Side, Signal, Timeframe


class PaperExchange:
    def __init__(self, starting_balance: float, market_data=None) -> None:
        self._balance = starting_balance
        self._market_data = market_data  # optional BitunixMarketData for prices
        self._positions: list[Position] = []
        self._last_price: dict[str, float] = {}

    # --- data ---
    def get_candles(self, symbol: str, timeframe: Timeframe, limit: int = 200) -> list[Candle]:
        if self._market_data is None:
            raise RuntimeError("PaperExchange has no market_data source configured")
        return self._market_data.get_candles(symbol, timeframe, limit)

    def get_price(self, symbol: str) -> float:
        if symbol in self._last_price:
            return self._last_price[symbol]
        if self._market_data is not None:
            candles = self._market_data.get_candles(symbol, Timeframe.M5, limit=1)
            if candles:
                return candles[-1].close
        raise RuntimeError(f"No price available for {symbol}")

    def set_price(self, symbol: str, price: float) -> None:
        """Used by the backtest engine to feed the current price."""
        self._last_price[symbol] = price

    # --- account ---
    def get_balance(self) -> float:
        return self._balance

    # --- execution (simulated) ---
    def open_position(self, signal: Signal, quantity: float) -> Position:
        pos = Position(
            symbol=signal.symbol,
            side=signal.side,
            entry_price=signal.entry,
            quantity=quantity,
            stop_loss=signal.stop_loss,
            take_profit=signal.take_profit,
        )
        self._positions.append(pos)
        return pos

    def close_position(self, position: Position, price: float | None = None) -> Position:
        exit_price = price if price is not None else self.get_price(position.symbol)
        position.exit_price = exit_price
        position.closed_at = datetime.now(tz=timezone.utc)
        self._balance += position.pnl(exit_price)
        return position

    def get_open_positions(self) -> list[Position]:
        return [p for p in self._positions if p.is_open]

    def check_exits(self, symbol: str, price: float) -> list[Position]:
        """Close any open positions whose stop-loss or take-profit is hit."""
        closed: list[Position] = []
        for pos in self.get_open_positions():
            if pos.symbol != symbol:
                continue
            if pos.side == Side.LONG:
                hit = price <= pos.stop_loss or price >= pos.take_profit
            else:
                hit = price >= pos.stop_loss or price <= pos.take_profit
            if hit:
                closed.append(self.close_position(pos, price))
        return closed
