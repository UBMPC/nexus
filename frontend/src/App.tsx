import { type FormEvent, useEffect, useRef, useState } from "react";
import { HyperliquidLiveChart } from "./components/HyperliquidLiveChart";
import {
  nexusApi,
  type MarketSnapshot,
  type MarketStatus,
  type PaperTrading,
  type RiskConfig,
  type RiskConfigInput,
  type TradingSignal,
} from "./api";

type Section =
  | "Overview"
  | "Markets"
  | "Intelligence"
  | "Newsroom"
  | "Signals"
  | "Risk Centre"
  | "Research Lab"
  | "Performance"
  | "Settings";

type AuthState = "checking" | "authenticated" | "unauthenticated";

const sections: { name: Section; icon: string; description: string }[] = [
  { name: "Overview", icon: "◫", description: "System overview and BTC workspace" },
  { name: "Markets", icon: "⌁", description: "Market coverage and instruments" },
  { name: "Intelligence", icon: "◎", description: "Market structure and analysis" },
  { name: "Newsroom", icon: "▤", description: "News and catalyst monitoring" },
  { name: "Signals", icon: "⌁", description: "Opportunities and signal lifecycle" },
  { name: "Risk Centre", icon: "⛨", description: "Capital, exposure and risk controls" },
  { name: "Research Lab", icon: "⌕", description: "Historical research and testing" },
  { name: "Performance", icon: "▥", description: "Paper-trading performance" },
  { name: "Settings", icon: "⚙", description: "Preferences and system configuration" },
];

const isTestEnvironment = import.meta.env.MODE === "test";

function BellGlyph() {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9" />
      <path d="M10 21h4" />
    </svg>
  );
}

