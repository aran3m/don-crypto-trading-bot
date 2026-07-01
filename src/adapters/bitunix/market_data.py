"""Bitunix public market-data client.

Public endpoints require NO account and NO authentication, so this powers both
backtesting (historical klines) and live paper trading (latest price/candles).

Docs: https://www.bitunix.com/api-docs/futures/market/get_kline.html
"""
from __future__ import annotations

from datetime import datetime, timezone

import httpx

from src.core.models import Candle, Timeframe

BASE_URL = "https://fapi.bitunix.com"

# Map our timeframes to Bitunix interval strings.
_INTERVAL = {
    Timeframe.M5: "5m",
    Timeframe.M15: "15m",
    Timeframe.H1: "1h",
}


class BitunixMarketData:
    def __init__(self, base_url: str = BASE_URL, timeout: float = 15.0) -> None:
        self._client = httpx.Client(base_url=base_url, timeout=timeout)

    def get_candles(
        self,
        symbol: str,
        timeframe: Timeframe,
        limit: int = 200,
        start_time: int | None = None,
        end_time: int | None = None,
    ) -> list[Candle]:
        """Fetch klines. Times are unix milliseconds."""
        params: dict[str, object] = {
            "symbol": symbol,
            "interval": _INTERVAL[timeframe],
            "limit": limit,
        }
        if start_time is not None:
            params["startTime"] = start_time
        if end_time is not None:
            params["endTime"] = end_time

        resp = self._client.get("/api/v1/futures/market/kline", params=params)
        resp.raise_for_status()
        payload = resp.json()
        rows = payload.get("data", []) or []
        return [self._parse(row) for row in rows]

    @staticmethod
    def _parse(row: dict) -> Candle:
        ts = int(row.get("time") or row.get("ts") or 0)
        return Candle(
            timestamp=datetime.fromtimestamp(ts / 1000, tz=timezone.utc),
            open=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            volume=float(row.get("baseVol") or row.get("volume") or 0.0),
        )

    def close(self) -> None:
        self._client.close()
