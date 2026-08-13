import type { Tick } from "../types/market";

type TickHandler = (tick: Tick) => void;

/**
 * Single shared WebSocket, multiplexed by symbol. Every chart subscribes
 * through this one connection instead of opening its own socket — this is
 * what makes the later 8-chart grid cheap.
 */
class MarketSocket {
  private ws: WebSocket | null = null;
  private handlers = new Map<string, Set<TickHandler>>();
  private reconnectTimer: number | null = null;

  private ensureConnected() {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    this.ws = new WebSocket(`${protocol}//${window.location.host}/ws/market`);

    this.ws.onopen = () => {
      for (const symbol of this.handlers.keys()) {
        this.send({ action: "subscribe", symbol });
      }
    };

    this.ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "tick") {
        const set = this.handlers.get(msg.symbol);
        set?.forEach((h) => h(msg.tick as Tick));
      }
    };

    this.ws.onclose = () => {
      this.reconnectTimer = window.setTimeout(() => this.ensureConnected(), 2000);
    };
  }

  private send(payload: unknown) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(payload));
    }
  }

  subscribe(symbol: string, handler: TickHandler): () => void {
    this.ensureConnected();
    if (!this.handlers.has(symbol)) {
      this.handlers.set(symbol, new Set());
      this.send({ action: "subscribe", symbol });
    }
    this.handlers.get(symbol)!.add(handler);

    return () => {
      const set = this.handlers.get(symbol);
      if (!set) return;
      set.delete(handler);
      if (set.size === 0) {
        this.handlers.delete(symbol);
        this.send({ action: "unsubscribe", symbol });
      }
    };
  }

  destroy() {
    if (this.reconnectTimer) window.clearTimeout(this.reconnectTimer);
    this.ws?.close();
    this.handlers.clear();
  }
}

export const marketSocket = new MarketSocket();
