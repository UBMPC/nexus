import { useEffect, useRef, useState } from "react";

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

function BellGlyph() {
  return <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9" /><path d="M10 21h4" /></svg>;
}

function App() {
  const [active, setActive] = useState<Section>("Overview");
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const mobileMenuButtonRef = useRef<HTMLButtonElement>(null);
  const mobileNavigationRef = useRef<HTMLElement>(null);
  const drawerCloseButtonRef = useRef<HTMLButtonElement>(null);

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
    document.title = notificationsOpen ? "Notifications · Nexus Terminal" : `${active} · Nexus Terminal`;
  }, [active, notificationsOpen]);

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

  return (
    <div className="app-shell">
      <aside id="mobile-navigation-dialog" ref={mobileNavigationRef} className={`sidebar ${mobileNavOpen ? "sidebar-open" : ""}`} role={mobileNavOpen ? "dialog" : undefined} aria-modal={mobileNavOpen ? "true" : undefined} aria-label={mobileNavOpen ? "Mobile navigation" : undefined}>
        <div className="brand">
          <div className="brand-mark">N</div>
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
          <div className="connection-indicator"><span className="status-dot muted" />Backend not connected</div>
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
            <div className="environment-pill"><span className="status-dot muted" />NOT DEPLOYED</div>
            <button className={`icon-button ${notificationsOpen ? "selected" : ""}`} onClick={() => { setNotificationsOpen(!notificationsOpen); setMobileNavOpen(false); }}
              aria-label={notificationsOpen ? "Close notifications" : "Open notifications"} aria-pressed={notificationsOpen}>
              <BellGlyph />
            </button>
            <div className="profile-chip"><div className="avatar">U</div><span>Owner</span></div>
          </div>
        </header>

        <main className="content" id="main-content" tabIndex={-1}>
          {notificationsOpen ? <NotificationsPage /> : active === "Overview" ? <OverviewPage onNavigate={navigate} /> : <SectionPage section={active} />}
        </main>
        <footer className="footer"><span>UBMPC NEXUS</span><span>PHASE 1.1 · FOUNDATION BUILD</span><span>ALL TIMES UTC</span></footer>
      </div>
    </div>
  );
}

function PageHeading({ eyebrow, title, description }: { eyebrow: string; title: string; description: string }) {
  return <div className="page-heading"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>;
}

function OverviewPage({ onNavigate }: { onNavigate: (section: Section) => void }) {
  return <>
    <PageHeading eyebrow="COMMAND OVERVIEW" title="Good to see you." description="Your Nexus workspace is being assembled. Operational data will appear here once its verified services are connected." />
    <div className="status-banner"><div className="banner-symbol" aria-hidden="true">◈</div><div><strong>Foundation build in progress</strong><p>The terminal interface shell is in place. Backend services and live data feeds are not connected yet.</p></div><span className="status-tag">NOT CONNECTED</span></div>
    <div className="section-title-row"><div><div className="eyebrow">INITIAL OPERATING SCOPE</div><h2>Bitcoin intelligence</h2></div><span className="scope-tag">PHASE 1 PRIORITY</span></div>
    <div className="btc-panel">
      <div className="btc-panel-head"><div className="asset-identity"><div className="btc-icon" aria-hidden="true">₿</div><div><strong>Bitcoin</strong><span>BTC · PRIMARY INSTRUMENT</span></div></div><span className="wip-tag"><i />AWAITING DATA SERVICES</span></div>
      <div className="btc-panel-body"><div><span className="metric-label">MARKET PRICE</span><strong className="metric-placeholder">— — —</strong><small>Waiting for verified market feed</small></div><div><span className="metric-label">MARKET REGIME</span><strong className="metric-placeholder">Not assessed</strong><small>No analysis has been generated</small></div><div><span className="metric-label">ACTIVE SIGNALS</span><strong className="metric-placeholder">—</strong><small>No signals are being generated</small></div></div>
      <div className="panel-note"><span className="status-dot muted" />No simulated prices, signals or performance figures are displayed.</div>
    </div>
    <div className="section-title-row lower"><div><div className="eyebrow">YOUR WORKSPACE</div><h2>Terminal sections</h2></div></div>
    <div className="quick-grid">{sections.slice(1).map((s) => <button key={s.name} className="quick-card" onClick={() => onNavigate(s.name)}><span className="quick-icon" aria-hidden="true">{s.icon}</span><strong>{s.name}</strong><span>{s.description}</span><b>OPEN SECTION ↗</b></button>)}</div>
  </>;
}

function SectionPage({ section }: { section: Section }) {
  const item = sections.find((s) => s.name === section)!;
  return <div className="placeholder-wrap"><div className="placeholder-icon" aria-hidden="true">{item.icon}</div><PageHeading eyebrow="NEXUS WORKSPACE" title={section} description={item.description} /><div className="placeholder-card"><div className="placeholder-status"><span className="status-dot amber" />WORK IN PROGRESS</div><h2>This workspace is being prepared.</h2><p>The interface is part of the complete Nexus Terminal. Its underlying functionality will be enabled only when its approved implementation, data sources and verification requirements are complete.</p><div className="placeholder-divider" /><div className="placeholder-foot"><span>CAPABILITY STATUS</span><strong>NOT OPERATIONAL</strong></div></div></div>;
}

function NotificationsPage() {
  return <><PageHeading eyebrow="SYSTEM CENTRE" title="Notifications" description="System events, operational warnings and important Nexus updates will appear here." />
    <div className="empty-notifications"><div className="empty-bell"><BellGlyph /></div><h2>No notifications yet</h2><p>Notifications will appear here when Nexus services are connected. This page is reserved for system alerts, backup reminders, recovery-test notices and other operational events.</p><span className="empty-state-label">INBOX CLEAR · SERVICES NOT CONNECTED</span></div>
  </>;
}

export default App;