function App() {
  const [authState, setAuthState] = useState<AuthState>(isTestEnvironment ? "authenticated" : "checking");
  const [authError, setAuthError] = useState("");
  const [showPublicChartPreview, setShowPublicChartPreview] = useState(false);
  const [active, setActive] = useState<Section>("Overview");
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [marketStatus, setMarketStatus] = useState<MarketStatus | null>(null);
  const [marketSnapshot, setMarketSnapshot] = useState<MarketSnapshot | null>(null);
  const [latestSignal, setLatestSignal] = useState<TradingSignal | null>(null);
  const [riskConfig, setRiskConfig] = useState<RiskConfig | null>(null);
  const [paperTrading, setPaperTrading] = useState<PaperTrading | null>(null);
  const [apiError, setApiError] = useState("");
  const [refreshing, setRefreshing] = useState(false);
  const mobileMenuButtonRef = useRef<HTMLButtonElement>(null);
  const mobileNavigationRef = useRef<HTMLElement>(null);
  const drawerCloseButtonRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (isTestEnvironment) return;
    let activeEffect = true;
    nexusApi.session()
      .then(() => { if (activeEffect) setAuthState("authenticated"); })
      .catch(() => { if (activeEffect) setAuthState("unauthenticated"); });
    return () => { activeEffect = false; };
  }, []);

  useEffect(() => {
    if (authState !== "authenticated" || isTestEnvironment) return;
    let activeEffect = true;
    const refresh = async () => {
      setRefreshing(true);
      const [statusResult, snapshotResult, signalResult, riskResult, paperResult] = await Promise.allSettled([
        nexusApi.marketStatus(),
        nexusApi.marketSnapshot(),
        nexusApi.latestSignal(),
        nexusApi.riskConfig(),
        nexusApi.paperTrading(),
      ]);
      if (!activeEffect) return;
      if (statusResult.status === "fulfilled") setMarketStatus(statusResult.value);
      else setMarketStatus(null);
      if (snapshotResult.status === "fulfilled") setMarketSnapshot(snapshotResult.value);
      else setMarketSnapshot(null);
      if (signalResult.status === "fulfilled") setLatestSignal(signalResult.value);
      else setLatestSignal(null);
      if (riskResult.status === "fulfilled") setRiskConfig(riskResult.value);
      else setRiskConfig(null);
      if (paperResult.status === "fulfilled") setPaperTrading(paperResult.value);
      else setPaperTrading(null);
      const errors = [statusResult, snapshotResult, signalResult, riskResult, paperResult]
        .filter((result): result is PromiseRejectedResult => result.status === "rejected")
        .map((result) => result.reason instanceof Error ? result.reason.message : "Service unavailable");
      setApiError(errors.length ? errors[0] : "");
      setRefreshing(false);
    };
    void refresh();
    const interval = window.setInterval(() => { void refresh(); }, 5_000);
    return () => {
      activeEffect = false;
      window.clearInterval(interval);
    };
  }, [authState]);

  useEffect(() => {
    if (!mobileNavOpen) return;
    const previousBodyOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    drawerCloseButtonRef.current?.focus();
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setMobileNavOpen(false);
        mobileMenuButtonRef.current?.focus();
        return;
      }
      if (event.key === "Tab") {
        const dialog = mobileNavigationRef.current;
        const focusableItems = dialog?.querySelectorAll<HTMLButtonElement>('button:not([disabled])');
        const firstItem = focusableItems?.[0];
        const lastItem = focusableItems?.[focusableItems.length - 1];
        const activeElement = document.activeElement;
        if (!dialog?.contains(activeElement)) {
          event.preventDefault();
          (event.shiftKey ? lastItem : firstItem)?.focus();
        } else if (event.shiftKey && activeElement === firstItem) {
          event.preventDefault();
          lastItem?.focus();
        } else if (!event.shiftKey && activeElement === lastItem) {
          event.preventDefault();
          firstItem?.focus();
        }
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = previousBodyOverflow;
    };
  }, [mobileNavOpen]);

  useEffect(() => {
    document.title = showPublicChartPreview ? "BTC Chart Preview · Nexus Terminal" : notificationsOpen ? "Notifications · Nexus Terminal" : `${active} · Nexus Terminal`;
  }, [active, notificationsOpen, showPublicChartPreview]);

  useEffect(() => {
    const handleViewportResize = () => {
      const sidebar = document.querySelector(".sidebar");
      if (window.innerWidth > 760) {
        if (mobileNavOpen) setMobileNavOpen(false);
        return;
      }
      if (!mobileNavOpen && sidebar?.contains(document.activeElement)) {
        mobileMenuButtonRef.current?.focus();
      }
    };
    window.addEventListener("resize", handleViewportResize);
    return () => window.removeEventListener("resize", handleViewportResize);
  }, [mobileNavOpen]);

  const navigate = (section: Section) => {
    setActive(section);
    setNotificationsOpen(false);
    if (mobileNavOpen) mobileMenuButtonRef.current?.focus();
    setMobileNavOpen(false);
  };

  const handleLogin = async (password: string) => {
    setAuthError("");
    try {
      await nexusApi.login(password);
      setAuthState("authenticated");
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : "Login failed");
    }
  };

  const handleLogout = async () => {
    try { await nexusApi.logout(); } catch { /* The local session is still cleared. */ }
    setMarketStatus(null);
    setMarketSnapshot(null);
    setLatestSignal(null);
    setRiskConfig(null);
    setPaperTrading(null);
    setAuthState("unauthenticated");
  };

  const handleRiskSave = async (config: RiskConfigInput) => {
    await nexusApi.saveRiskConfig(config);
    setRiskConfig({
      ...config,
      risk_fraction: config.risk_fraction,
      max_notional_fraction: config.max_notional_fraction,
      configured: true,
    });
  };

  if (authState === "checking") {
    return <div className="auth-loading" role="status">Verifying secure Nexus session…</div>;
  }
  if (authState === "unauthenticated") {
    return showPublicChartPreview
      ? <PublicChartPreview onBack={() => setShowPublicChartPreview(false)} />
      : <LoginPage onLogin={handleLogin} error={authError} onShowChart={() => setShowPublicChartPreview(true)} />;
  }

  const backendReady = Boolean(
    marketStatus?.active_source && marketStatus.persistence_healthy && !marketStatus.analysis_error,
  );

  return (
    <div className="app-shell">
      <aside id="mobile-navigation-dialog" ref={mobileNavigationRef} className={`sidebar ${mobileNavOpen ? "sidebar-open" : ""}`} role={mobileNavOpen ? "dialog" : undefined} aria-modal={mobileNavOpen ? "true" : undefined} aria-label={mobileNavOpen ? "Mobile navigation" : undefined}>
        <div className="brand">
          <img className="brand-mark" src="/Untitled%20Design%20(86).png" alt="Nexus logo" />
          <div><div className="brand-name">NEXUS</div><div className="brand-sub">UBMPC TERMINAL</div></div>
          <button ref={drawerCloseButtonRef} type="button" className="drawer-close" onClick={() => { setMobileNavOpen(false); mobileMenuButtonRef.current?.focus(); }} aria-label="Close navigation drawer">×</button>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav id="main-navigation" className="main-nav" aria-label="Main navigation">
          {sections.map((item) => (
            <button key={item.name} className={`nav-item ${active === item.name && !notificationsOpen ? "active" : ""}`}
              onClick={() => navigate(item.name)} aria-current={active === item.name && !notificationsOpen ? "page" : undefined}>
              <span className="nav-icon" aria-hidden="true">{item.icon}</span><span>{item.name}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="connection-indicator"><span className={`status-dot ${backendReady ? "green" : "muted"}`} />{backendReady ? "BTC services connected" : "BTC services unavailable"}</div>
          <div className="version">NEXUS · PHASE 1.1</div>
        </div>
      </aside>
      {mobileNavOpen && <button className="nav-backdrop" aria-hidden="true" tabIndex={-1} aria-label="Dismiss navigation menu" onClick={() => { setMobileNavOpen(false); mobileMenuButtonRef.current?.focus(); }} />}

      <a className="skip-link" href="#main-content" aria-hidden={mobileNavOpen ? "true" : undefined} tabIndex={mobileNavOpen ? -1 : undefined}>Skip to main content</a>
      <div className="main-area" aria-hidden={mobileNavOpen ? "true" : undefined}>
        <header className="topbar">
          <button ref={mobileMenuButtonRef} className="mobile-menu" onClick={() => setMobileNavOpen(!mobileNavOpen)} aria-label={mobileNavOpen ? "Close navigation" : "Open navigation"} aria-controls="main-navigation" aria-expanded={mobileNavOpen}>{mobileNavOpen ? "×" : "☰"}</button>
          <div className="breadcrumb"><span>TERMINAL</span><span className="crumb-sep">/</span><strong>{notificationsOpen ? "Notifications" : active}</strong></div>
          <div className="topbar-actions">
            <div className="environment-pill"><span className={`status-dot ${backendReady ? "green" : "muted"}`} />{backendReady ? "STAGING · READY" : "NOT DEPLOYED"}</div>
            <button className={`icon-button ${notificationsOpen ? "selected" : ""}`} onClick={() => { setNotificationsOpen(!notificationsOpen); setMobileNavOpen(false); }}
              aria-label={notificationsOpen ? "Close notifications" : "Open notifications"} aria-pressed={notificationsOpen}>
              <BellGlyph />
            </button>
            <button className="profile-chip profile-button" type="button" onClick={() => void handleLogout()} aria-label="Log out of Nexus"><div className="avatar">U</div><span>Log out</span></button>
          </div>
        </header>

        <main className="content" id="main-content" tabIndex={-1}>
          {notificationsOpen ? <NotificationsPage /> : active === "Overview"
            ? <OverviewPage onNavigate={navigate} snapshot={marketSnapshot} status={marketStatus} signal={latestSignal} apiError={apiError} refreshing={refreshing} />
            : <SectionPage section={active} snapshot={marketSnapshot} status={marketStatus} signal={latestSignal} riskConfig={riskConfig} paperTrading={paperTrading} onSaveRisk={handleRiskSave} apiError={apiError} />}
        </main>
        <footer className="footer"><span>UBMPC NEXUS</span><span>PHASE 1.1 · FOUNDATION BUILD</span><span>ALL TIMES UTC</span></footer>
      </div>
    </div>
  );
}

export function LoginPage({ onLogin, error, onShowChart }: { onLogin: (password: string) => Promise<void>; error: string; onShowChart: () => void }) {
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSubmitting(true);
    await onLogin(password);
    setPassword("");
    setSubmitting(false);
  };
  return (
    <main className="login-screen">
      <form className="login-card" onSubmit={(event) => void submit(event)}>
        <img className="brand-mark login-mark" src="/Untitled%20Design%20(86).png" alt="Nexus logo" />
        <div className="eyebrow">UBMPC · SECURE ACCESS</div>
        <h1>NEXUS TERMINAL</h1>
        <p>Sign in to access your private BTC intelligence workspace.</p>
        <label htmlFor="nexus-password">Access key</label>
        <input id="nexus-password" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required minLength={32} />
        {error && <p className="login-error" role="alert">{error}</p>}
        <button type="submit" className="primary-button" disabled={submitting || password.length < 32}>{submitting ? "AUTHENTICATING…" : "SECURE SIGN IN"}</button>
        <small>Sessions use an HttpOnly, secure, time-limited browser cookie. The access key is not stored in this browser.</small>
        <div className="login-preview-divider"><span>OR</span></div>
        <button type="button" className="secondary-button" onClick={onShowChart}>VIEW PUBLIC BTC CHART PREVIEW</button>
        <small className="public-preview-note">Read-only public Hyperliquid market data. Private workspace access remains protected.</small>
      </form>
    </main>
  );
}

export function PublicChartPreview({ onBack }: { onBack: () => void }) {
  return <main className="public-chart-preview">
    <header className="public-preview-header">
      <div className="brand"><img className="brand-mark" src="/Untitled%20Design%20(86).png" alt="Nexus logo" /><div><div className="brand-name">NEXUS</div><div className="brand-sub">PUBLIC MARKET PREVIEW</div></div></div>
      <button type="button" className="secondary-button" onClick={onBack}>BACK TO SIGN IN</button>
    </header>
    <div className="public-preview-content">
      <div className="eyebrow">READ-ONLY · NO ACCOUNT REQUIRED</div>
      <h1>BTC perpetual market chart</h1>
      <p>Live public candles from Hyperliquid. This preview is separate from the authenticated Nexus intelligence workspace.</p>
      <HyperliquidLiveChart />
      <p className="public-preview-note">Chart comparison only. Backend validation, signal generation and private workspace services are not available through this preview.</p>
    </div>
  </main>;
}

function PageHeading({ eyebrow, title, description }: { eyebrow: string; title: string; description: string }) {
  return <div className="page-heading"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>;
}

function formatPrice(value: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2 }).format(value);
}

