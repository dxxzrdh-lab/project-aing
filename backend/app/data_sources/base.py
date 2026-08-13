"""Abstract data source interface.

Every market/broker integration (crypto, forex, mock) implements this
single interface so the rest of the app never depends on a concrete
source. Swapping BinanceSource <-> MT5Source <-> MockSource must never
require touching engine/, api/, or frontend code beyond configuration.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncGenerator, Literal

Side = Literal["buy", "sell"]


@dataclass(slots=True)
class Candle:
    time: int  # unix seconds, candle open time
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(slots=True)
class Tick:
    time: int  # unix seconds
    price: float
    volume: float = 0.0


@dataclass(slots=True)
class OrderResult:
    success: bool
    ticket: int | None
    message: str


@dataclass(slots=True)
class Position:
    ticket: int
    symbol: str
    side: Side
    lot: float
    open_price: float
    sl: float | None
    tp: float | None
    pnl: float


@dataclass(slots=True)
class Result:
    success: bool
    message: str


@dataclass(slots=True)
class AccountInfo:
    balance: float
    equity: float
    margin: float
    currency: str = "USD"


class DataSource(ABC):
    """Unified market data + execution interface."""

    #: Set by each implementation. Never lie about this — the UI shows it.
    is_mock: bool = False

    @abstractmethod
    async def get_candles(self, symbol: str, timeframe: str, limit: int) -> list[Candle]:
        ...

    @abstractmethod
    async def stream_ticks(self, symbol: str) -> AsyncGenerator[Tick, None]:
        ...

    @abstractmethod
    async def place_order(
        self, symbol: str, side: Side, lot: float, sl: float | None, tp: float | None
    ) -> OrderResult:
        ...

    @abstractmethod
    async def close_position(self, ticket: int) -> Result:
        ...

    @abstractmethod
    async def get_positions(self) -> list[Position]:
        ...

    @abstractmethod
    async def get_account(self) -> AccountInfo:
        ...
