# Recovery Strategy & Checkpoint Reconciliation

Browser workflows frequently encounter dynamic UI updates, slow network responses, session timeouts, or unexpected interruptions. Follow this recovery protocol to resume safely without causing duplicate submissions.

## 1. Meaningful Checkpoints

Track a structured mental/session checkpoint at every major milestone (before and after important steps):
- `checkpoint_url`: Exact URL before the step
- `checkpoint_fingerprint` / page summary: Title and key DOM elements observed
- `expected_post_url_contains` or expected post-state text
- `is_consequential`: `true` for submissions, saves, uploads, or state mutations; `false` for read-only browsing/searching

## 2. Live-State Reconciliation Before Resuming

Never assume the browser is still where the last step left off, and **never repeat a consequential step blindly** after a timeout, network error, or session interruption.

Before retrying or resuming:
1. **Inspect Live State**: Capture the current URL, title, and DOM snapshot (and screenshot if needed) via Playwright MCP.
2. **Call `bp_reconcile_checkpoint`**: Pass the saved checkpoint details and observed live state (`live_url`, `live_title`, `live_fingerprint`, `expected_post_url_contains`, `is_consequential`).
3. **Act Strictly on the Reconciliation Decision**:
   - `already_completed`: The live page already reflects the expected post-action state (e.g., `/confirmation` or "Application Received"). **Do not repeat the step**; mark it verified and move to the next step.
   - `ready_to_execute`: Safe for non-consequential steps (navigation, search, reading) when the live page still matches the pre-action checkpoint.
   - `diverged_do_not_repeat`: Either the step is consequential (`is_consequential=true`) or the live browser diverged unexpectedly (redirect, login wall, modal error, expired session). **Stop and inspect or ask the user before proceeding.**

## 3. Common Failure Recovery Playbooks

| Failure Signal | Safe Recovery Action |
|---|---|
| Element not found / stale `ref` | Re-run accessibility/DOM snapshot; locate the updated `ref` by role and label. |
| Click intercepted by overlay/banner | Snapshot to identify cookie/promo modal; dismiss benign modal or use visual click if DOM-inaccessible. |
| Slow SPA hydration / blank panel | Wait for network/DOM readiness; re-snapshot once; inspect loading indicators before retrying. |
| Unexpected redirect to `/login` or SSO | **Stop**; ask the user to sign in manually in the isolated Chrome window, then re-verify state. |
| CAPTCHA / "Verify you are human" | **Stop (Tier-4 rule)**; never attempt bypass—hand off to the user to solve manually. |
| Timeout during form submission | **Do NOT resubmit.** Refresh/inspect "My Applications" / "Activity" / live DOM first and ask user if ambiguous. |
| Ambiguous state after error | Halt execution, capture exact URL + snapshot summary + error text, and report to the user. |