function sourceLabel(source: string | null | undefined): string {
  if (source === "hyperliquid") return "HYPERLIQUID PRIMARY";
  if (source === "binance") return "BINANCE BTCUSDC FALLBACK";
  return "NO ACTIVE SOURCE";
}

function OverviewPage({
  onNavigate, snapshot, status, signal, apiError, refreshing,
}: {
  onNavigate: (section: Section) => void;
  snapshot: MarketSnapshot | null;
  status: MarketStatus | null;
  signal: TradingSignal | null;
  apiError: string;
  refreshing: boolean;
}) {
  const connected = Boolean(status?.active_source && snapshot);
  return <>
    <PageHeading eyebrow="COMMAND OVERVIEW" title="Good to see you." description="Terminal interface shell is in place. BTC services are not connected yet; no market prices, analysis or signals are fabricated." />
    <div className={`status-banner ${connected ? "status-banner-connected" : ""}`}>
      <div className="banner-symbol" aria-hidden="true">◈</div>
      <div><strong>{connected ? "BTC market data connected" : "BTC services are not ready"}</strong><p>{connected ? `Live source: ${sourceLabel(status?.active_source)}. Data refreshes automatically.` : apiError || "Waiting for a fresh validated market feed and database persistence."}</p></div>
      <span className="status-tag">{connected ? "SOURCE VERIFIED" : "NOT READY"}</span>
    </div>
    <div className="section-title-row"><div><div className="eyebrow">INITIAL OPERATING SCOPE</div><h2>Bitcoin intelligence</h2></div><span className="scope-tag">PHASE 1 PRIORITY</span></div>
    {snapshot ? (
      <div className="btc-panel">
        <div className="btc-panel-head"><div className="asset-identity"><div className="btc-icon" aria-hidden="true">₿</div><div><strong>Bitcoin</strong><span>{snapshot.instrument} · {sourceLabel(snapshot.source)}</span></div></div><span className="wip-tag"><i />{status?.fallback_active ? "FALLBACK ACTIVE" : "PRIMARY ACTIVE"}</span></div>
        <div className="btc-panel-body"><div><span className="metric-label">MARKET PRICE</span><strong className="metric-value">{formatPrice(snapshot.mid_price)}</strong><small>Best bid {formatPrice(snapshot.best_bid)} · ask {formatPrice(snapshot.best_ask)}</small></div><div><span className="metric-label">MARKET SOURCE</span><strong className="metric-placeholder">{sourceLabel(snapshot.source)}</strong><small>{status?.persistence_healthy ? "PostgreSQL persistence healthy" : "Persistence not yet healthy"}</small></div><div><span className="metric-label">LATEST SIGNAL</span><strong className="metric-placeholder">{signal ? signal.direction : "—"}</strong><small>{signal ? `${signal.status} · heuristic ${signal.quality_score}/100` : "No current signal"}</small></div></div>
        <div className="panel-note"><span className={`status-dot ${status?.fallback_active ? "amber" : "green"}`} />{status?.fallback_active ? "Fallback data is active; Hyperliquid recovery is being validated." : status?.websocket_connected ? "Hyperliquid WebSocket is live and remains the authoritative signal source." : "Hyperliquid remains authoritative; REST snapshot recovery is active while WebSocket reconnects."}</div>
      </div>
    ) : (
      <div className="btc-panel">
        <div className="btc-panel-head"><div className="asset-identity"><div className="btc-icon" aria-hidden="true">₿</div><div><strong>Bitcoin</strong><span>BTC · PRIMARY INSTRUMENT</span></div></div><span className="wip-tag"><i />AWAITING DATA SERVICES</span></div>
        <div className="btc-panel-body"><div><span className="metric-label">MARKET PRICE</span><strong className="metric-placeholder">— — —</strong><small>Waiting for verified market feed</small></div><div><span className="metric-label">MARKET REGIME</span><strong className="metric-placeholder">Not assessed</strong><small>No analysis has been generated</small></div><div><span className="metric-label">ACTIVE SIGNALS</span><strong className="metric-placeholder">—</strong><small>No signals are being generated</small></div></div>
        <div className="panel-note"><span className="status-dot muted" />No simulated prices, signals or performance figures are displayed.</div>
      </div>
    )}
    <div className="section-title-row lower"><div><div className="eyebrow">YOUR WORKSPACE</div><h2>Terminal sections</h2></div></div>
    <div className="quick-grid">{sections.slice(1).map((section) => <button key={section.name} className="quick-card" onClick={() => onNavigate(section.name)}><span className="quick-icon" aria-hidden="true">{section.icon}</span><strong>{section.name}</strong><span>{section.description}</span><b>OPEN SECTION ↗</b></button>)}</div>
    {refreshing && <div className="refresh-note" role="status">Refreshing verified market data…</div>}
  </>;
}

