# AssistFlow Architecture

AssistFlow is organized as a modular `src/` Python package tree that separates the agent loop, tool execution, persistence, channel adapters, and native runtime bridges (`AssistLexFlow` / `AssistVoxFlow`).

## Package Map (`src/`)

| Path | Responsibility |
| --- | --- |
| `src/assistflow/` | High-level runtime orchestration (`AssistFlowRuntime`), `AssistLexBridge` (`local_managed`, `local_relay`, `external_api`), `AssistVoxBridge` (`STT`, `TTS`, hardware probe), and `TurnTiming` metrics. |
| `src/run_agent.py`, `src/agent/` | `AIAgent` facade, multi-turn tool loop, prompt assembly (`system_prompt.py`), prefix-cache stabilization, `context_compressor.py`, error recovery, and `subagents/` delegation. |
| `src/tools/`, `src/toolsets.py` | Built-in file, search, terminal, browser, web, cron, and MCP tools, registered by toolset. |
| `src/persistence/`, `src/session_*` | SQLite WAL session store, message/history queries, FTS5 recall, retention, and storage safety helpers. |
| `src/terminal_backends/` | Pluggable command execution targets (local, Docker, SSH, and cloud sandbox adapters). |
| `src/gateway/`, `src/bots/`, `src/cron/` | Long-running messaging gateway (Telegram, Discord, Slack, WhatsApp, Signal, HTTP/OpenAI API server) and scheduled job runner. |
| `src/hermes_cli/`, `src/tui_gateway/` | CLI entrypoint, interactive console/config commands, FastAPI `web_routers/`, and JSON-RPC surface kept for external UI frontends. |
| `src/speech/` | Speech synthesis, transcription, and wake-word hook points for connecting `AssistVoxFlow` or remote voice providers. |
| `src/pm/`, `src/hermes_platform/` | Profile environment management, dependency syncing, and OS compatibility helpers. |

## Supporting Directories

- `plugins/` — Bundled plugin implementations (`browser/`, `computer_use/`, `config_backends/`, `memory/`).
- `skills/` — Bundled skills organized by category plus the unified `skills/optional/` catalog.
- `locales/` — 17 YAML localization packs (`af`, `ar`, `de`, `en`, `es`, `fr`, `ga`, `hu`, `it`, `ja`, `ko`, `pt`, `ru`, `tr`, `uk`, `zh`, `zh-hant`).
- `docs/` — Architectural references and [UI_INTEGRATION_NOTES.md](UI_INTEGRATION_NOTES.md).

## Request Routing Modes (`AssistLexBridge`)

1. `local_managed`: Resolves `llama-server` and `libassistlexflow`, spawns the model process with a `65536` minimum context baseline, auto-scales GPU/KV/batch flags via `assistlexflow.LocalServer`, and fronts it with an in-process `RelayServer`. Semantic turn compression remains delegated to `agent/context_compressor.py` (`prune_old_tool_outputs = False` by default).
2. `local_relay`: Attaches `assistlexflow.RelayServer` in front of a user-managed OpenAI-compatible local endpoint (`upstream_url`).
3. `external_api`: Bypasses local C++ runtimes and forwards `base_url`, `api_key`, `provider`, and `api_mode` straight to `AIAgent`.
