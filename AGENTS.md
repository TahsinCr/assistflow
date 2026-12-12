# AssistFlow — Repository Guide

## Overview

AssistFlow is the agent orchestration layer of the AssistFlow ecosystem:

- **Voice runtime:** [`AssistVoxFlow`](https://github.com/TahsinCr/assistvoxflow) (`Speech <-> Text`, VAD, AEC3/AGC2, GTCRN)
- **LLM runtime:** [`AssistLexFlow`](https://github.com/TahsinCr/assistlexflow) (`llama-server` process manager, KV-cache relay, RFC 8259 tool/prompt compaction)
- **Agent core:** This repository (`src/`), forked and restructured from Hermes Agent.

It supports both local GGUF inference via `AssistLexFlow` (`local_managed` / `local_relay`) and cloud OpenAI/Anthropic/OpenRouter/custom endpoints (`external_api`) without vendor lock-in.

## Directory Layout

```text
assistagentflow/
├── src/
│   ├── assistflow/         # AssistFlowRuntime, AssistLexBridge, AssistVoxBridge
│   ├── agent/              # Turn loop, prompt caching, context compressor, subagents
│   ├── tools/              # Built-in tools + toolset definitions
│   ├── gateway/            # Multi-platform messaging gateway & OpenAI-compatible HTTP server
│   ├── bots/               # Platform bot adapters (Telegram, Discord, Slack, WhatsApp, ...)
│   ├── browser/            # Browser automation provider interfaces
│   ├── cron/               # Scheduled automation runner
│   ├── hermes_cli/         # CLI entry points and FastAPI web_routers/
│   ├── tui_gateway/        # JSON-RPC bridge kept for external/custom UI clients
│   ├── speech/             # Voice synthesis/transcription/wake-word hook interfaces
│   ├── persistence/        # SQLite WAL session and state persistence
│   ├── terminal_backends/  # Local, Docker, SSH, sandbox execution backends
│   └── pm/                 # Package/plugin environment manager
├── plugins/                # Bundled plugins (browser, computer_use, memory, config_backends)
├── skills/                 # Bundled skills + optional/ catalog
├── locales/                # 17 YAML UI/runtime locale packs
├── scripts/                # Benchmarking and utility scripts
├── docs/                   # ARCHITECTURE.md and UI_INTEGRATION_NOTES.md
└── tests/                  # Unit, contract, and integration test suite
```

Each major subdirectory keeps its own `AGENTS.md` with local invariants. Keep changes scoped and respect `pyproject.toml` dependency pinning and `ruff.toml` formatting/lint rules.

## Verification

- `make test-fast` runs `src/assistflow/` bridge tests and fast offline utility unit tests.
- `make lint` runs `ruff check`.
- Keep tests runnable without network access or paid API keys unless marked `integration` or `live`.
