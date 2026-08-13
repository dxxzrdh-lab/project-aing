from fastapi import APIRouter, Query

from app.api.schemas import CandleOut, CandlesResponse
from app.core.timeframes import TIMEFRAME_SECONDS
from app.data_sources import get_data_source

router = APIRouter(prefix="/api", tags=["candles"])


@router.get("/candles", response_model=CandlesResponse)
async def get_candles(
    symbol: str = Query(..., min_length=1),
    timeframe: str = Query("M1"),
    limit: int = Query(300, ge=1, le=2000),
) -> CandlesResponse:
    timeframe = timeframe.upper()
    if timeframe not in TIMEFRAME_SECONDS:
        timeframe = "M1"

    source = get_data_source()
    candles = await source.get_candles(symbol=symbol, timeframe=timeframe, limit=limit)
    return CandlesResponse(
        symbol=symbol,
        timeframe=timeframe,
        is_mock=source.is_mock,
        candles=[CandleOut.from_candle(c) for c in candles],
    )


@router.get("/symbols")
async def get_symbols() -> list[str]:
    return ["BTCUSDT", "ETHUSDT", "XAUUSD", "EURUSD"]
