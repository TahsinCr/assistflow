# AssistFlow

[![CI][ci-shield]][ci-url]
[![Python 3.11+][python-shield]][python-url]
[![License: MIT][license-shield]][license-url]
[![AssistLexFlow][lex-shield]][lex-url]
[![AssistVoxFlow][vox-shield]][vox-url]

**English** | [Türkçe](README-TR.md)

[Architecture](docs/ARCHITECTURE.md) · [UI & Voice Hooks](docs/UI_INTEGRATION_NOTES.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Fork][fork-url] · [Issues][issues-url]

AssistFlow (`assistagentflow`) is the modular agent orchestration layer of the AssistFlow runtime family. Built on a refactored `src/` fork of Hermes Agent, it connects the CLI, multi-platform messaging gateway, scheduled jobs, skills, and tool execution to either local GGUF inference via [AssistLexFlow](https://github.com/TahsinCr/assistlexflow) and voice via [AssistVoxFlow](https://github.com/TahsinCr/assistvoxflow), or any external OpenAI / Anthropic / OpenRouter compatible API without lock-in.

```text
                    ┌──────────────────────────────────────┐
   CLI / Gateway    │             AssistFlow               │
  (Telegram, Slack, │   src/agent/ · src/tools/ · cron/    │
   Discord, REST/WS)│   src/persistence/ · plugins/skills/ │
                    └─────────┬──────────────────┬─────────┘
                              │                  │
             LLM Bridge       ▼                  ▼  Voice Hooks
     ┌────────────────────────────────┐   ┌───────────────────────────────┐
     │ AssistLexFlow / External APIs  │   │ AssistVoxFlow / Speech Hooks  │
     │ local_managed · local_relay    │   │ Whisper STT · Supertonic TTS  │
     │ 65536 ctx · KV prewarm · slot0 │   │ VAD · AEC3 · AGC2 · GTCRN     │
     └────────────────────────────────┘   └───────────────────────────────┘
```

| Capability | Components |
| --- | --- |
| Local & API LLM routing | `src/assistflow/llm.py` (`AssistLexBridge`) supports `local_managed` (`llama-server` + auto hardware scaling + KV relay), `local_relay` (attach optimizer to an existing local endpoint), and direct `external_api` passthrough. |
| Agent loop & recall | Multi-step tool-calling loop, subagent spawning, SQLite WAL session persistence (`src/persistence/`), FTS5 search, prompt prefix stabilization, and semantic context compression. |
| Messaging & automation | Single-process gateway for Telegram, Discord, Slack, WhatsApp, Signal, and REST/WebSocket clients (`src/gateway/`, `src/bots/`), plus cron scheduling (`src/cron/`). |
| Voice & UI hook surfaces | Retained REST/WS endpoints (`src/hermes_cli/web_routers/`), JSON-RPC bridge (`src/tui_gateway/`), and `src/speech/` + `AssistVoxBridge` contracts for custom Rust/desktop UIs and live voice sessions. |
| Extensions & locales | Bundled + optional `skills/` catalog, `plugins/` (`browser`, `computer_use`, `memory`, `config_backends`), and `17` core YAML `locales/`. |

## Setup

Python `>=3.11,<3.15` (target runtime `3.14`) and [uv](https://docs.astral.sh/uv/) are used for environment management:

```sh
git clone https://github.com/TahsinCr/assistflow.git
cd assistflow
uv sync
```

For managed local inference and voice support, build or install the sibling native SDKs:
- LLM runtime: [`TahsinCr/assistlexflow`](https://github.com/TahsinCr/assistlexflow) (`assistlexflow` Python package + `ASSISTLEXFLOW_LIB`)
- Voice runtime: [`TahsinCr/assistvoxflow`](https://github.com/TahsinCr/assistvoxflow) (`assistvoxflow` Python package + `ASSISTVOXFLOW_LIB`)

External cloud/API providers work out of the box using `.env` (copied from `.env.example`) and `~/.hermes/config.yaml` (seeded from `cli-config.yaml.example`).

## Usage

### Local Managed Runtime (`AssistLexFlow` + `AssistFlowRuntime`)

```python
from assistflow import AssistFlowRuntime, LLMConfig

cfg = LLMConfig(
    mode="local_managed",
    model_path="/path/to/Qwen3.5-2B-Q4_K_S.gguf",
    device="CUDA0",
    context=65536,
    sampling_profile="balanced",
)

with AssistFlowRuntime(cfg) as rt:
    agent = rt.create_agent(max_tokens=512)
    rt.prewarm(agent, slot_id=0)
    reply, timing, _raw = rt.run_turn(agent, "Summarize current workspace status.")
    print(f"{reply}\n(ttft={timing.first_token_ms:.1f}ms, saved={timing.relay_bytes_saved}B)")
```

### External API Passthrough

```python
from assistflow import AssistFlowRuntime, LLMConfig

cfg = LLMConfig(
    mode="external_api",
    base_url="https://api.openai.com/v1",
    api_key="sk-...",
    model="gpt-4.1",
)

with AssistFlowRuntime(cfg) as rt:
    agent = rt.create_agent()
    reply, timing, _ = rt.run_turn(agent, "Check git status.")
```

## Verification & Benchmarks

```sh
make test-fast                  # Run AssistFlow bridge + fast offline utility tests
make lint                       # Run Ruff lint checks
python scripts/bench_live_agent.py  # Measure startup, prewarm, and TTFT on a local GGUF model
```

## Repository Structure

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the `src/` package map and [docs/UI_INTEGRATION_NOTES.md](docs/UI_INTEGRATION_NOTES.md) for HTTP, WebSocket, JSON-RPC, and audio hook contracts.

## License

AssistFlow source code is licensed under the **MIT License** ([LICENSE](LICENSE), [COPYRIGHT](COPYRIGHT)), preserving upstream copyrights from [Hermes Agent](https://github.com/NousResearch/hermes-agent) (`Nous Research`) alongside AssistFlow additions (`TahsinCr`). Companion native libraries (`AssistLexFlow` and `AssistVoxFlow`) are separate `GPL-3.0-only` repositories loaded dynamically when enabled; see [NOTICE](NOTICE).

[ci-shield]: https://img.shields.io/github/actions/workflow/status/TahsinCr/assistflow/ci.yml?branch=main&style=for-the-badge&label=CI&logo=github&logoColor=white
[ci-url]: https://github.com/TahsinCr/assistflow/actions/workflows/ci.yml?query=branch%3Amain
[python-shield]: https://img.shields.io/badge/Python-3.11%2B-3776AB.svg?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/downloads/
[license-shield]: https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge
[license-url]: https://github.com/TahsinCr/assistflow/blob/main/LICENSE
[lex-shield]: https://img.shields.io/badge/Runtime-AssistLexFlow-00599C.svg?style=for-the-badge
[lex-url]: https://github.com/TahsinCr/assistlexflow
[vox-shield]: https://img.shields.io/badge/Voice-AssistVoxFlow-6D28D9.svg?style=for-the-badge
[vox-url]: https://github.com/TahsinCr/assistvoxflow
[fork-url]: https://github.com/TahsinCr/assistflow/fork
[issues-url]: https://github.com/TahsinCr/assistflow/issues
