"""Deterministic dummy data source for development without any live connection.

Never presented as real market data — the API tags every response from this
source with is_mock=True so the frontend can render the "MOCK DATA" badge.
"""
from __future__ import annotations

import asyncio
import random
import time
from typing import AsyncGenerator

from app.core.timeframes import align_to_bucket, timeframe_seconds
from app.data_sources.base import (
    AccountInfo,
    Candle,
    DataSource,
    OrderResult,
    Position,
    Result,
    Side,
    Tick,
)

# Rough starting prices so mock symbols look plausible.
BASE_PRICES: dict[str, float] = {
    "BTCUSDT": 60_000.0,
    "ETHUSDT": 3_000.0,
    "XAUUSD": 2_400.0,
    "EURUSD": 1.08,
}


def _seeded_rng(symbol: str) -> random.Random:
    return random.Random(hash(symbol) & 0xFFFFFFFF)


class MockSource(DataSource):
    is_mock = True

    def __init__(self) -> None:
        self._last_price: dict[str, float] = {}

    def _price_for(self, symbol: str) -> float:
        return self._last_price.get(symbol, BASE_PRICES.get(symbol, 100.0))

    async def get_candles(self, symbol: str, timeframe: str, limit: int) -> list[Candle]:
        step = timeframe_seconds(timeframe)
        rng = _seeded_rng(symbol + timeframe)
        price = BASE_PRICES.get(symbol, 100.0)
        now_bucket = align_to_bucket(int(time.time()), timeframe)
        start = now_bucket - step * limit
        volatility = price * 0.003

        candles: list[Candle] = []
        for i in range(limit):
            t = start + i * step
            open_ = price
            drift = rng.uniform(-volatility, volatility)
            close = max(open_ + drift, 0.0001)
            high = max(open_, close) + abs(rng.uniform(0, volatility * 0.5))
            low = min(open_, close) - abs(rng.uniform(0, volatility * 0.5))
            volume = abs(rng.uniform(1, 100))
            candles.append(Candle(time=t, open=open_, high=high, low=low, close=close, volume=volume))
            price = close

        self._last_price[symbol] = price
        return candles

    async def stream_ticks(self, symbol: str) -> AsyncGenerator[Tick, None]:
        rng = _seeded_rng(symbol + "-tick")
        price = self._price_for(symbol)
        volatility = price * 0.0006
        while True:
            await asyncio.sleep(1.0)
            price = max(price + rng.uniform(-volatility, volatility), 0.0001)
            self._last_price[symbol] = price
            yield Tick(time=int(time.time()), price=price, volume=abs(rng.uniform(0.01, 5)))

    async def place_order(
        self, symbol: str, side: Side, lot: float, sl: float | None, tp: float | None
    ) -> OrderResult:
        return OrderResult(success=False, ticket=None, message="MockSource cannot execute orders.")

    async def close_position(self, ticket: int) -> Result:
        return Result(success=False, message="MockSource has no open positions.")

    async def get_positions(self) -> list[Position]:
        return []

    async def get_account(self) -> AccountInfo:
        return AccountInfo(balance=1000.0, equity=1000.0, margin=0.0, currency="USD")