function SectionPage({
  section, snapshot, status, signal, riskConfig, paperTrading, onSaveRisk, apiError,
}: {
  section: Section;
  snapshot: MarketSnapshot | null;
  status: MarketStatus | null;
  signal: TradingSignal | null;
  riskConfig: RiskConfig | null;
  paperTrading: PaperTrading | null;
  onSaveRisk: (config: RiskConfigInput) => Promise<void>;
  apiError: string;
}) {
  const item = sections.find((entry) => entry.name === section)!;
  if (section === "Markets") {
    return <><PageHeading eyebrow="BTC MARKET DATA" title="Markets" description="Source-labelled BTC perpetual market data. Hyperliquid is authoritative; Binance USDⓈ-M BTCUSDC perpetual is used only during a Hyperliquid data issue." /><HyperliquidLiveChart /><div className="market-metrics"><div><span>BACKEND FEED</span><strong>{sourceLabel(status?.active_source)}</strong></div><div><span>BOOK IMBALANCE</span><strong>{snapshot?.book_imbalance?.toFixed(3) ?? "Awaiting backend"}</strong></div><div><span>FALLBACK STATE</span><strong>{status?.fallback_active ? "ACTIVE" : "STANDBY"}</strong></div></div></>;
  }
  if (section === "Signals" && snapshot) {
    return <><PageHeading eyebrow="BTC OPPORTUNITY ENGINE" title="Signals" description="Signals are generated only from the active validated venue. Risk approval is independent and fails closed." />{signal ? <SignalCard signal={signal} /> : <div className="empty-service">{apiError || "No signal analysis is available yet."}</div>}</>;
  }
  if (section === "Performance") {
    return <PerformancePage data={paperTrading} error={apiError} />;
  }
  if (section === "Risk Centre") {
    return <RiskCentrePage config={riskConfig} onSave={onSaveRisk} />;
  }
  if (section === "Settings") {
    return <><PageHeading eyebrow="SYSTEM CONFIGURATION" title="Settings" description="Runtime health and the BTC market-source hierarchy." /><div className="settings-grid"><div><span>PRIMARY SOURCE</span><strong>Hyperliquid BTC perpetual</strong><small>Native perp coin BTC · authoritative while healthy</small></div><div><span>FALLBACK SOURCE</span><strong>Binance USDⓈ-M BTCUSDC perpetual</strong><small>Fallback only · never BTCUSDT or spot</small></div><div><span>ACTIVE SOURCE</span><strong>{sourceLabel(status?.active_source)}</strong><small>{status?.fallback_active ? "Failover active" : "Primary preferred"}</small></div><div><span>DATABASE</span><strong>{status?.persistence_healthy ? "HEALTHY" : "NOT VERIFIED"}</strong><small>{status?.persistence_error || "PostgreSQL candle, quote and signal storage"}</small></div><div><span>RISK VETO</span><strong>{status?.risk_configured ? "CONFIGURED" : "FAIL-CLOSED"}</strong><small>Manual account capital and exposure limits</small></div><div><span>HYPERLIQUID STREAM</span><strong>{status?.websocket_connected ? "LIVE" : "REST RECOVERY"}</strong><small>{status?.websocket_last_error || "WebSocket connection status"}</small></div><div><span>LAST POLL ERROR</span><strong>{status?.last_poll_error || "None"}</strong><small>Feed request and fallback diagnostics</small></div></div>{apiError && <p className="service-warning">{apiError}</p>}</>;
  }
  return <div className="placeholder-wrap"><div className="placeholder-icon" aria-hidden="true">{item.icon}</div><PageHeading eyebrow="NEXUS WORKSPACE" title={section} description={item.description} /><div className="placeholder-card"><div className="placeholder-status"><span className="status-dot amber" />WORK IN PROGRESS</div><h2>This workspace is being prepared.</h2><p>The interface is part of the complete Nexus Terminal. Its underlying functionality will be enabled only when its approved implementation, data sources and verification requirements are complete.</p><div className="placeholder-divider" /><div className="placeholder-foot"><span>CAPABILITY STATUS</span><strong>NOT OPERATIONAL</strong></div></div></div>;
}

