"""Unified AssistFlow runtime combining AssistLexFlow, AssistVoxFlow, and Hermes AIAgent."""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable

from .llm import AssistLexBridge, AssistLLMBridge, LLMConfig
from .voice import AssistVoxBridge, VoiceConfig


@dataclass(slots=True)
class TurnTiming:
    agent_init_ms: float
    first_token_ms: float
    total_turn_ms: float
    response_chars: int
    relay_requests: int
    relay_bytes_saved: int
    relay_opt_us: int


class AssistFlowRuntime:
    """High-level runtime wiring AssistLexFlow + AssistVoxFlow into Hermes ``AIAgent``."""

    def __init__(
        self,
        llm_config: LLMConfig | None = None,
        voice_config: VoiceConfig | None = None,
    ) -> None:
        self.llm = AssistLexBridge(llm_config)
        self.voice = AssistVoxBridge(voice_config)
        self.last_agent_init_ms: float = 0.0
        self.last_prewarm_ms: float = 0.0

    def start(self) -> AssistFlowRuntime:
        self.llm.start()
        return self

    def close(self) -> None:
        try:
            self.voice.close()
        finally:
            self.llm.close()

    def __enter__(self) -> AssistFlowRuntime:
        return self.start()

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def create_agent(self, **overrides: Any):
        from run_agent import AIAgent

        kwargs = self.llm.to_agent_kwargs()
        kwargs.update(overrides)
        t0 = time.perf_counter()
        agent = AIAgent(**kwargs)
        self.last_agent_init_ms = (time.perf_counter() - t0) * 1000.0
        return agent

    def prewarm(self, agent: Any, *, slot_id: int = 0) -> float:
        """Warm the local Relay/KV slot with the static ``system_prompt + tools`` prefix.

        Eliminates cold Turn-1 prompt prefill latency during live voice/agent sessions
        by evaluating the static prefix into ``slot_id`` during startup. No-op for
        ``external_api`` mode so remote API credits are never spent on prewarm.
        """
        if self.llm.config.mode == "external_api" or not self.llm.base_url:
            self.last_prewarm_ms = 0.0
            return 0.0

        t0 = time.perf_counter()
        sys_msg = getattr(agent, "system_message", None)
        build_fn = getattr(agent, "_build_system_prompt", None)
        if callable(build_fn):
            system_prompt = build_fn(sys_msg)
        else:
            system_prompt = str(sys_msg or "")

        payload: dict[str, Any] = {
            "model": self.llm.model,
            "messages": [{"role": "system", "content": system_prompt}],
            "max_tokens": 1,
            "temperature": 0,
            "cache_prompt": True,
            "stream": False,
        }
        tools = getattr(agent, "tools", None)
        if tools:
            payload["tools"] = list(tools)

        url = f"{self.llm.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "X-AssistLexFlow-Slot": str(int(slot_id)),
        }
        if self.llm.api_key:
            headers["Authorization"] = f"Bearer {self.llm.api_key}"

        req = urllib.request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        timeout_s = max(5.0, float(self.llm.config.timeout_ms) / 1000.0)
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            resp.read()

        self.last_prewarm_ms = (time.perf_counter() - t0) * 1000.0
        return self.last_prewarm_ms

    def run_turn(
        self,
        agent: Any,
        prompt: str,
        *,
        conversation_history: list[dict[str, Any]] | None = None,
        on_delta: Callable[[str | None], None] | None = None,
    ) -> tuple[str, TurnTiming, dict[str, Any]]:
        before = self.llm.relay_stats()
        prev_delta_cb = getattr(agent, "stream_delta_callback", None)

        first_token_at: float | None = None
        t0 = time.perf_counter()

        def _delta_hook(chunk: str | None) -> None:
            nonlocal first_token_at
            if chunk and first_token_at is None:
                first_token_at = time.perf_counter()
            if on_delta is not None:
                on_delta(chunk)
            if prev_delta_cb is not None:
                prev_delta_cb(chunk)

        agent.stream_delta_callback = _delta_hook
        try:
            result = agent.run_conversation(
                prompt,
                conversation_history=conversation_history,
                stream_callback=_delta_hook,
            )
        finally:
            agent.stream_delta_callback = prev_delta_cb

        total_ms = (time.perf_counter() - t0) * 1000.0
        ttft_ms = (first_token_at - t0) * 1000.0 if first_token_at is not None else total_ms
        final_text = str((result or {}).get("final_response") or "")

        after = self.llm.relay_stats()
        req_delta = 0
        saved_delta = 0
        opt_delta = 0
        if before is not None and after is not None:
            req_delta = int(after.requests_total - before.requests_total)
            saved_delta = int(after.bytes_saved_total - before.bytes_saved_total)
            opt_delta = int(after.optimization_us_total - before.optimization_us_total)

        timing = TurnTiming(
            agent_init_ms=self.last_agent_init_ms,
            first_token_ms=ttft_ms,
            total_turn_ms=total_ms,
            response_chars=len(final_text),
            relay_requests=req_delta,
            relay_bytes_saved=saved_delta,
            relay_opt_us=opt_delta,
        )
        return final_text, timing, result
