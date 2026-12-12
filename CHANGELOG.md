# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-12

### Added

- Create `src/assistflow/` integration layer (`AssistFlowRuntime`, `AssistLexBridge`, `AssistVoxBridge`, `LLMConfig`, `VoiceConfig`, `TurnTiming`) supporting `local_managed`, `local_relay`, and `external_api` modes with static system-prompt + tool KV prewarm (`slot_id = 0`).
- Add `scripts/bench_live_agent.py` to measure cold/warm startup, `prewarm_ms`, TTFT, turn latency, and `AssistLexFlow` relay byte savings end to end.
- Add [docs/UI_INTEGRATION_NOTES.md](docs/UI_INTEGRATION_NOTES.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) documenting the retained REST/WebSocket/JSON-RPC/voice hook points.
- Add `Makefile`, `.editorconfig`, `COPYRIGHT`, `NOTICE`, bilingual `README.md` / `README-TR.md`, and GitHub Actions CI + CodeQL workflows.

### Changed

- Reorganize the Python codebase cleanly under `src/` (`agent/`, `approval/`, `assistflow/`, `bots/`, `browser/`, `cron/`, `gateway/`, `hermes_cli/`, `hermes_platform/`, `persistence/`, `pm/`, `providers/`, `session_rules/`, `speech/`, `terminal_backends/`, `tools/`, `tui_gateway/`, `utils/`).
- Unify `optional-skills/` into `skills/optional/` while preserving bundled `skills/` and all `17` core YAML translation packs under `locales/`.
- Set `AssistLexBridge` managed context baseline to `65536` (`prune_old_tool_outputs = False` by default so semantic turn compression stays in `agent/context_compressor.py`).

### Removed

- Remove bundled standalone frontends (`apps/`, `ui-tui/`, `web/`, `website/`), `acp_adapter/`, `plugin-catalog/`, non-core upstream plugins (`hermes-achievements`, `kanban`, `disk-cleanup`), duplicate local speech engine weights, and obsolete frontend tests.