function PerformancePage({ data, error }: { data: PaperTrading | null; error: string }) {
  if (!data) {
    return <><PageHeading eyebrow="SIMULATED BTC TRACK RECORD" title="Performance" description="Only risk-approved signals are simulated. No exchange orders are sent." /><div className="empty-service">{error || "Waiting for paper-trading service data."}</div></>;
  }
  const { summary, trades } = data;
  return <><PageHeading eyebrow="SIMULATED BTC TRACK RECORD" title="Performance" description="Paper trading only. These results are simulated from completed candles and are not live account PnL." />
    <div className="market-metrics paper-metrics">
      <div><span>GROSS REALISED PNL</span><strong>{summary.gross_pnl.toFixed(2)} USDC</strong></div>
      <div><span>CLOSED TRADES</span><strong>{summary.closed_trades}</strong></div>
      <div><span>WIN RATE</span><strong>{summary.win_rate === null ? "—" : (summary.win_rate * 100).toFixed(1) + "%"}</strong></div>
      <div><span>OPEN</span><strong>{summary.open_trades}</strong></div>
      <div><span>SUSPENDED</span><strong>{summary.suspended_trades}</strong></div>
      <div><span>WINS / LOSSES</span><strong>{summary.winning_trades} / {summary.losing_trades}</strong></div>
    </div>
    <div className="paper-trade-panel"><div className="section-title-row"><div><div className="eyebrow">AUDITABLE SIMULATIONS</div><h2>Paper trade history</h2></div><span className="signal-status">SIMULATED ONLY</span></div>
      {trades.length ? <div className="paper-trade-table-wrap"><table className="paper-trade-table"><thead><tr><th>Opened</th><th>Venue</th><th>Side</th><th>Status</th><th>Entry</th><th>Exit</th><th>Gross PnL</th></tr></thead><tbody>{trades.map((trade) => <tr key={trade.id}><td>{new Date(trade.opened_at).toLocaleString()}</td><td>{trade.source.toUpperCase()}</td><td>{trade.direction}</td><td>{trade.status}</td><td>{formatPrice(trade.entry_price)}</td><td>{trade.exit_price === null ? "—" : formatPrice(trade.exit_price)}</td><td>{trade.gross_pnl === null ? "—" : trade.gross_pnl.toFixed(2) + " USDC"}</td></tr>)}</tbody></table></div> : <p className="empty-service">No risk-approved signals have opened a paper trade yet.</p>}
    </div>
    <p className="hl-chart-disclaimer">Simulation assumptions: completed 1m candles; stop-loss takes priority if stop and target are touched in the same candle; venue changes suspend open simulations rather than mixing prices. Gross PnL excludes fees, funding and slippage.</p>
  </>;
}

