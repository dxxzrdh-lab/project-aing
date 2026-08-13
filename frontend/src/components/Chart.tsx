import { useEffect, useRef, useState } from "react";
import {
  createChart,
  ColorType,
  CrosshairMode,
  type IChartApi,
  type ISeriesApi,
  type UTCTimestamp,
} from "lightweight-charts";
import { fetchCandles } from "../lib/api";
import { marketSocket } from "../lib/ws";
import { TIMEFRAME_SECONDS, type Timeframe } from "../types/market";

interface ChartProps {
  symbol: string;
  timeframe: Timeframe;
}

export default function Chart({ symbol, timeframe }: ChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<"Candlestick"> | null>(null);
  const lastCandleRef = useRef<{
    time: number;
    open: number;
    high: number;
    low: number;
    close: number;
  } | null>(null);

  const [isMock, setIsMock] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastPrice, setLastPrice] = useState<number | null>(null);

  // Create chart once per mount.
  useEffect(() => {
    if (!containerRef.current) return;

    const chart = createChart(containerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "#151A21" },
        textColor: "#9CA3AF",
      },
      grid: {
        vertLines: { color: "#232A34" },
        horzLines: { color: "#232A34" },
      },
      timeScale: { timeVisible: true, secondsVisible: false, borderColor: "#232A34" },
      rightPriceScale: { borderColor: "#232A34" },
      crosshair: { mode: CrosshairMode.Normal },
      width: containerRef.current.clientWidth,
      height: containerRef.current.clientHeight,
    });

    const series = chart.addCandlestickSeries({
      upColor: "#26A69A",
      downColor: "#EF5350",
      borderUpColor: "#26A69A",
      borderDownColor: "#EF5350",
      wickUpColor: "#26A69A",
      wickDownColor: "#EF5350",
    });

    chartRef.current = chart;
    seriesRef.current = series;

    const resizeObserver = new ResizeObserver(() => {
      if (!containerRef.current) return;
      chart.applyOptions({
        width: containerRef.current.clientWidth,
        height: containerRef.current.clientHeight,
      });
    });
    resizeObserver.observe(containerRef.current);

    return () => {
      resizeObserver.disconnect();
      chart.remove();
      chartRef.current = null;
      seriesRef.current = null;
    };
  }, []);

  // Load history whenever symbol/timeframe changes.
  useEffect(() => {
    let cancelled = false;
    setError(null);
    fetchCandles(symbol, timeframe, 300)
      .then((res) => {
        if (cancelled || !seriesRef.current) return;
        setIsMock(res.is_mock);
        const formatted = res.candles.map((c) => ({
          time: c.time as UTCTimestamp,
          open: c.open,
          high: c.high,
          low: c.low,
          close: c.close,
        }));
        seriesRef.current.setData(formatted);
        const last = res.candles.at(-1);
        if (last) {
          lastCandleRef.current = { ...last };
          setLastPrice(last.close);
        }
        chartRef.current?.timeScale().fitContent();
      })
      .catch((err) => {
        if (!cancelled) setError(String(err));
      });
    return () => {
      cancelled = true;
    };
  }, [symbol, timeframe]);

  // Live tick subscription: update the forming candle in place.
  useEffect(() => {
    const step = TIMEFRAME_SECONDS[timeframe];
    const unsubscribe = marketSocket.subscribe(symbol, (tick) => {
      if (!seriesRef.current) return;
      const bucket = Math.floor(tick.time / step) * step;
      const prev = lastCandleRef.current;

      let updated;
      if (prev && prev.time === bucket) {
        updated = {
          ...prev,
          high: Math.max(prev.high, tick.price),
          low: Math.min(prev.low, tick.price),
          close: tick.price,
        };
      } else if (prev && bucket > prev.time) {
        updated = { time: bucket, open: tick.price, high: tick.price, low: tick.price, close: tick.price };
      } else {
        return;
      }

      lastCandleRef.current = updated;
      seriesRef.current.update({ ...updated, time: updated.time as UTCTimestamp });
      setLastPrice(updated.close);
    });
    return unsubscribe;
  }, [symbol, timeframe]);

  return (
    <div className="relative flex h-full w-full flex-col">
      <div className="flex items-center justify-between border-b border-border px-3 py-2">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-gray-100">{symbol}</span>
          <span className="text-xs text-gray-500">{timeframe}</span>
          {isMock && (
            <span className="rounded border border-yellow-600/50 bg-yellow-500/10 px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide text-yellow-500">
              Mock Data
            </span>
          )}
        </div>
        {lastPrice !== null && (
          <span className="tabular-nums text-sm text-gray-200">{lastPrice.toFixed(2)}</span>
        )}
      </div>
      {error && (
        <div className="px-3 py-2 text-sm text-sell">Failed to load candles: {error}</div>
      )}
      <div ref={containerRef} className="min-h-0 flex-1" />
    </div>
  );
}
