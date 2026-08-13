import type { CandlesResponse, Timeframe } from "../types/market";

export async function fetchCandles(
  symbol: string,
  timeframe: Timeframe,
  limit = 300
): Promise<CandlesResponse> {
  const params = new URLSearchParams({ symbol, timeframe, limit: String(limit) });
  const res = await fetch(`/api/candles?${params}`);
  if (!res.ok) {
    throw new Error(`Failed to fetch candles: ${res.status}`);
  }
  return res.json();
}

export async function fetchSymbols(): Promise<string[]> {
  const res = await fetch("/api/symbols");
  if (!res.ok) {
    throw new Error(`Failed to fetch symbols: ${res.status}`);
  }
  return res.json();
}
