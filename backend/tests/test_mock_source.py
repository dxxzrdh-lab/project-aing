import time

import pytest

from app.core.timeframes import align_to_bucket, timeframe_seconds
from app.data_sources.mock_source import MockSource


@pytest.mark.asyncio
async def test_get_candles_returns_requested_count():
    source = MockSource()
    candles = await source.get_candles("BTCUSDT", "M1", limit=50)
    assert len(candles) == 50


@pytest.mark.asyncio
async def test_candles_are_time_ordered_and_aligned():
    source = MockSource()
    step = timeframe_seconds("M5")
    candles = await source.get_candles("ETHUSDT", "M5", limit=20)
    for c in candles:
        assert c.time % step == 0
    times = [c.time for c in candles]
    assert times == sorted(times)
    assert times[-1] + step >= align_to_bucket(int(time.time()), "M5")


@pytest.mark.asyncio
async def test_candle_ohlc_is_internally_consistent():
    source = MockSource()
    candles = await source.get_candles("BTCUSDT", "M1", limit=100)
    for c in candles:
        assert c.high >= max(c.open, c.close)
        assert c.low <= min(c.open, c.close)
        assert c.volume >= 0


@pytest.mark.asyncio
async def test_is_mock_flag_is_true():
    source = MockSource()
    assert source.is_mock is True


@pytest.mark.asyncio
async def test_stream_ticks_yields_ticks():
    source = MockSource()
    gen = source.stream_ticks("BTCUSDT")
    tick = await gen.__anext__()
    assert tick.price > 0
    assert tick.time > 0
    await gen.aclose()


@pytest.mark.asyncio
async def test_place_order_refused_on_mock_source():
    source = MockSource()
    result = await source.place_order("BTCUSDT", "buy", 0.01, None, None)
    assert result.success is False


def test_unknown_timeframe_raises():
    with pytest.raises(ValueError):
        timeframe_seconds("M2")
