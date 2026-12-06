# BrowserPilot Local AI & MCP Skill

This directory contains the self-contained Skill for **BrowserPilot** — a general-purpose, website-independent browser operating capability using Google Chrome via Playwright MCP and BrowserPilot MCP, optimized for **local Ollama models** (`gemma3:4b`, `phi4-mini`, `qwen3:8b`, `qwen2.5-coder:7b`, `llama3.2:3b`, `nomic-embed-text`) in **Msty** / **VS Code**, as well as cloud assistants.

## Directory Contents

- `SKILL.md` — Core instructions, operating loop, execution modes, and mandatory safety boundaries.
- `references/browser-operations.md` — DOM-first interaction, accessibility snapshots, visual screenshot fallback, forms, and tabs.
- `references/task-execution.md` — Planning, execution modes (`planning`, `assisted`, `autonomous`), and verification discipline.
- `references/recovery-strategy.md` — Checkpoint reconciliation, ambiguity handling, and duplicate-action prevention.
- `references/safety-policy.md` — 4-tier permission model, untrusted-DOM prompt-injection defense, and CAPTCHA/MFA/credential rules.
- `references/workflow-examples.md` — Website-independent workflow examples (including Naukri, Apna, Google Cloud Skills Boost, AWS Skill Builder, and general portals).
- `references/local-models.md` — Local Ollama model selection, Msty setup, and context/temperature tuning for 3B–8B models.
- `scripts/check_skill.py` — Standalone validation script verifying frontmatter, structure, and required policy coverage.

## Validation

Run from the BrowserPilot repository root:

```powershell
python skill/browserpilot/scripts/check_skill.py
```

## Notes

- BrowserPilot keeps its Chrome profile isolated from personal Chrome profiles (`%LOCALAPPDATA%\BrowserPilot\chrome-profile` by default).
- Installation into desktop and command-line AI apps and `.zip` skill packaging are handled separately in Phase 9.
