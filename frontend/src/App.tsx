import Sidebar from "./components/Sidebar";
import Chart from "./components/Chart";
import { useChartStore } from "./store/useChartStore";
import type { Timeframe } from "./types/market";

const SYMBOLS = ["BTCUSDT", "ETHUSDT", "XAUUSD", "EURUSD"];
const TIMEFRAMES: Timeframe[] = ["M1", "M5", "M15", "M30", "H1", "H4", "D1"];

export default function App() {
  const { symbol, timeframe, setSymbol, setTimeframe } = useChartStore();

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-bg text-gray-100">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center gap-3 border-b border-border px-4 py-2">
          <select
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            className="rounded border border-border bg-surface px-2 py-1 text-sm text-gray-200 focus:outline-none focus:ring-1 focus:ring-accent"
          >
            {SYMBOLS.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <div className="flex gap-1">
            {TIMEFRAMES.map((tf) => (
              <button
                key={tf}
                onClick={() => setTimeframe(tf)}
                className={`rounded px-2 py-1 text-xs font-medium transition-colors ${
                  tf === timeframe
                    ? "bg-accent/20 text-accent"
                    : "text-gray-500 hover:bg-white/5 hover:text-gray-200"
                }`}
              >
                {tf}
              </button>
            ))}
          </div>
        </header>
        <main className="min-h-0 flex-1 p-3">
          <div className="h-full w-full rounded-lg border border-border bg-surface">
            <Chart symbol={symbol} timeframe={timeframe} />
          </div>
        </main>
      </div>
    </div>
  );
}
