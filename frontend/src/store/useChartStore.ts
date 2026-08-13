import { create } from "zustand";
import type { Timeframe } from "../types/market";

interface ChartStoreState {
  symbol: string;
  timeframe: Timeframe;
  setSymbol: (symbol: string) => void;
  setTimeframe: (timeframe: Timeframe) => void;
}

export const useChartStore = create<ChartStoreState>((set) => ({
  symbol: "BTCUSDT",
  timeframe: "M1",
  setSymbol: (symbol) => set({ symbol }),
  setTimeframe: (timeframe) => set({ timeframe }),
}));