function SignalCard({ signal }: { signal: TradingSignal }) {
  return <div className="signal-card"><div className="signal-head"><div><span className="eyebrow">LATEST BTC SIGNAL · {signal.source.toUpperCase()}</span><h2 className={`signal-direction ${signal.direction.toLowerCase()}`}>{signal.direction}</h2></div><span className={`signal-status status-${signal.status.toLowerCase()}`}>{signal.status}</span></div><div className="signal-values"><div><span>OBSERVED PRICE</span><strong>{formatPrice(signal.observed_price)}</strong></div><div><span>ENTRY</span><strong>{signal.entry ? formatPrice(signal.entry) : "—"}</strong></div><div><span>STOP</span><strong>{signal.stop ? formatPrice(signal.stop) : "—"}</strong></div><div><span>TARGET 1</span><strong>{signal.target_1 ? formatPrice(signal.target_1) : "—"}</strong></div><div><span>TARGET 2</span><strong>{signal.target_2 ? formatPrice(signal.target_2) : "—"}</strong></div><div><span>HEURISTIC SETUP SCORE</span><strong>{signal.quality_score}/100</strong><small>Uncalibrated evidence score · not a win probability</small></div><div><span>MARKET REGIME</span><strong>{signal.market_regime.replaceAll("_", " ")}</strong></div><div><span>SUPPORT</span><strong>{signal.support ? formatPrice(signal.support) : "—"}</strong></div><div><span>RESISTANCE</span><strong>{signal.resistance ? formatPrice(signal.resistance) : "—"}</strong></div><div><span>RANGE POSITION</span><strong>{(signal.range_position * 100).toFixed(0)}%</strong></div><div><span>ATR VOLATILITY</span><strong>{(signal.volatility_pct * 100).toFixed(3)}%</strong></div></div><div className="signal-rationale"><strong>Rationale</strong><ul>{signal.rationale.map((reason) => <li key={reason}>{reason}</li>)}</ul><p>{signal.invalidation}</p></div><div className="risk-veto"><strong>{signal.risk_approved ? "RISK CHECK PASSED" : "RISK VETO"}</strong><span>{signal.risk_reason}</span>{signal.position_size !== null && <small>Position size: {signal.position_size.toFixed(5)} BTC</small>}</div><small className="signal-foot">Generated {new Date(signal.generated_at).toLocaleString()} · expires {new Date(signal.expires_at).toLocaleString()} · setup score is not a probability.</small></div>;
}

