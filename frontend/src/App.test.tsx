import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import App, { LoginPage, PublicChartPreview } from "./App";

vi.mock("./components/HyperliquidLiveChart", () => ({
  HyperliquidLiveChart: () => <div data-testid="hyperliquid-preview-chart">Chart preview</div>,
}));

describe("Nexus Terminal shell", () => {
  it("renders the nine main sections without adding Notifications to navigation", () => {
    render(<App />);
    const navigation = within(screen.getByRole("navigation", { name: "Main navigation" }));

    expect(navigation.getAllByRole("button")).toHaveLength(9);
    expect(navigation.getByRole("button", { name: /overview/i })).toBeInTheDocument();
    expect(navigation.getByRole("button", { name: /settings/i })).toBeInTheDocument();
    expect(navigation.queryByRole("button", { name: /notifications/i })).not.toBeInTheDocument();
    expect(navigation.getByRole("button", { name: /overview/i }).querySelector(".nav-dot")).not.toBeInTheDocument();
  });

  it("keeps decorative navigation glyphs out of accessible button names", () => {
    render(<App />);
    const navigation = within(screen.getByRole("navigation", { name: "Main navigation" }));

    expect(navigation.getByRole("button", { name: "Overview" })).toBeInTheDocument();
    expect(navigation.getByRole("button", { name: "Markets" })).toBeInTheDocument();
    expect(navigation.getByRole("button", { name: "Risk Centre" })).toBeInTheDocument();
    expect(navigation.getByRole("button", { name: "Settings" })).toBeInTheDocument();
  });

  it("exposes distinct banner, main and content-information landmarks", () => {
    render(<App />);

    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("main")).toHaveAttribute("id", "main-content");
    expect(screen.getByRole("contentinfo")).toBeInTheDocument();
  });

  it("updates the browser document title when navigating between pages", () => {
    render(<App />);
    expect(document.title).toBe("Overview · Nexus Terminal");

    fireEvent.click(screen.getByRole("button", { name: "Open notifications" }));
    expect(document.title).toBe("Notifications · Nexus Terminal");

    fireEvent.click(screen.getByRole("button", { name: "Close notifications" }));
    fireEvent.click(within(screen.getByRole("navigation", { name: "Main navigation" })).getByRole("button", { name: /Markets/ }));
    expect(document.title).toBe("Markets · Nexus Terminal");
  });

  it("provides an in-dialog close control for mobile navigation", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    const dialog = screen.getByRole("dialog", { name: "Mobile navigation" });
    fireEvent.click(within(dialog).getByRole("button", { name: "Close navigation drawer" }));

    expect(screen.queryByRole("dialog", { name: "Mobile navigation" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Open navigation" })).toHaveFocus();
  });

  it("provides a keyboard skip link to the main content", () => {
    render(<App />);
    const skipLink = screen.getByRole("link", { name: "Skip to main content" });
    expect(skipLink).toHaveAttribute("href", "#main-content");
    expect(document.getElementById("main-content")).toHaveAttribute("tabindex", "-1");
  });

  it("isolates the open mobile modal from the background for assistive technology", () => {
    render(<App />);
    const menu = screen.getByRole("button", { name: "Open navigation" });

    expect(menu).toHaveAttribute("aria-controls", "main-navigation");
    expect(menu).toHaveAttribute("aria-expanded", "false");
    fireEvent.click(menu);
    expect(menu).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByRole("dialog", { name: "Mobile navigation" })).toHaveAttribute("aria-modal", "true");
    expect(document.querySelector(".main-area")).toHaveAttribute("aria-hidden", "true");
    expect(document.querySelector(".nav-backdrop")).toHaveAttribute("aria-hidden", "true");
    expect(document.querySelector(".nav-backdrop")).toHaveAttribute("tabindex", "-1");
    expect(document.querySelector(".skip-link")).toHaveAttribute("aria-hidden", "true");
    expect(document.querySelector(".skip-link")).toHaveAttribute("tabindex", "-1");
    expect(screen.getByRole("button", { name: "Close navigation drawer" })).toHaveFocus();
  });

  it("keeps keyboard focus inside the open mobile navigation", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    const dialog = screen.getByRole("dialog", { name: "Mobile navigation" });
    const navigation = within(dialog);
    const close = navigation.getByRole("button", { name: "Close navigation drawer" });
    const last = navigation.getByRole("button", { name: /settings/i });

    expect(dialog).toHaveAttribute("aria-modal", "true");
    last.focus();
    fireEvent.keyDown(window, { key: "Tab" });
    expect(close).toHaveFocus();

    close.focus();
    fireEvent.keyDown(window, { key: "Tab", shiftKey: true });
    expect(last).toHaveFocus();

    close.blur();
    document.body.tabIndex = -1;
    document.body.focus();
    fireEvent.keyDown(window, { key: "Tab" });
    expect(close).toHaveFocus();
  });

  it("closes the mobile drawer when resized to desktop and restores the menu focus when resized back", () => {
    const originalWidth = window.innerWidth;
    Object.defineProperty(window, "innerWidth", { configurable: true, value: 760 });
    const { unmount } = render(<App />);

    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    expect(screen.getByRole("dialog", { name: "Mobile navigation" })).toBeInTheDocument();
    expect(document.body.style.overflow).toBe("hidden");

    Object.defineProperty(window, "innerWidth", { configurable: true, value: 761 });
    fireEvent(window, new Event("resize"));
    expect(screen.queryByRole("dialog", { name: "Mobile navigation" })).not.toBeInTheDocument();
    expect(document.body.style.overflow).toBe("");

    Object.defineProperty(window, "innerWidth", { configurable: true, value: 760 });
    fireEvent(window, new Event("resize"));
    expect(screen.getByRole("button", { name: "Open navigation" })).toHaveFocus();

    unmount();
    Object.defineProperty(window, "innerWidth", { configurable: true, value: originalWidth });
  });

  it("locks background scrolling while mobile navigation is open and restores it on close", () => {
    render(<App />);
    document.body.style.overflow = "auto";

    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    expect(document.body.style.overflow).toBe("hidden");

    fireEvent.keyDown(window, { key: "Escape" });
    expect(document.body.style.overflow).toBe("auto");
  });

  it("closes mobile navigation from its backdrop control", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    expect(document.querySelector(".mobile-menu")).toHaveAttribute("aria-expanded", "true");
    fireEvent.click(document.querySelector(".nav-backdrop") as HTMLButtonElement);
    const menu = screen.getByRole("button", { name: "Open navigation" });
    expect(menu).toHaveAttribute("aria-expanded", "false");
    expect(menu).toHaveFocus();
  });

  it("closes mobile navigation when Escape is pressed", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    fireEvent.keyDown(window, { key: "Escape" });
    const menu = screen.getByRole("button", { name: "Open navigation" });
    expect(menu).toHaveAttribute("aria-expanded", "false");
    expect(menu).toHaveFocus();
  });

  it("restores the header and skip link after the mobile modal closes", () => {
    render(<App />);
    document.body.style.overflow = "auto";

    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    expect(screen.queryByRole("button", { name: "Close navigation" })).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Skip to main content" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Close navigation drawer" }));

    expect(screen.queryByRole("dialog", { name: "Mobile navigation" })).not.toBeInTheDocument();
    expect(document.body.style.overflow).toBe("auto");
    expect(screen.getByRole("button", { name: "Open navigation" })).toHaveAttribute("aria-expanded", "false");
    expect(screen.getByRole("link", { name: "Skip to main content" })).toBeInTheDocument();
  });

  it("keeps header controls outside the mobile modal until it closes", () => {
    render(<App />);
    document.body.style.overflow = "auto";

    fireEvent.click(screen.getByRole("button", { name: "Open navigation" }));
    expect(screen.queryByRole("button", { name: "Open notifications" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Close navigation drawer" }));
    fireEvent.click(screen.getByRole("button", { name: "Open notifications" }));

    expect(screen.queryByRole("dialog", { name: "Mobile navigation" })).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Notifications" })).toBeInTheDocument();
    expect(document.body.style.overflow).toBe("auto");
    expect(screen.getByRole("button", { name: "Close notifications" })).toHaveAttribute("aria-pressed", "true");
  });

  it("opens the separate Notifications page from the persistent header bell", () => {
    render(<App />);

    fireEvent.click(screen.getByRole("button", { name: "Open notifications" }));

    expect(screen.getByRole("heading", { name: "Notifications" })).toBeInTheDocument();
    expect(screen.getByText(/backup reminders/i)).toBeInTheDocument();
    const closeButton = screen.getByRole("button", { name: "Close notifications" });
    expect(closeButton.querySelector(".notification-indicator")).not.toBeInTheDocument();
    expect(closeButton).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(closeButton);
    expect(screen.getByRole("heading", { name: "Good to see you." })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Open notifications" })).toHaveAttribute("aria-pressed", "false");
  });

  it("labels unfinished sections as non-operational work in progress", () => {
    render(<App />);
    const navigation = within(screen.getByRole("navigation", { name: "Main navigation" }));

    fireEvent.click(navigation.getByRole("button", { name: /signals/i }));

    expect(screen.getByRole("heading", { name: "Signals" })).toBeInTheDocument();
    expect(screen.getByText("WORK IN PROGRESS")).toBeInTheDocument();
    expect(screen.getByText("NOT OPERATIONAL")).toBeInTheDocument();
  });

  it("does not fabricate BTC market prices, analysis or signals", () => {
    render(<App />);

    expect(screen.getByText("NOT DEPLOYED")).toBeInTheDocument();
    expect(screen.getByText(/terminal interface shell is in place/i)).toBeInTheDocument();
    expect(screen.getByText("Waiting for verified market feed")).toBeInTheDocument();
    expect(screen.getByText("No analysis has been generated")).toBeInTheDocument();
    expect(screen.getByText("No signals are being generated")).toBeInTheDocument();
    expect(screen.getByText(/no simulated prices, signals or performance figures/i)).toBeInTheDocument();
  });

  it("offers a public chart preview without weakening the private login gate", () => {
    const onShowChart = vi.fn();
    render(<LoginPage onLogin={async () => undefined} error="" onShowChart={onShowChart} />);
    expect(screen.getByLabelText("Access key")).toBeRequired();
    fireEvent.click(screen.getByRole("button", { name: "VIEW PUBLIC BTC CHART PREVIEW" }));
    expect(onShowChart).toHaveBeenCalledOnce();
  });

  it("renders a read-only chart preview with a return-to-login control", () => {
    const onBack = vi.fn();
    render(<PublicChartPreview onBack={onBack} />);
    expect(screen.getByRole("heading", { name: "BTC perpetual market chart" })).toBeInTheDocument();
    expect(screen.getByTestId("hyperliquid-preview-chart")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "BACK TO SIGN IN" }));
    expect(onBack).toHaveBeenCalledOnce();
  });

});
