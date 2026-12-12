"""AssistLexFlow bridge for AssistFlow.

Supports three clean routing modes so users are never locked in:
- ``local_managed``: spawns ``llama-server`` via ``assistlexflow.LocalServer``
  with hardware auto-scaling + OOM process isolation, fronted by ``RelayServer``.
- ``local_relay``: attaches ``assistlexflow.RelayServer`` in front of any
  already-running OpenAI-compatible local server URL.
- ``external_api``: zero local runtime overhead; passes OpenAI/Anthropic/
  OpenRouter/custom API credentials straight through to ``AIAgent``.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

LLMMode = Literal["local_managed", "local_relay", "external_api"]

_DEFAULT_LLM_ROOT = Path(__file__).resolve().parents[3] / "local-lm-runtime"


def _ensure_assistlexflow_env() -> None:
    if os.environ.get("ASSISTLEXFLOW_LIB"):
        return
    for cand in (
        _DEFAULT_LLM_ROOT / "build" / "sdk" / "libassistlexflow.so",
        _DEFAULT_LLM_ROOT / "build" / "sdk" / "libassistlexflow.dylib",
        _DEFAULT_LLM_ROOT / "build" / "sdk" / "assistlexflow.dll",
    ):
        if cand.is_file():
            os.environ["ASSISTLEXFLOW_LIB"] = str(cand)
            return


def _resolve_default_server_binary() -> str | None:
    for profile in ("cuda", "metal", "vulkan", "cpu"):
        for name in ("llama-server", "llama-server.exe"):
            cand = _DEFAULT_LLM_ROOT / "build" / profile / "bin" / name
            if cand.is_file():
                return str(cand)
    return None


@dataclass(slots=True)
class LLMConfig:
    mode: LLMMode = "local_managed"

    # Common / External API
    base_url: str | None = None
    api_key: str | None = None
    model: str = "local"
    provider: str | None = None
    api_mode: str | None = None

    # Local managed llama-server
    model_path: str | None = None
    server_binary: str | None = None
    device: str | None = None
    context: int = 65536
    parallel: int = 1
    threads: int | None = None
    auto_scale: bool = True
    reasoning: str = "off"
    n_gpu_layers: str | None = None
    cache_type_k: str | None = None
    cache_type_v: str | None = None
    fit: str | None = None
    flash_attn: str | None = None
    spec_type: str | None = None
    draft_model: str | None = None
    draft_n_max: int | None = None
    startup_timeout_ms: int = 180000
    log_file: str | None = None

    # Local AssistLexFlow RelayServer
    upstream_url: str | None = None
    relay_port: int = 0
    default_slot_id: int | None = None
    sampling_profile: str = "balanced"
    enable_repetition_guard: bool = True
    compact_all_tool_json: bool = True
    compact_tool_schemas: bool = True
    sort_tools_canonically: bool = True
    prune_redundant_schema_fields: bool = True
    deduplicate_tool_outputs: bool = True
    ensure_cache_prompt: bool = True
    # Keep OFF by default so Hermes context_compressor.py owns semantic turn compression.
    prune_old_tool_outputs: bool = False
    max_connections: int = 8
    timeout_ms: int = 120000
    emit_stats_headers: bool = False


class AssistLexBridge:
    """Lifecycle wrapper around ``assistlexflow`` (LocalServer + RelayServer) or external API."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        self.config = config or LLMConfig()
        self._server: Any = None
        self._relay: Any = None
        self._started = False
        self.timings: dict[str, float] = {}

    @staticmethod
    def hardware_profile():
        _ensure_assistlexflow_env()
        import assistlexflow as alf

        return alf.hardware_profile()

    def _build_relay_config(self, upstream: str):
        _ensure_assistlexflow_env()
        import assistlexflow as alf

        slot_id = self.config.default_slot_id
        if slot_id is None and self.config.parallel > 1:
            slot_id = 0

        opt = alf.OptimizationConfig(
            compact_all_tool_json=self.config.compact_all_tool_json,
            compact_tool_schemas=self.config.compact_tool_schemas,
            sort_tools_canonically=self.config.sort_tools_canonically,
            prune_redundant_schema_fields=self.config.prune_redundant_schema_fields,
            deduplicate_tool_outputs=self.config.deduplicate_tool_outputs,
            ensure_cache_prompt=self.config.ensure_cache_prompt,
            default_slot_id=slot_id,
            prune_old_tool_outputs=self.config.prune_old_tool_outputs,
            sampling_profile=self.config.sampling_profile,
        )
        return alf.RelayConfig(
            upstream=upstream,
            port=self.config.relay_port,
            max_connections=self.config.max_connections,
            timeout_ms=self.config.timeout_ms,
            emit_stats_headers=self.config.emit_stats_headers,
            enable_repetition_guard=self.config.enable_repetition_guard,
            optimization=opt,
        )

    def start(self) -> AssistLexBridge:
        if self._started:
            return self
        self.timings.clear()

        if self.config.mode == "external_api":
            if not self.config.base_url and not self.config.provider:
                raise ValueError("LLMConfig(mode='external_api') requires base_url or provider")
            self._started = True
            return self

        _ensure_assistlexflow_env()
        import assistlexflow as alf

        if self.config.mode == "local_managed":
            if not self.config.model_path:
                raise ValueError("LLMConfig(mode='local_managed') requires model_path")
            server_bin = self.config.server_binary or _resolve_default_server_binary()
            srv_cfg = alf.ServerConfig(
                model=self.config.model_path,
                server=server_bin,
                alias=self.config.model or "local",
                device=self.config.device,
                port=0,
                context=max(int(self.config.context), 65536),
                parallel=self.config.parallel,
                threads=self.config.threads,
                reasoning=self.config.reasoning,
                auto_scale=self.config.auto_scale,
                n_gpu_layers=self.config.n_gpu_layers,
                cache_type_k=self.config.cache_type_k,
                cache_type_v=self.config.cache_type_v,
                fit=self.config.fit,
                flash_attn=self.config.flash_attn,
                spec_type=self.config.spec_type,
                draft_model=self.config.draft_model,
                draft_n_max=self.config.draft_n_max,
            )
            t0 = time.perf_counter()
            self._server = alf.LocalServer(srv_cfg)
            self._server.start(self.config.log_file)
            if not self._server.wait_ready(self.config.startup_timeout_ms):
                self._server.close()
                self._server = None
                raise RuntimeError("AssistLexFlow LocalServer did not become ready before timeout")
            self.timings["server_ready_ms"] = (time.perf_counter() - t0) * 1000.0
            upstream = f"http://127.0.0.1:{self._server.port}"
        elif self.config.mode == "local_relay":
            if not self.config.upstream_url:
                raise ValueError("LLMConfig(mode='local_relay') requires upstream_url")
            upstream = self.config.upstream_url
        else:
            raise ValueError(f"Unsupported LLMConfig mode: {self.config.mode}")

        t1 = time.perf_counter()
        self._relay = alf.RelayServer(self._build_relay_config(upstream))
        self._relay.start()
        self.timings["relay_ready_ms"] = (time.perf_counter() - t1) * 1000.0
        self._started = True
        return self

    def close(self) -> None:
        if self._relay is not None:
            try:
                self._relay.close()
            finally:
                self._relay = None
        if self._server is not None:
            try:
                self._server.close()
            finally:
                self._server = None
        self._started = False

    def __enter__(self) -> AssistLexBridge:
        return self.start()

    def __exit__(self, *_exc: object) -> None:
        self.close()

    @property
    def base_url(self) -> str | None:
        if self._relay is not None:
            return self._relay.base_url
        return self.config.base_url

    @property
    def api_key(self) -> str:
        if self.config.api_key:
            return self.config.api_key
        if self.config.mode in ("local_managed", "local_relay"):
            return "assistlexflow-local"
        return ""

    @property
    def model(self) -> str:
        return self.config.model

    def relay_stats(self):
        if self._relay is None:
            return None
        return self._relay.stats()

    def to_agent_kwargs(self) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self.model,
        }
        if self.base_url:
            kwargs["base_url"] = self.base_url
        if self.api_key:
            kwargs["api_key"] = self.api_key
        if self.config.provider:
            kwargs["provider"] = self.config.provider
        if self.config.api_mode:
            kwargs["api_mode"] = self.config.api_mode
        elif self.config.mode in ("local_managed", "local_relay"):
            kwargs["api_mode"] = "chat_completions"
        return kwargs


AssistLLMBridge = AssistLexBridge
