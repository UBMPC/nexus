import { useEffect, useMemo, useRef, useState } from "react";

type Interval = "1m" | "5m" | "15m";
type HlCandle = { t: number; T: number; s: string; i: string; o: string; h: string; l: string; c: string; v: string; n: number };
type Candle = { timestamp: number; open: number; high: number; low: number; close: number; volume: number };

const INFO_URL = "https://api.hyperliquid.xyz/info";
const WS_URL = "wss://api.hyperliquid.xyz/ws";
const INTERVAL_MS: Record<Interval, number> = { "1m": 60_000, "5m": 300_000, "15m": 900_000 };

function parseCandle(item: HlCandle): Candle {
  return { timestamp: item.t, open: Number(item.o), high: Number(item.h), low: Number(item.l), close: Number(item.c), volume: Number(item.v) };
}
function validCandle(c: Candle): boolean {
  return [c.timestamp,c.open,c.high,c.low,c.close,c.volume].every(Number.isFinite) &&
    c.low > 0 && c.high >= Math.max(c.open,c.close,c.low) && c.low <= Math.min(c.open,c.close);
}
function fmt(value: number): string {
  return new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(value);
}

export function HyperliquidLiveChart() {
  const [interval, setInterval] = useState<Interval>("1m");
  const [candles, setCandles] = useState<Candle[]>([]);
  const [connection, setConnection] = useState<"loading"|"live"|"reconnecting"|"error">("loading");
  const [lastMessageAt, setLastMessageAt] = useState<number|null>(null);
  const [error, setError] = useState("");
  const [now, setNow] = useState(Date.now());
  const lastMessageRef = useRef<number | null>(null);

  useEffect(() => {
    let disposed = false;
    let socket: WebSocket | null = null;
    let reconnectTimer: number | undefined;
    let staleTimer: number | undefined;
    let heartbeatTimer: number | undefined;
    let retry = 0;
    let current = new Map<number, Candle>();
    const candleMs = INTERVAL_MS[interval];
    const startTime = Date.now() - candleMs * 500;
    const endTime = Date.now();

    const loadHistory = async () => {
      const response = await fetch(INFO_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type: "candleSnapshot", req: { coin: "BTC", interval, startTime, endTime } }),
      });
      if (!response.ok) throw new Error(`Hyperliquid history request failed (${response.status})`);
      const payload = await response.json() as HlCandle[];
      if (!Array.isArray(payload)) throw new Error("Unexpected Hyperliquid candle response");
      const valid = payload.map(parseCandle).filter(validCandle).sort((a,b)=>a.timestamp-b.timestamp);
      current = new Map(valid.map(c=>[c.timestamp,c]));
      if (!disposed) setCandles(valid.slice(-500));
    };

    const connect = () => {
      if (disposed) return;
      setConnection(retry === 0 ? "loading" : "reconnecting");
      socket = new WebSocket(WS_URL);
      socket.onopen = () => {
        retry = 0;
        setError("");
        setConnection("live");
        socket?.send(JSON.stringify({ method: "subscribe", subscription: { type: "candle", coin: "BTC", interval } }));
      };
      socket.onmessage = (event) => {
        if (disposed) return;
        try {
          const message = JSON.parse(String(event.data)) as { channel?: string; data?: HlCandle | HlCandle[] };
          if (message.channel !== "candle" || !message.data) return;
          const incoming = Array.isArray(message.data) ? message.data : [message.data];
          for (const raw of incoming) {
            const candle = parseCandle(raw);
            if (validCandle(candle)) current.set(candle.timestamp, candle);
          }
          const ordered = [...current.values()].sort((a,b)=>a.timestamp-b.timestamp);
          setCandles(ordered.slice(-500));
          const receivedAt = Date.now();
          lastMessageRef.current = receivedAt;
          setLastMessageAt(receivedAt);
          setConnection("live");
        } catch {
          setError("Received an unreadable candle update; waiting for the next valid update.");
        }
      };
      socket.onerror = () => {
        if (!disposed) setError("Hyperliquid WebSocket error; reconnecting.");
      };
      socket.onclose = () => {
        if (disposed) return;
        setConnection("reconnecting");
        retry += 1;
        reconnectTimer = window.setTimeout(connect, Math.min(1_000 * 2 ** Math.min(retry, 5), 30_000));
      };
    };

    void loadHistory().then(() => { if (!disposed) connect(); }).catch((reason: unknown) => {
      if (!disposed) { setError(reason instanceof Error ? reason.message : "Unable to load Hyperliquid candles"); setConnection("error"); connect(); }
    });
    staleTimer = window.setInterval(() => {
      if (lastMessageRef.current && Date.now() - lastMessageRef.current > 15_000) setConnection("reconnecting");
    }, 2_000);
    heartbeatTimer = window.setInterval(() => setNow(Date.now()), 1_000);

    return () => {
      disposed = true;
      if (reconnectTimer) window.clearTimeout(reconnectTimer);
      if (staleTimer) window.clearInterval(staleTimer);
      if (heartbeatTimer) window.clearInterval(heartbeatTimer);
      if (socket && socket.readyState <= WebSocket.OPEN) {
        try { socket.send(JSON.stringify({ method: "unsubscribe", subscription: { type: "candle", coin: "BTC", interval } })); } catch { /* socket is closing */ }
        socket.close();
      }
    };
  }, [interval]);

  const latest = candles[candles.length - 1];
  const currentCandleStart = latest?.timestamp ?? 0;
  const ageMs = lastMessageAt === null ? null : now - lastMessageAt;
  const chart = useMemo(() => {
    const visible = candles.slice(-120);
    const width = 1000, height = 320, pad = 18;
    if (!visible.length) return { visible, width, height, pad, min: 0, max: 1, step: 0, y: (_: number) => height / 2 };
    const min = Math.min(...visible.map(c=>c.low));
    const max = Math.max(...visible.map(c=>c.high));
    const range = Math.max(max-min, 0.01);
    const step = (width-pad*2)/visible.length;
    const y = (price:number) => height-pad-((price-min)/range)*(height-pad*2);
    return { visible, width, height, pad, min, max, step, y };
  }, [candles]);

  return <section className="chart-frame hl-live-chart" aria-label="Hyperliquid BTC perpetual live chart">
    <div className="chart-heading">
      <div><span className="eyebrow">HYPERLIQUID · BTC PERPETUAL · {interval.toUpperCase()}</span><strong>{latest ? fmt(latest.close) : "—"}</strong></div>
      <div className="hl-chart-status"><span className={`status-dot ${connection === "live" ? "green" : connection === "error" ? "amber" : "muted"}`} />{connection === "live" ? "LIVE WEBSOCKET" : connection.toUpperCase()}</div>
    </div>
    <div className="hl-chart-controls" role="group" aria-label="Chart interval">
      {(["1m","5m","15m"] as Interval[]).map(value=><button type="button" key={value} aria-pressed={interval===value} className={interval===value?"selected":""} onClick={()=>{setCandles([]);setLastMessageAt(null);setInterval(value);}}>{value}</button>)}
    </div>
    <div className="hl-chart-meta"><span>Venue: Hyperliquid</span><span>Contract: BTC perpetual</span><span>Feed: native candles</span></div>
    <svg className="btc-chart hl-candles" viewBox={`0 0 ${chart.width} ${chart.height}`} role="img" aria-label={`Hyperliquid BTC perpetual ${interval} candlestick chart`}>
      {[0,1,2,3,4].map(n=><line key={n} x1={chart.pad} x2={chart.width-chart.pad} y1={chart.pad+n*((chart.height-chart.pad*2)/4)} y2={chart.pad+n*((chart.height-chart.pad*2)/4)} className="chart-gridline" />)}
      {chart.visible.map((c,index)=>{
        const x=chart.pad+index*chart.step+chart.step/2, rising=c.close>=c.open;
        const top=chart.y(Math.max(c.open,c.close)), bottom=chart.y(Math.min(c.open,c.close));
        return <g key={c.timestamp} className={rising?"candle-up":"candle-down"}><line x1={x} x2={x} y1={chart.y(c.high)} y2={chart.y(c.low)} /><rect x={x-Math.max(chart.step*.32,1)} y={top} width={Math.max(chart.step*.64,1)} height={Math.max(bottom-top,1)} rx=".5" /></g>;
      })}
    </svg>
    <div className="hl-chart-footer"><span>{chart.visible[0] ? new Date(chart.visible[0].timestamp).toISOString().slice(11,19)+" UTC" : "—"}</span><span>{candles.length} candles · last update {ageMs===null?"waiting":ageMs<1000?"just now":Math.floor(ageMs/1000)+"s ago"}</span><span>{latest ? new Date(latest.timestamp).toISOString().slice(11,19)+" UTC" : "—"}</span></div>
    <div className="hl-chart-diagnostics"><span>Current candle: {currentCandleStart ? new Date(currentCandleStart).toISOString().slice(11,19)+" UTC" : "waiting"}</span><span>Last socket message: {lastMessageAt ? new Date(lastMessageAt).toISOString().slice(11,19)+" UTC" : "not received"}</span></div>
    {error && <p className="service-warning" role="status">{error}</p>}
    <p className="hl-chart-disclaimer">Direct public Hyperliquid candle feed for visual comparison. This chart is not yet the backend-validated signal feed; it does not use Binance data.</p>
  </section>;
}