function RiskCentrePage({ config, onSave }: { config: RiskConfig | null; onSave: (config: RiskConfigInput) => Promise<void> }) {
  const [accountId, setAccountId] = useState("main");
  const [capital, setCapital] = useState("");
  const [riskPercent, setRiskPercent] = useState("");
  const [notionalPercent, setNotionalPercent] = useState("");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  useEffect(() => {
    if (!config) return;
    setAccountId(config.account_id ?? "main");
    setCapital(config.configured_capital?.toString() ?? "");
    setRiskPercent(config.risk_fraction !== null ? (config.risk_fraction * 100).toString() : "");
    setNotionalPercent(config.max_notional_fraction !== null ? (config.max_notional_fraction * 100).toString() : "");
  }, [config]);
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSaving(true);
    setMessage("");
    try {
      await onSave({
        account_id: accountId.trim(),
        configured_capital: Number(capital),
        risk_fraction: Number(riskPercent) / 100,
        max_notional_fraction: Number(notionalPercent) / 100,
      });
      setMessage("Risk settings saved. The independent risk veto has been recalculated.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to save risk settings");
    } finally {
      setSaving(false);
    }
  };
  return <><PageHeading eyebrow="CAPITAL AND EXPOSURE CONTROLS" title="Risk Centre" description="Position sizing uses manually configured capital for the selected account. Wallet balances never silently overwrite this value." /><div className="risk-intro"><strong>{config?.configured ? "Manual risk configuration active" : "Risk configuration required"}</strong><p>{config?.configured ? "Signals remain subject to the independent risk veto and the configured limits below." : "Directional setups cannot pass the risk gate until you explicitly configure account capital and risk limits."}</p></div><form className="risk-form" onSubmit={(event) => void submit(event)}><label>Account identifier<input value={accountId} onChange={(event) => setAccountId(event.target.value)} required maxLength={64} /></label><label>Configured trading capital (USDC)<input type="number" min="0.01" step="0.01" value={capital} onChange={(event) => setCapital(event.target.value)} required /></label><label>Risk per trade (%)<input type="number" min="0.01" max="99.99" step="0.01" value={riskPercent} onChange={(event) => setRiskPercent(event.target.value)} required /></label><label>Maximum notional (% of capital)<input type="number" min="0.01" max="100" step="0.01" value={notionalPercent} onChange={(event) => setNotionalPercent(event.target.value)} required /></label><button className="primary-button" type="submit" disabled={saving}>{saving ? "SAVING…" : "SAVE RISK CONFIGURATION"}</button>{message && <p role="status" className="risk-message">{message}</p>}</form></>;
}

function NotificationsPage() {
  return <><PageHeading eyebrow="SYSTEM CENTRE" title="Notifications" description="System events, operational warnings and important Nexus updates will appear here." /><div className="empty-notifications"><div className="empty-bell"><BellGlyph /></div><h2>No notifications yet</h2><p>Notifications will appear here when Nexus services are connected. This page is reserved for system alerts, backup reminders, recovery-test notices and other operational events.</p><span className="empty-state-label">INBOX CLEAR · SERVICES NOT CONNECTED</span></div></>;
}

export default App;
