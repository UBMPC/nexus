import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { chromium } from "playwright";

const baseUrl = "http://127.0.0.1:4173";
const server = spawn("npm", ["run", "preview", "--", "--host", "127.0.0.1", "--port", "4173", "--strictPort"], {
  stdio: "inherit",
  shell: process.platform === "win32",
});

async function waitForServer() {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch(baseUrl);
      if (response.ok) return;
    } catch {
      // The preview server is still starting.
    }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error("Vite preview did not become ready within 10 seconds");
}

const browser = await chromium.launch({ headless: true });
try {
  await waitForServer();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto(baseUrl, { waitUntil: "networkidle" });

  for (const width of [320, 360, 390, 414, 760, 761, 1024, 1280, 1440]) {
    await page.setViewportSize({ width, height: 800 });
    await page.waitForTimeout(30);
    const layout = await page.evaluate(() => ({
      viewport: window.innerWidth,
      document: document.documentElement.scrollWidth,
      body: document.body.scrollWidth,
      mainRight: document.querySelector(".main-area").getBoundingClientRect().right,
    }));
    assert.ok(layout.document <= layout.viewport, `Horizontal document overflow at ${width}px: ${JSON.stringify(layout)}`);
    assert.ok(layout.body <= layout.viewport, `Horizontal body overflow at ${width}px: ${JSON.stringify(layout)}`);
    assert.ok(layout.mainRight <= width + 1, `Main area extends beyond viewport at ${width}px: ${JSON.stringify(layout)}`);
  }

  for (const width of [320, 360, 390, 414, 760]) {
    await page.setViewportSize({ width, height: 568 });
    await page.reload({ waitUntil: "networkidle" });
    const menu = page.getByRole("button", { name: "Open navigation" });
    await menu.click();
    const dialog = page.getByRole("dialog", { name: "Mobile navigation" });
    await dialog.waitFor({ state: "visible" });
    assert.equal(await page.locator(".main-area").getAttribute("aria-hidden"), "true");
    assert.equal(await page.locator(".skip-link").getAttribute("aria-hidden"), "true");
    assert.equal(await page.locator(".skip-link").getAttribute("tabindex"), "-1");
    assert.equal(await page.locator(".nav-backdrop").getAttribute("aria-hidden"), "true");
    assert.equal(await page.locator(".nav-backdrop").getAttribute("tabindex"), "-1");
    assert.equal(await page.locator("body").evaluate((element) => getComputedStyle(element).overflow), "hidden");

    const drawerBounds = await page.locator(".sidebar").boundingBox();
    const headerBounds = await page.locator(".topbar").boundingBox();
    assert.equal(Math.round(drawerBounds.y), 62, `Drawer overlaps header at ${width}px`);
    assert.equal(Math.round(headerBounds.height), 62, "Mobile header height changed unexpectedly");

    await page.keyboard.press("Shift+Tab");
    assert.equal(await page.locator(".main-nav .nav-item").last().evaluate((element) => element === document.activeElement), true);
    await page.keyboard.press("Tab");
    assert.equal(await page.locator(".drawer-close").evaluate((element) => element === document.activeElement), true);

    await page.locator(".sidebar").evaluate((element) => { element.scrollTop = element.scrollHeight; });
    const reachability = await page.evaluate(() => {
      const sidebar = document.querySelector(".sidebar").getBoundingClientRect();
      const footer = document.querySelector(".sidebar-bottom").getBoundingClientRect();
      return { sidebarBottom: sidebar.bottom, footerBottom: footer.bottom };
    });
    assert.ok(reachability.footerBottom <= reachability.sidebarBottom + 1, `Mobile sidebar footer is not reachable at ${width}px: ${JSON.stringify(reachability)}`);

    await page.keyboard.press("Escape");
    assert.equal(await page.getByRole("dialog", { name: "Mobile navigation" }).count(), 0);
    assert.equal(await page.locator("body").evaluate((element) => element.style.overflow), "");
    assert.equal(await page.locator(".main-area").getAttribute("aria-hidden"), null);
    assert.equal(await page.locator(".skip-link").getAttribute("aria-hidden"), null);
  }

  await page.setViewportSize({ width: 761, height: 568 });
  await page.reload({ waitUntil: "networkidle" });
  await page.locator(".sidebar").evaluate((element) => { element.scrollTop = element.scrollHeight; });
  const desktopReachability = await page.evaluate(() => {
    const sidebar = document.querySelector(".sidebar").getBoundingClientRect();
    const footer = document.querySelector(".sidebar-bottom").getBoundingClientRect();
    return { sidebarBottom: sidebar.bottom, footerBottom: footer.bottom };
  });
  assert.ok(desktopReachability.footerBottom <= desktopReachability.sidebarBottom + 1, `Desktop sidebar footer is not reachable: ${JSON.stringify(desktopReachability)}`);

  await page.setViewportSize({ width: 1280, height: 900 });
  await page.reload({ waitUntil: "networkidle" });
  await page.locator("body").click({ position: { x: 1270, y: 890 } });
  await page.keyboard.press("Tab");
  const focusStyle = await page.evaluate(() => {
    const active = document.activeElement;
    const style = getComputedStyle(active);
    return {
      tag: active?.tagName,
      className: active?.className,
      focusVisible: active?.matches(":focus-visible"),
      buttonFocusVisible: active?.matches("button:focus-visible"),
      outlineStyle: style.outlineStyle,
      outlineWidth: style.outlineWidth,
      outlineColor: style.outlineColor,
      outline: style.outline,
      transitionDuration: style.transitionDuration,
      inlineStyle: active?.getAttribute("style"),
      accent: getComputedStyle(document.documentElement).getPropertyValue("--accent").trim(),
      matchingRules: Array.from(document.styleSheets).flatMap((sheet) => {
        try {
          return Array.from(sheet.cssRules)
            .filter((rule) => rule.selectorText && active.matches(rule.selectorText))
            .map((rule) => rule.cssText);
        } catch {
          return [];
        }
      }),
      styleSheets: Array.from(document.styleSheets).map((sheet) => sheet.href),
    };
  });
  console.log("Chromium keyboard focus diagnostic:", JSON.stringify(focusStyle));
  assert.equal(focusStyle.focusVisible, true, `Keyboard focus-visible state missing: ${JSON.stringify(focusStyle)}`);
  assert.ok(parseFloat(focusStyle.outlineWidth) >= 2, `Keyboard focus outline too thin: ${JSON.stringify(focusStyle)}`);
  assert.equal(focusStyle.transitionDuration, "0s", `Keyboard focus indicator is transition-delayed: ${JSON.stringify(focusStyle)}`);

  console.log("Chromium responsive checks passed at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px.");
  console.log("Mobile modal isolation, focus cycling, scroll locking, drawer/header separation, short-height sidebar reachability and keyboard focus visibility passed.");
} finally {
  await browser.close();
  server.kill("SIGTERM");
}
