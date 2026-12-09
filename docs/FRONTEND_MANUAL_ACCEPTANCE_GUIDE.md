# P11-13 Manual Browser and Accessibility Acceptance Guide

**Status:** Prepared for manual execution; no manual test is claimed complete.  
**Applies to:** Draft PR [#6](https://github.com/UBMPC/nexus/pull/6).  
**Purpose:** Repeatable checks for acceptance work that automated CI cannot establish.

## Before testing
1. Test the exact commit under review and record its full SHA.
2. Record browser/version, OS/device, viewport, zoom, date and tester.
3. Do not enter real credentials or connect production services; this frontend shell is not deployed and has no backend.
4. Mark each item Pass, Fail, Not tested or Not applicable, with evidence. Do not mark Pass based only on Playwright.

## A. Browser zoom and text resizing
- [ ] At a 1280 CSS-pixel reference layout, set actual browser zoom to 200%. Confirm content reflows without horizontal page scrolling or clipped controls.
- [ ] Set actual browser zoom to 400%. Confirm mobile navigation is usable and no essential content or controls are lost.
- [ ] Restore 100% and increase text size using browser/accessibility settings where supported. Check labels, descriptions, status text and controls for overlap or hidden meaning.
- [ ] Confirm keyboard focus remains visible after zoom/text resizing.

Record the browser's actual zoom UI setting. Existing 640px/320px Playwright checks are equivalent narrow CSS layout widths, not browser zoom UI automation.

## B. Visual and responsive review
- [ ] Inspect Overview at desktop, tablet and narrow mobile widths: heading, status banner, BTC panel, quick cards and footer.
- [ ] Inspect all nine navigation destinations and Notifications. Confirm non-operational areas remain Work in Progress / Not Operational and no fabricated data appears.
- [ ] Scroll long content and check sticky-header overlap with headings, controls and focused elements.
- [ ] Check short viewport heights in portrait and landscape; sidebar items and its footer must remain reachable.
- [ ] Check the mobile drawer begins below the 62px header and does not overlap the header.
- [ ] Check 320px, 360px, 390px, 414px, tablet and desktop layouts.
- [ ] Confirm an empty Notifications inbox has no false unread indicator.

## C. Keyboard-only operation
- [ ] Navigate using only Tab, Shift+Tab, Enter, Space and Escape.
- [ ] Confirm the skip link appears on focus and moves focus to main content.
- [ ] Open the mobile drawer. Confirm focus enters it and Tab/Shift+Tab stay inside.
- [ ] Confirm Escape, close button, backdrop and section selection dismiss the drawer.
- [ ] Confirm focus returns to the menu control and background content cannot be tabbed while the modal is open.
- [ ] Toggle Notifications using the header bell; verify its accessible name and pressed state.
- [ ] Confirm focus indicators are clearly visible and not obscured by sticky UI.

## D. Screen-reader review
Test at least one desktop and one mobile combination where available. Suggested combinations: VoiceOver + Safari on macOS; NVDA + Firefox/Chrome on Windows; VoiceOver + Safari on iOS; TalkBack + Chrome on Android.
- [ ] Confirm banner, main and content-information landmarks are meaningful.
- [ ] Confirm skip link, page heading and current section are understandable.
- [ ] Confirm decorative glyphs are not redundantly announced and controls have meaningful names.
- [ ] Confirm the mobile drawer is announced as a named modal dialog and background content is unavailable until dismissal.
- [ ] Check focus order, close control and focus restoration.
- [ ] Confirm Notifications empty state and WIP status are communicated in text, not color alone.

## E. Physical-device touch behavior
- [ ] On a physical phone, open/close the drawer, use backdrop dismissal and select navigation items.
- [ ] Check target size/spacing for menu, bell and navigation controls.
- [ ] Scroll inside the drawer and confirm the background page does not scroll.
- [ ] Rotate portrait/landscape and cross the mobile/desktop breakpoint; confirm no stuck drawer or lost focus.
- [ ] Repeat on iOS Safari and Android Chrome where available.

## F. Rendered contrast and visual states
- [ ] Inspect actual rendered text against gradients and translucent backgrounds.
- [ ] Inspect hover, active/selected, focus-visible, disabled and status states.
- [ ] Check meaningful icons, borders and non-text controls for sufficient distinction.
- [ ] Use rendered-pixel sampling when backgrounds are not solid; record foreground/background and ratios.
- [ ] Apply WCAG AA reference targets as relevant: 4.5:1 for normal text, 3:1 for qualifying large text and meaningful non-text UI components.

Source-color calculations and targeted automated computed-color samples are partial evidence, not comprehensive WCAG conformance.

## G. Cross-browser and acceptance record
- [ ] Repeat layout, keyboard, drawer and Notifications checks in current Chromium-based browser and Firefox.
- [ ] Include Safari/iOS and Chrome/Android where available.
- [ ] Log defects with exact steps, expected/actual result, browser/device, viewport, commit SHA and evidence.
- [ ] Re-run relevant CI after corrections.
- [ ] Obtain independent technical review and record the actual verdict.
- [ ] Obtain explicit owner acceptance after findings are resolved or consciously accepted.

## Result template

| Field | Record |
|---|---|
| Tester / role | |
| Date and timezone | |
| Commit SHA | |
| Browser and version | |
| OS / device | |
| Viewport and zoom | |
| Sections/states covered | |
| Result (Pass/Fail/Not tested) | |
| Defects / evidence links | |
| Follow-up owner | |

**Governance:** This checklist does not authorize merge, VPS access, DNS changes or deployment. P11-13 remains In Progress until required technical review and explicit owner acceptance are recorded.
