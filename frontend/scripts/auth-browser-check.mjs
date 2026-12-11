import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { setTimeout as delay } from "node:timers/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const cwd = fileURLToPath(new URL("..", import.meta.url));
const server = spawn(
  "npm",
  ["run", "preview", "--", "--host", "127.0.0.1", "--port", "4174", "--strictPort"],
  { cwd, stdio: "ignore" },
);
let browser;
try {
  let ready = false;
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch("http://127.0.0.1:4174");
      if (response.ok) {
        ready = true;
        break;
      }
    } catch {
      await delay(250);
    }
  }
  assert.equal(ready, true, "Production Vite preview did not become ready");
  browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.goto("http://127.0.0.1:4174", { waitUntil: "domcontentloaded" });
  await page.locator(".login-card").waitFor({ state: "visible", timeout: 5_000 });
  assert.equal(await page.locator("#nexus-password").getAttribute("type"), "password");
  assert.equal(await page.getByRole("button", { name: "SECURE SIGN IN" }).isDisabled(), true);
  const sessionCopy = await page.locator(".login-card small").first().textContent();
  assert.match(sessionCopy ?? "", /HttpOnly|not stored/i);
  const browserStorage = await page.evaluate(() => ({
    local: Object.keys(window.localStorage),
    session: Object.keys(window.sessionStorage),
  }));
  assert.deepEqual(browserStorage, { local: [], session: [] });
  await page.getByRole("button", { name: "VIEW PUBLIC BTC CHART PREVIEW" }).click();
  await page.getByRole("heading", { name: "BTC perpetual market chart" }).waitFor({ state: "visible" });
  const chartRegion = page.getByRole("region", { name: "Hyperliquid BTC perpetual live chart" });
  await chartRegion.waitFor({ state: "visible" });
  const chartControls = chartRegion.getByRole("group", { name: "Chart interval" });
  await chartControls.getByRole("button", { name: "1h", exact: true }).click();
  assert.equal(await chartControls.getByRole("button", { name: "1h", exact: true }).getAttribute("aria-pressed"), "true");
  await chartControls.getByRole("button", { name: "1d", exact: true }).click();
  assert.equal(await chartControls.getByRole("button", { name: "1d", exact: true }).getAttribute("aria-pressed"), "true");
  const chartCanvas = chartRegion.locator("svg.hl-interactive-canvas");
  await chartCanvas.hover({ position: { x: 450, y: 170 } });
  await chartCanvas.evaluate((element) => {
    element.dispatchEvent(new WheelEvent("wheel", { deltaY: -120, bubbles: true, cancelable: true }));
  });
  await chartControls.getByRole("button", { name: "Reset", exact: true }).click();
  await page.getByRole("button", { name: "BACK TO SIGN IN" }).click();
  await page.locator(".login-card").waitFor({ state: "visible" });
  console.log("Production authentication and public-chart access passed: private login remains gated; read-only chart preview opens without credentials.");
} finally {
  if (browser) await browser.close();
  server.kill("SIGTERM");
}
