# Running BrowserPilot with Local Ollama Models

BrowserPilot is designed to work with local models served by **Ollama** (`http://localhost:11434`) inside **Msty**, **VS Code (Cline / Roo Code / Continue)**, or any MCP-compatible local client.

## 1. Model Selection (16 GB RAM / CPU-Only Laptop)

| Model | Size | Best Role in BrowserPilot |
|---|---|---|
| `gemma3:4b` | 3.4 GB | **Default Operator** — Fast on CPU, strong instruction following, and supports **vision/screenshot fallback** when DOM controls are unlabeled. |
| `phi4-mini:latest` | 2.5 GB | **Fast Planner** — Quick step decomposition, form-field mapping, and verification checks. |
| `qwen3:8b` | 5.2 GB | **Deep Reasoning / Complex Flows** — Best tool-calling accuracy on dense multi-step portals (slower on CPU). |
| `qwen2.5-coder:7b` | 4.7 GB | **Technical / Selector Heavy Pages** — Strong structured JSON/DOM reasoning. |
| `llama3.2:3b` | 2.0 GB | **Lightweight Tasks** — Fast page summarization and simple Tier-1 lookups. |
| `nomic-embed-text:latest` | 274 MB | **Knowledge Stack Embeddings** — Index `SKILL.md` and `references/*.md` in Msty for quick retrieval. |

## 2. Prompting & Context Discipline for 3B–8B Models

Smaller local models perform best when you keep tool loops tight:
1. **Context Window (`num_ctx`):** Set context length to **8192** (or **16384** if free RAM allows) in Msty/Ollama so MCP tool definitions and `browser_snapshot` outputs are not truncated.
2. **Temperature:** Use low temperature (`0.1` – `0.2`) for reliable JSON tool arguments and exact `bp_*` approval IDs.
3. **One Action Per Turn:** Execute one Playwright/BrowserPilot tool call, inspect the returned state, and then decide the next step.
4. **Vision Fallback:** If a page uses `<canvas>` or unlabeled icons, switch to `gemma3:4b` so the model can inspect screenshots directly.

## 3. Using This Skill in Msty

1. **System Prompt / Persona:** Paste `SKILL.md` as the Persona / System Prompt (or attach the `browserpilot` folder to a **Knowledge Stack** using `nomic-embed-text:latest`).
2. **MCP Tools in Msty:** Add **Playwright MCP** (`npx @playwright/mcp@latest`) and **BrowserPilot MCP** in Msty's MCP settings.
3. **Select Model:** Choose **`gemma3:4b`** (or **`qwen3:8b`** for complex workflows) from the Ollama provider (`http://localhost:11434`).
