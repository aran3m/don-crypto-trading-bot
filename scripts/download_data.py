"""Download ~1 year of historical candles from Bitunix public API into data/.

Usage:
    python scripts/download_data.py BTCUSDT ETHUSDT --timeframe 1h --days 365

No account or API key required (public endpoint).
"""
from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from src.adapters.bitunix.market_data import BitunixMarketData
from src.core.models import Timeframe

DATA_DIR = Path("data")

_TF = {"5m": Timeframe.M5, "15m": Timeframe.M15, "1h": Timeframe.H1}


def download(symbol: str, timeframe: Timeframe, days: int) -> Path:
    client = BitunixMarketData()
    end = int(time.time() * 1000)
    start = end - days * 24 * 60 * 60 * 1000

    all_candles = []
    cursor = start
    try:
        while cursor < end:
            candles = client.get_candles(
                symbol, timeframe, limit=200, start_time=cursor, end_time=end
            )
            if not candles:
                break
            all_candles.extend(candles)
            cursor = int(candles[-1].timestamp.timestamp() * 1000) + 1
            time.sleep(0.2)  # be gentle with the public endpoint
    finally:
        client.close()

    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / f"{symbol}_{timeframe.value}.csv"
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        for c in all_candles:
            writer.writerow([c.timestamp.isoformat(), c.open, c.high, c.low, c.close, c.volume])
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Download Bitunix historical candles")
    parser.add_argument("symbols", nargs="+", help="e.g. BTCUSDT ETHUSDT")
    parser.add_argument("--timeframe", choices=list(_TF), default="1h")
    parser.add_argument("--days", type=int, default=365)
    args = parser.parse_args()

    tf = _TF[args.timeframe]
    for symbol in args.symbols:
        path = download(symbol, tf, args.days)
        print(f"saved {path}")


if __name__ == "__main__":
    main()
