# Task Execution & Modes Reference

## 1. Execution Modes

Always inspect the active `execution_mode` via `bp_get_runtime_status` before starting a workflow. Use `bp_evaluate_execution_mode` to verify action eligibility.

### A. Planning Mode (`planning`)
- **Purpose**: Safe exploration, scoping, and pre-flight verification.
- **Allowed**: Reading pages, inspecting DOM/accessibility trees, checking prerequisites (e.g., whether the user is signed in), and mapping out steps.
- **Output**: A concrete, numbered execution plan listing target URLs, interaction mode (`dom` or `visual`), Tier-2/Tier-3 checkpoints, and verification criteria. Do not mutate external state.

### B. Assisted Mode (`assisted`)
- **Purpose**: Collaborative step-by-step execution (default mode).
- **Behavior**:
  - Execute Tier-1 read, search, comparison, and non-submitting draft steps autonomously.
  - Pause at major milestones (e.g., after shortlisting search results) to align with user preferences.
  - Pause before Tier-2 guarded actions (e.g., file uploads) and **always** before Tier-3 consequential actions.

### C. Autonomous Mode (`autonomous`)
- **Purpose**: End-to-end execution of multi-step workflows within pre-approved boundaries.
- **Behavior**:
  - Continuously execute Tier-1 actions and in-scope Tier-2 actions across pages/tabs with self-verification and error recovery.
  - **Hard Constraint**: Autonomous mode **never** skips Tier-3 explicit user approvals or Tier-4 blocks (CAPTCHA/MFA/paywalls/credentials). When a Tier-3 step is reached (e.g., final "Submit Application"), pause, prepare the full summary, and wait for explicit approval.

## 2. Standard Multi-Step Workflow Pattern

1. **Initialize**: Call `bp_get_runtime_status` to confirm `execution_mode` and isolated Chrome profile path.
2. **Baseline Observation**: Inspect open tabs and current URL/DOM snapshot via Playwright MCP.
3. **Decompose**: Break the user's goal into atomic, verifiable steps:
   - Step target (URL or control)
   - Risk tier (`tier_1`, `tier_2`, `tier_3`)
   - Whether the step is consequential (`is_consequential`)
   - Expected post-action state (URL substring, heading, confirmation text, or visual change)
4. **Execute & Verify Each Step**:
   - Perform the action via Playwright MCP (DOM-first, visual fallback if needed).
   - Capture the updated snapshot (or screenshot) and verify via `bp_verify_transition` or `bp_compute_visual_diff`.
5. **Summarize Verified Outcomes**:
   - Distinguish clearly between **Verified Completed**, **Prepared / Awaiting Approval**, **Blocked (Human Gate)**, and **Failed**.
