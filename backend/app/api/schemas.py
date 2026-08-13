from pydantic import BaseModel

from app.data_sources.base import Candle


class CandleOut(BaseModel):
    time: int
    open: float
    high: float
    low: float
    close: float
    volume: float

    @classmethod
    def from_candle(cls, c: Candle) -> "CandleOut":
        return cls(time=c.time, open=c.open, high=c.high, low=c.low, close=c.close, volume=c.volume)


class CandlesResponse(BaseModel):
    symbol: str
    timeframe: str
    is_mock: bool
    candles: list[CandleOut]
