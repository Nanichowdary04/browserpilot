# Browser Operations Reference

This guide defines how the agent operates Google Chrome using **Playwright MCP** for live browser actions and **BrowserPilot MCP** for verification and visual diffs.

## 1. Discover Available Tools Dynamically

At the start of a session, inspect the tool schemas exposed by the active MCP servers rather than guessing tool names or parameter keys:
- **Playwright MCP (`playwright`)**: Look for tools covering navigation, accessibility/DOM snapshots, clicks, text input, dropdown selection, key presses, hovering, tab listing/switching/opening/closing, waiting, dialog handling, and screenshots/vision coordinates.
- **BrowserPilot MCP (`browserpilot`)**: Look for `bp_get_runtime_status`, `bp_verify_profile_isolation`, `bp_evaluate_execution_mode`, `bp_verify_transition`, `bp_compute_visual_diff`, and `bp_reconcile_checkpoint`.

## 2. DOM-First Interaction Strategy

Always inspect the accessibility tree / DOM snapshot before interacting:

1. **Snapshot First**: Capture the live accessibility snapshot to obtain exact element roles, accessible names, states (disabled/checked/expanded/selected), and current element references (`ref`).
2. **Target Semantic Elements**: Prefer stable semantic targets (button role + visible label, form field label, link text) over fragile positional assumptions.
3. **Verify After Acting**: Re-snapshot after clicking, filling, or selecting to verify the UI actually updated (e.g., input value populated, dropdown selected, modal opened, URL changed).

## 3. Page Navigation & Loading Discipline

- After triggering navigation or form submission, allow the page to settle using Playwright MCP's wait/snapshot tools rather than firing rapid blind clicks.
- Check for loading spinners, skeleton placeholders, disabled buttons, inline validation banners (`aria-invalid="true"`, `role="alert"`), or HTTP error pages (403, 404, 429, 5xx).
- Call `bp_verify_transition` with observed before/after URLs, titles, or text excerpts when confirming multi-page transitions.

## 4. Form Filling & Dynamic Controls

- **Text inputs**: Click/focus if needed, enter text, then re-snapshot to confirm the field retained the value (some React/Vue inputs reset if typing occurs before hydration).
- **Custom dropdowns & comboboxes**: Native `<select>` elements respond to select-option tools; custom ARIA comboboxes (`role="combobox"` or `role="listbox"`) typically require clicking to open the menu, waiting for options to appear in a fresh snapshot, and clicking the matching option.
- **Search typeaheads / autocomplete**: Type the query, wait for suggestion items to render, snapshot, and select the exact suggestion rather than pressing Enter blindly.
- **File uploads**: Classify as Tier-2 (guarded) and confirm the exact file path and intent before attaching.

## 5. Tab Management

- List open tabs before opening new ones to avoid clutter or duplicate portal sessions.
- When clicking a link opens a new tab (`target="_blank"`), switch to the newly opened tab and snapshot it before continuing.
- Keep unrelated user tabs untouched (BrowserPilot uses an isolated Chrome profile at `%LOCALAPPDATA%\BrowserPilot\chrome-profile` by default).

## 6. Visual Screenshot Fallback

Switch to visual interaction **only** when DOM inspection cannot complete the step:
- Canvas-rendered UIs (`<canvas>` charts, maps, drawing tools, WebGL widgets).
- Unlabeled icon buttons or shadow/iframe controls missing accessible roles/refs.
- Overlapping overlays/tooltips where DOM clicks fail interception checks.

Visual fallback workflow:
1. Capture a real screenshot using Playwright MCP (never fabricate or guess screen contents).
2. Visually locate the target control and estimate its `(x, y)` coordinates relative to the viewport.
3. Perform the mouse click / keyboard input using Playwright MCP's vision/coordinate tool.
4. Capture an after-action screenshot and re-snapshot the DOM. Use `bp_compute_visual_diff` when two saved PNG paths are available to verify pixel-level change.
5. If neither the visual diff nor the DOM/URL changed, report the failure honestly instead of assuming success.
