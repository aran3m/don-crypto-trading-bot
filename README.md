# don-crypto-trading-bot

A customizable crypto **futures** trading system built from scratch in Python.

The system generates trade signals from rule-based strategies, manages risk
(position sizing, R/R, daily/weekly loss limits, max open positions), and can
run in three modes:

1. **Backtest** — on historical candles (no account required).
2. **Paper trading** — live market data + internal simulator (no money, no risk).
3. **Live** — real execution on the exchange (small capital, no withdrawal access).

## Architecture (Ports & Adapters)

The core (strategy + risk) never talks to an exchange directly — only through
the `IExchange` port. This makes the execution backend swappable.

```
Market Data (Bitunix public API)
        |
Strategy Engine + Risk Management  (core)
        | signal
IExchange (abstract port)
        |-- PaperExchange   (internal simulator)  <- default for testing
        |-- BitunixExchange (real production)      <- final phase only
        |
n8n  ->  Telegram (confirm + notify)
        |
Database
```

## Project layout

```
src/
  config/        # settings loaded from .env
  core/          # domain: models, strategies, risk management
    strategy/
    risk/
  ports/         # abstract interfaces (IExchange, ...)
  adapters/      # concrete implementations
    bitunix/     # public market data + production client
    paper/       # paper-trading simulator
  backtest/      # backtesting engine
  notifications/ # telegram notifier
scripts/         # utilities (data download, etc.)
tests/
```

## Setup

```bash
python -m venv .venv
# Windows (git bash):
source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in values
```

## Status

Early scaffolding. Strategies are extracted from provided trading books/plans,
then backtested on ~1 year of data across 5 symbols (including BTC & ETH).
