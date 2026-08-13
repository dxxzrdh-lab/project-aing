# project-aing — Trading Analysis Platform

Personal-use trading analysis & execution platform. Single user, not a public product.

## Status: Phase 1 — scaffold + MockSource + 1 live chart

What works right now:
- FastAPI backend with a `DataSource` adapter interface (`backend/app/data_sources/base.py`)
- `MockSource`: deterministic dummy candles + a simulated live tick stream, clearly tagged `is_mock: true` everywhere it's used
- `GET /api/candles?symbol=&timeframe=&limit=` — historical candles
- `GET /api/symbols` — symbol list
- `WS /ws/market` — one multiplexed socket; client sends `{"action":"subscribe","symbol":"BTCUSDT"}` and receives `{"type":"tick","symbol":...,"tick":{...}}`
- React + TypeScript + Vite + Tailwind frontend, dark theme per spec (`#0B0E11` / `#151A21` / `#232A34`, accent `#3B82F6`, buy `#26A69A`, sell `#EF5350`, Inter font, tabular-nums for prices)
- One `lightweight-charts` candlestick chart, symbol/timeframe switcher, live-updating forming candle from WS ticks, visible **MOCK DATA** badge (never disguised as real data)
- Unit tests for `MockSource` and timeframe helpers (`backend/tests/`)

Not built yet (later phases): SMC/MA/Fibonacci engine, scoring/grading, multi-chart grid, session panel, risk manager, Binance/MT5 sources, order execution, journal, statistics, backtest.

## Run it locally

### Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # DATA_SOURCE=mock, DRY_RUN=true by default
.venv/bin/uvicorn app.main:app --reload --port 8000
```

Run tests:

```bash
.venv/bin/python -m pytest -q
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies `/api` and `/ws` to `http://localhost:8000`, so both servers must be running.

## Architecture notes

- **Data adapter pattern**: `DataSource` is the single abstract interface (`get_candles`, `stream_ticks`, `place_order`, `close_position`, `get_positions`, `get_account`). `MockSource` implements it today; `BinanceSource` (crypto) and `MT5Source` (forex/XAUUSD via a Windows VPS bridge to Exness) plug into the same interface in later phases. Which one is active is chosen by the `DATA_SOURCE` env var — nothing above `app/data_sources/` needs to change when a new source is added.
- **Multiplexed WebSocket**: the frontend opens exactly one socket (`/ws/market`) regardless of how many charts are open; charts subscribe/unsubscribe by symbol through `frontend/src/lib/ws.ts`. This is what makes the future 8-chart grid cheap.
- **Safety defaults**: `DRY_RUN=true` by default in `.env.example`. No order execution exists yet in this phase, but the switch is already wired into config so it can't be forgotten later.
- **engine/**: reserved for the pure-function SMC/MA/Fibonacci/scoring logic (phase 2+). No UI or I/O code will live there so it stays fully unit-testable.

## Please test

1. Start both servers as above.
2. Confirm the chart loads BTCUSDT candles and the price in the header updates roughly once a second.
3. Switch symbol (BTCUSDT/ETHUSDT/XAUUSD/EURUSD) and timeframe (M1–D1) and confirm the chart reloads.
4. Confirm the **MOCK DATA** badge is visible — this is placeholder data, not real market data.

Once you've confirmed phase 1 works, phase 2 (SMC structure engine: swing points, BOS/CHoCH, order blocks, FVG, liquidity — with unit tests) is next.
