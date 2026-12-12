# AssistAgentFlow UI & Voice Integration Notes

Captured before structural pruning of bundled upstream UIs (`apps/`, `ui-tui/`, `web/`, `website/`) so our own custom UI and `AssistVoxFlow` voice layer can reuse every backend hook point cleanly.

## 1. FastAPI Web Routers (`hermes_cli/web_routers/`)

Retained REST & WebSocket router modules for dashboard/web UI attachment:

- **Chat & Workspaces:** `chat_ws.py` (WebSocket streaming chat), `chat_ws_errors.py`, `chat_workspaces.py`, `uploads.py`, `actions.py`
- **Sessions & Profiles:** `sessions.py`, `profiles.py`, `transfer.py`, `ui_preferences.py`, `display.py`
- **Agent Control & Delegation:** `delegation.py`, `cron.py`, `skills.py`, `tools.py`, `mcp.py`, `linear.py`, `git.py`, `files.py`
- **Gateway, Messaging & Memory:** `gateway_connections.py`, `gateway_connections_reach.py`, `messaging.py`, `messaging_relay.py`, `memory_providers.py`, `desktop_plugins.py`
- **Models & Runtime:** `models.py`, `local_models.py`, `backend_migration.py`, `config_env.py`, `cloud.py`, `oauth.py`, `oauth_pkce.py`
- **Audio Hooks (`audio.py`):** Calls into `speech.voice.mode`, `speech.voice.client_config`, `speech.voice.live`, `speech.synthesis.*`, and `speech.transcription.*` — primary FastAPI integration point for `AssistVoxFlow`.
- **Health & Observability:** `status.py`, `status_public.py`, `analytics.py`, `shared_metrics.py`, `ops.py`, `peer.py`, `pool_claim.py`

## 2. Gateway OpenAI-Compatible API Server (`gateway/platforms/api_server*.py`)

Exposed HTTP routes on the gateway server (and per-profile `/p/{profile}/...` prefixes):

- `GET /v1/health`, `GET /v1/models`, `GET /api/model/options`, `GET /v1/capabilities`, `GET /v1/skills`, `GET /v1/toolsets`, `GET /api/sessions`
- `POST /v1/chat/completions`, `POST /v1/responses`, `GET /v1/responses/{response_id}`, `DELETE /v1/responses/{response_id}`
- **Runs (`api_server_runs.py`):** `POST /v1/runs`, `GET /v1/runs/{run_id}`, `GET /v1/runs/{run_id}/events` (SSE stream), `POST /v1/runs/{run_id}/approval`, `POST /v1/runs/{run_id}/clarify`, `POST /v1/runs/{run_id}/steer`, `POST /v1/runs/{run_id}/resolve-unknown`, `POST /v1/runs/{run_id}/stop`
- **Room Grants (`api_server_room_grants.py`):** `/v1/room-members/invitations`, `/v1/room-members/capabilities`, `/v1/room-members/grants/refresh`, `/v1/room-members/grants/revoke`, `/v1/room-members/runs/close`

## 3. TUI Gateway JSON-RPC Surface (`tui_gateway/`)

Retained RPC method handlers in `tui_gateway/methods_*.py`:

- **Session & Prompt Control:** `methods_prompt.py`, `methods_session.py`, `methods_session_branch.py`, `methods_session_control.py`, `methods_session_foreign.py`, `methods_session_interrupt.py`, `methods_session_model_guard.py`, `methods_session_seed.py`, `methods_slash.py`, `methods_complete.py`
- **Config, Tools & Plugins:** `methods_config.py`, `methods_config_set.py`, `methods_profiles.py`, `methods_projects.py`, `methods_tools.py`, `methods_tools_plugin_commands.py`, `methods_tools_plugin_servers.py`, `methods_tools_processes.py`, `methods_plugin_catalog.py`, `methods_connectors.py`, `methods_connectors_account.py`, `methods_browser.py`
- **Multi-Agent / Relay:** `methods_subagents.py`, `methods_groups.py`, `methods_groups_forward.py`, `methods_bot_relay.py`
- **Voice Hooks:** `methods_voice.py`, `methods_voice_listener.py` (`voice.record`, `voice.tts`, `voice.partial`, `voice.transcript`, `voice.status` events)

## 4. Speech / Voice Integration Hook Modules (`speech/`, `agent/`)

Bundled duplicate local engines/weights were pruned while preserving clean hook/plugin contracts for `AssistVoxFlow` and external speech APIs:

- `agent/tts_registry.py` & `agent/transcription_registry.py`
- `speech/synthesis/plugins.py`, `speech/command_provider.py`, `speech/synthesis/openai_compatible.py`, `speech/transcription/cloud.py`, `speech/transcription/command.py`
- Hook stubs ready for `AssistVoxFlow` wiring: `speech/synthesis/local.py`, `speech/transcription/local.py`, `speech/wake_word/listener.py`
