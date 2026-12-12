# Contributing to AssistFlow

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/UI_INTEGRATION_NOTES.md](docs/UI_INTEGRATION_NOTES.md) for the `src/` module layout and integration hooks.

## Development Setup

```bash
# Sync dependencies with uv (Python 3.14)
make sync

# Run AssistFlow bridge & fast utility unit tests
make test-fast

# Run full offline unit test suite (requires test/dev extras in .venv)
make test

# Run Ruff lint checks
make lint
```

## Code Standards

- **Layout:** All Python runtime packages live under `src/` (`agent/`, `assistflow/`, `gateway/`, `hermes_cli/`, `persistence/`, `tools/`, `bots/`, `browser/`, `cron/`, `speech/`, `pm/`, `utils/`).
- **Formatting & Lint:** Follow `ruff.toml` (`line-length = 88`, Python `>=3.11,<3.15` runtime compatibility, no bare `except Exception: pass` around non-trivial failures).
- **API neutrality:** Any change to `src/assistflow/` or agent model routing must preserve `external_api` parity alongside `local_managed` and `local_relay`.
- **Attribution:** Record new external dependencies or bundled assets in `NOTICE` and respect upstream MIT notices in `LICENSE`.

## Pull Requests

1. Keep commits focused and use Conventional Commits (`feat(assistflow): ...`, `fix(gateway): ...`, `test(utils): ...`).
2. Run affected tests (`make test-fast` / targeted `pytest`) before pushing.
3. Update `CHANGELOG.md` under `[Unreleased]` for user-visible changes.
