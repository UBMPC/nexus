export type Candle = {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
};

export type MarketSnapshot = {
  instrument: string;
  source: "hyperliquid" | "binance";
  received_at: string;
  mid_price: number;
  best_bid: number;
  best_ask: number;
  bid_depth: number;
  ask_depth: number;
  book_imbalance: number | null;
  candles: Candle[];
};

export type MarketStatus = {
  instrument: string;
  active_source: "hyperliquid" | "binance" | null;
  primary_healthy: boolean;
  fallback_active: boolean;
  persistence_healthy: boolean;
  persistence_error: string | null;
  analysis_error: string | null;
  latest_price: number | null;
  received_at: string | null;
  last_error: string | null;
  last_poll_error: string | null;
  recovery_confirmations: number;
  risk_configured: boolean;
  websocket_connected: boolean;
  websocket_last_error: string | null;
};

export type TradingSignal = {
  instrument: string;
  source: "hyperliquid" | "binance";
  direction: "LONG" | "SHORT" | "NO_TRADE";
  status: "ACTIVE" | "NO_TRADE" | "EXPIRED" | "INVALIDATED" | "SUSPENDED" | "SUPERSEDED";
  market_regime: string;
  support: number;
  resistance: number;
  range_position: number;
  volatility_pct: number;
  generated_at: string;
  based_on_candle_at: string;
  observed_price: number;
  entry: number | null;
  stop: number | null;
  target_1: number | null;
  target_2: number | null;
  rationale: string[];
  quality_score: number;
  expires_at: string;
  invalidation: string;
  actionability: string;
  risk_approved: boolean;
  risk_reason: string;
  position_size: number | null;
};

export type RiskConfig = {
  account_id: string | null;
  configured_capital: number | null;
  risk_fraction: number | null;
  max_notional_fraction: number | null;
  configured: boolean;
};


export type PaperTrade = {
  id: string;
  account_id: string;
  instrument: string;
  source: "hyperliquid" | "binance";
  direction: "LONG" | "SHORT";
  status: "OPEN" | "SUSPENDED" | "CLOSED";
  entry_price: number;
  stop_price: number;
  target_price: number;
  quantity: number;
  opened_at: string;
  closed_at: string | null;
  exit_price: number | null;
  exit_reason: string | null;
  gross_pnl: number | null;
};

export type PaperTrading = {
  account_id: string;
  summary: {
    total_trades: number;
    open_trades: number;
    suspended_trades: number;
    closed_trades: number;
    winning_trades: number;
    losing_trades: number;
    win_rate: number | null;
    gross_pnl: number;
    fees_included: false;
    funding_included: false;
  };
  trades: PaperTrade[];
  execution_mode: "SIMULATED_ONLY";
  assumptions: string[];
};

export type RiskConfigInput = {
  account_id: string;
  configured_capital: number;
  risk_fraction: number;
  max_notional_fraction: number;
};

const apiRoot = import.meta.env.VITE_NEXUS_API_BASE ?? "/api/v1";

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body) headers.set("Content-Type", "application/json");
  const response = await fetch(`${apiRoot}${path}`, {
    ...init,
    credentials: "include",
    headers,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: string } | null;
    throw new Error(body?.detail ?? `Nexus API request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export const nexusApi = {
  session: () => request<{ authenticated: boolean }>("/auth/session"),
  login: (password: string) =>
    request<{ authenticated: boolean; expires_at: number }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ password }),
    }),
  logout: () =>
    request<{ authenticated: boolean }>("/auth/logout", { method: "POST" }),
  marketStatus: () => request<MarketStatus>("/market/status"),
  marketSnapshot: () => request<MarketSnapshot>("/market/snapshot"),
  latestSignal: () => request<TradingSignal>("/signals/latest"),
  paperTrading: () => request<PaperTrading>("/paper-trading"),
  riskConfig: () => request<RiskConfig>("/risk/config"),
  saveRiskConfig: (config: RiskConfigInput) =>
    request<{ status: string; account_id: string; risk_veto: string }>("/risk/config", {
      method: "PUT",
      body: JSON.stringify(config),
    }),
};
