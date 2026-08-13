"""Single multiplexed WebSocket endpoint for realtime ticks.

One socket carries many symbols: the client sends {"action":"subscribe",
"symbol":"BTCUSDT"} / {"action":"unsubscribe","symbol":...} messages and
receives {"type":"tick","symbol":...,"tick":{...}} events. This is what
lets the 8-chart grid (a later phase) share one connection instead of
opening one socket per chart.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.data_sources import get_data_source
from app.data_sources.base import Tick

logger = logging.getLogger(__name__)
router = APIRouter()


@dataclass
class SymbolBroadcaster:
    symbol: str
    subscribers: set[WebSocket] = field(default_factory=set)
    task: asyncio.Task | None = None


class MarketHub:
    """Fans out one upstream tick generator per symbol to N websockets."""

    def __init__(self) -> None:
        self._broadcasters: dict[str, SymbolBroadcaster] = {}
        self._lock = asyncio.Lock()

    async def subscribe(self, ws: WebSocket, symbol: str) -> None:
        async with self._lock:
            b = self._broadcasters.get(symbol)
            if b is None:
                b = SymbolBroadcaster(symbol=symbol)
                self._broadcasters[symbol] = b
            b.subscribers.add(ws)
            if b.task is None or b.task.done():
                b.task = asyncio.create_task(self._run(b))

    async def unsubscribe(self, ws: WebSocket, symbol: str) -> None:
        async with self._lock:
            b = self._broadcasters.get(symbol)
            if not b:
                return
            b.subscribers.discard(ws)
            if not b.subscribers and b.task:
                b.task.cancel()
                del self._broadcasters[symbol]

    async def unsubscribe_all(self, ws: WebSocket) -> None:
        async with self._lock:
            for symbol, b in list(self._broadcasters.items()):
                b.subscribers.discard(ws)
                if not b.subscribers and b.task:
                    b.task.cancel()
                    del self._broadcasters[symbol]

    async def _run(self, b: SymbolBroadcaster) -> None:
        source = get_data_source()
        try:
            async for tick in source.stream_ticks(b.symbol):
                await self._broadcast(b, tick)
        except asyncio.CancelledError:
            pass
        except Exception:
            logger.exception("tick stream for %s crashed", b.symbol)

    async def _broadcast(self, b: SymbolBroadcaster, tick: Tick) -> None:
        payload = {
            "type": "tick",
            "symbol": b.symbol,
            "tick": {"time": tick.time, "price": tick.price, "volume": tick.volume},
        }
        dead: list[WebSocket] = []
        for ws in b.subscribers:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            b.subscribers.discard(ws)


hub = MarketHub()


@router.websocket("/ws/market")
async def market_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    subscribed: set[str] = set()
    try:
        while True:
            msg = await websocket.receive_json()
            action = msg.get("action")
            symbol = msg.get("symbol")
            if not symbol:
                continue
            if action == "subscribe":
                await hub.subscribe(websocket, symbol)
                subscribed.add(symbol)
            elif action == "unsubscribe":
                await hub.unsubscribe(websocket, symbol)
                subscribed.discard(symbol)
    except WebSocketDisconnect:
        pass
    finally:
        await hub.unsubscribe_all(websocket)
