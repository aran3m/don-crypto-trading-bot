"""Risk management.

Turns user parameters (capital, risk %, R/R, limits) into concrete position
sizes and enforces guardrails: max daily/weekly loss, max concurrent positions.
All values come from the user and are validated here.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from src.core.models import Signal


@dataclass
class RiskParameters:
    """User-supplied risk configuration."""
    total_capital: float
    risk_per_trade_pct: float          # e.g. 1.0 == risk 1% of capital per trade
    max_daily_loss_pct: float          # stop trading for the day beyond this loss
    max_weekly_loss_pct: float         # stop trading for the week beyond this loss
    max_open_positions: int
    leverage: float = 1.0
    min_rr_ratio: float = 1.5          # reject signals below this reward/risk


@dataclass
class RiskState:
    """Mutable running state used to enforce limits."""
    open_positions: int = 0
    realized_pnl_today: float = 0.0
    realized_pnl_week: float = 0.0


class RiskManager:
    def __init__(self, params: RiskParameters, state: RiskState | None = None) -> None:
        self.params = params
        self.state = state or RiskState()

    def position_size(self, signal: Signal) -> float:
        """Quantity to trade so that hitting the stop loses exactly risk_per_trade.

        size = (capital * risk%) / (price distance to stop)
        """
        risk_amount = self.params.total_capital * (self.params.risk_per_trade_pct / 100)
        per_unit_risk = signal.risk_per_unit
        if per_unit_risk <= 0:
            return 0.0
        return (risk_amount / per_unit_risk) * self.params.leverage

    def can_open(self, signal: Signal) -> tuple[bool, str]:
        """Check all guardrails before allowing a new position."""
        p, s = self.params, self.state
        if signal.rr_ratio < p.min_rr_ratio:
            return False, f"R/R {signal.rr_ratio:.2f} below minimum {p.min_rr_ratio}"
        if s.open_positions >= p.max_open_positions:
            return False, "max open positions reached"
        daily_limit = -p.total_capital * (p.max_daily_loss_pct / 100)
        if s.realized_pnl_today <= daily_limit:
            return False, "daily loss limit reached"
        weekly_limit = -p.total_capital * (p.max_weekly_loss_pct / 100)
        if s.realized_pnl_week <= weekly_limit:
            return False, "weekly loss limit reached"
        return True, "ok"
