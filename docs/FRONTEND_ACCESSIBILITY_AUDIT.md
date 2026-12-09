# Frontend Accessibility and Responsive Review

**Review snapshot:** 2026-12-09  
**Scope:** P11-13 frontend shell only (`frontend/`).  
**Status:** Source-level, jsdom, baseline Chromium responsive/keyboard automation and expanded reflow/targeted computed-contrast automation passed. Manual browser/device and assistive-technology acceptance remains pending.

## 1. Verification baseline

- Framework: React 18 + TypeScript + Vite.
- Test stack: Vitest, jsdom and React Testing Library.
- Latest baseline fully verified browser-test commit: `ebb5f4676b997b1eabe7f687f4fa39abeb1601db`.
- [Frontend CI #100](https://github.com/UBMPC/nexus/actions/runs/48221038663) passed: locked `npm ci`, seventeen UI tests, TypeScript check, Vite production build and Chromium responsive/keyboard script.
- [Python CI #166](https://github.com/UBMPC/nexus/actions/runs/48221038619) passed.
- Expanded reflow/contrast script passed [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and [Python CI #174](https://github.com/UBMPC/nexus/actions/runs/48222524951) on corrected test commit `c02eafa980296b1c39fc36adf69c93fcfc934643`. Earlier Frontend CI #106 failed because the test queried `.placeholder-foot` on the Overview page; its log confirmed the focus outline itself passed. The test was corrected to navigate to Settings before sampling placeholder text.
- Earlier source/test baseline `cd3413fb76730554a44c203e5afd30f8215cceb8` passed Frontend CI #87 and Python CI #153.
- The tests are DOM-level regression checks. They do not replace real-browser layout, screen-reader, touch or device testing.

## 2. Semantic structure and accessible names

- One page banner landmark, one main landmark and one content-information landmark are exposed.
- The skip link targets the focusable main-content element.
- The browser document title updates to the active section or Notifications page.
- The nine main navigation buttons expose their text labels without decorative Unicode glyphs in their accessible names.
- The persistent Notifications bell exposes changing Open/Close labels and pressed state.
- Decorative icon glyphs for navigation, quick actions, BTC, banner and WIP placeholders are hidden from assistive technology.
- Unfinished sections remain explicitly labelled Work in Progress / Not Operational; no operational data is fabricated.

## 3. Mobile navigation interaction model

- The drawer begins below the persistent 62px header at the 760px mobile breakpoint.
- When open, the drawer exposes modal-dialog semantics and has an explicit close button inside the dialog.
- The main application area (including its header) and skip link are hidden from the accessibility tree while the modal is open; the skip link is also removed from keyboard order.
- The backdrop remains a pointer dismissal surface but is hidden from assistive technology and removed from keyboard order.
- Focus moves to the in-dialog close control on open.
- Tab and Shift+Tab remain within the drawer's available buttons; focus entering from outside is redirected to the drawer.
- Escape, backdrop dismissal, the in-dialog close control and section selection close the drawer and restore focus appropriately. Header controls become available again after dismissal.
- Background document scrolling is locked while open and the previous inline overflow value is restored on close.
- Crossing above the 760px breakpoint closes the mobile dialog and releases the scroll lock; returning to mobile restores focus to the visible menu control when necessary.
- The sidebar has contained vertical scrolling so all navigation items and its status/footer remain reachable on short viewports.

## 4. Responsive source review

| Width range | Source behavior |
|---|---|
| Above 1050px | 248px desktop sidebar; four-column Overview quick cards by default |
| 761–1050px | 220px sidebar; three-column quick cards; reduced content/header padding |
| 391–760px | Off-canvas mobile drawer below the 62px header; two-column quick cards; BTC metrics stack vertically |
| 320–390px | Single-column quick cards; BTC panel header stacks; WIP tag wraps beneath asset identity |

These are CSS breakpoint/source observations, not manual rendered screenshots at every width. Baseline Chromium automation did verify horizontal overflow and bounds at nine widths (320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px), plus short-height sidebar/footer reachability. Expanded automation adds 640px and 320px CSS reflow widths, equivalent to 200% and 400% layout widths from a 1280px reference viewport; this is not browser-zoom UI automation. Manual sticky-header/visual review, touch target comfort and iOS/Android behavior remain outstanding.

## 5. Targeted text-contrast calculations

WCAG AA normal-text reference target: 4.5:1. The ratios below are source-color calculations for the stated solid color pairings. Gradients, opacity, hover/focus/selected/disabled/status states and actual rendered pixel colors require separate inspection. The expanded Chromium script samples computed contrast for the sidebar version, WIP placeholder footer, active navigation and Notifications empty-state label; these targeted regression samples passed Frontend CI #108. They are not a comprehensive rendered-state WCAG audit.

| Foreground | Background | Approx. ratio | Result for normal text |
|---|---|---:|---|
| `#98a5b3` | `#0c1219` sidebar | 7.50:1 | Pass |
| `#82909f` | `#090d12` base | 5.97:1 | Pass |
| `#778594` | `#0b1118` top bar | 5.03:1 | Pass |
| `#8996a4` | `#090d12` base | 6.46:1 | Pass |
| `#71808e` | `#090d12` base/footer | 4.81:1 | Pass |
| `#71808e` | `#0c1219` sidebar/version | 4.64:1 | Pass |
| `#7b8998` | `#111a23` BTC panel helper text | 4.91:1 | Pass |
| `#7b8998` | `#101720` placeholder metadata | 5.04:1 | Pass |
| `#758391` | `#0e151d` Notifications empty-state label | 4.73:1 | Pass |
| `#7e8c9a` | `#111a23` metric labels | 5.11:1 | Pass |
| `#7f8c9a` | `#101720` quick-card descriptions | 5.25:1 | Pass |

Two below-target small-text pairings were corrected by changing the text foreground to `#7b8998`. The footer/version color remains `#71808e`, which measures 4.64:1 against the sidebar and 4.81:1 against the base background.

## 6. Chromium automated responsive and keyboard checks

The existing frontend pull-request workflow now runs `frontend/scripts/responsive-browser-check.mjs` using pinned Playwright 1.56.1 and Chromium. It checks:

- Horizontal overflow and main-area bounds at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS pixels.
- Mobile modal isolation, hidden skip link/backdrop, keyboard focus cycling, scroll locking/restoration and header/drawer separation.
- Mobile and desktop sidebar-footer reachability on a short-height viewport.
- Keyboard focus-visible outline styling.

The initial Chromium run exposed a zero-width focus outline even though the focused button matched `:focus-visible`. The root cause was the quick-action card's blanket 180ms transition delaying the outline. Focus-visible controls now disable transitions, and Frontend CI #100 confirmed an immediate 2px outline with zero transition duration. A later expanded-test run failed because the harness queried `.placeholder-foot` while Overview was displayed; the log confirmed the focus outline passed. The script was corrected to navigate to Settings before sampling placeholder text. [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and Python CI #174 passed; the expanded reflow-width and targeted computed-contrast assertions are verified.

## 7. Outstanding review and acceptance

### Automated checks completed
- [x] Baseline Chromium responsive layout/no-horizontal-overflow checks at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px.
- [x] Mobile modal isolation, keyboard focus cycling, scroll locking/restoration and drawer/header separation.
- [x] Short-height desktop/mobile sidebar and footer reachability.
- [x] Immediate 2px keyboard focus-visible outline; zero transition duration.
- [x] Seventeen Vitest/React Testing Library UI regression tests, TypeScript check and Vite production build (Frontend CI #100).
- [x] Expanded 640px/320px reflow-width checks and targeted computed contrast samples (Frontend CI #108 and Python CI #174 passed).
- [x] Latest PR-head CI #123: all frontend tests, TypeScript, production build and Playwright/Chromium browser checks passed; Python CI #189: lock verification, Ruff lint/format, strict typing, environment smoke tests and dependency audit passed.

### Real-world/manual testing still required
- [ ] Manual browser zoom UI at 200% and 400%, plus text resizing and reflow review.
- [ ] Manual visual review at desktop, tablet and mobile widths, including sticky-header overlap and short-height behavior.
- [ ] Screen-reader review with at least one desktop and one mobile assistive-technology/browser combination.
- [ ] Touch-target size, spacing and gesture review on a real mobile device.
- [ ] Comprehensive rendered contrast audit for gradients, translucent surfaces, hover, selected, focus-visible, disabled and status states.
- [ ] Cross-browser/device checks, including iOS Safari and Android browser behavior where available.
- [ ] Independent technical review.
- [ ] Explicit owner acceptance.

Automated Chromium reflow-width tests do not operate the browser's zoom UI. Computed-color samples do not prove every rendered state meets WCAG. No manual screen-reader or physical-device testing is claimed by this audit.

## 8. Manual acceptance procedure

The repeatable owner/reviewer procedure is documented in [FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md](FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md). It covers actual browser zoom UI at 200%/400%, text resizing, visual review, keyboard-only operation, desktop/mobile screen readers, physical-device touch behavior, rendered contrast states and the evidence record. The guide is prepared but has not been executed; all manual checklist items remain outstanding.

## 9. Governance boundary

P11-13 remains **In Progress**. This audit does not constitute independent technical review, owner acceptance, merge authorization, VPS access, DNS setup or deployment authorization. PR #6 remains draft until the outstanding acceptance work is completed.

Related records: [Task Board](TASK_BOARD.md), [Project History](PROJECT_HISTORY.md), [AI Handoff](AI_HANDOFF.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).
