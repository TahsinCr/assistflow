from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from assistflow import AssistFlowRuntime, AssistLexBridge, AssistLLMBridge, AssistVoxBridge, LLMConfig


class _MockOpenAIHandler(BaseHTTPRequestHandler):
    seen_payloads: list[dict] = []
    seen_headers: list[dict[str, str]] = []

    def do_GET(self) -> None:  # noqa: N802
        if self.path.endswith("/models"):
            body = json.dumps({"object": "list", "data": [{"id": "local", "object": "model"}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        payload = json.loads(raw.decode("utf-8"))
        _MockOpenAIHandler.seen_payloads.append(payload)
        _MockOpenAIHandler.seen_headers.append({k.lower(): v for k, v in self.headers.items()})

        if payload.get("stream"):
            chunks = [
                {
                    "id": "chatcmpl-mock",
                    "object": "chat.completion.chunk",
                    "model": payload.get("model", "local"),
                    "choices": [{"index": 0, "delta": {"role": "assistant", "content": "Merhaba "}}],
                },
                {
                    "id": "chatcmpl-mock",
                    "object": "chat.completion.chunk",
                    "model": payload.get("model", "local"),
                    "choices": [{"index": 0, "delta": {"content": "AssistFlow!"}}],
                },
                {
                    "id": "chatcmpl-mock",
                    "object": "chat.completion.chunk",
                    "model": payload.get("model", "local"),
                    "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 24, "completion_tokens": 3, "total_tokens": 27},
                },
            ]
            sse = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
            raw_sse = sse.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(raw_sse)))
            self.end_headers()
            self.wfile.write(raw_sse)
            return

        reply = {
            "id": "chatcmpl-mock",
            "object": "chat.completion",
            "model": payload.get("model", "local"),
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "Merhaba AssistFlow!"},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 24, "completion_tokens": 3, "total_tokens": 27},
        }
        raw_reply = json.dumps(reply).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw_reply)))
        self.end_headers()
        self.wfile.write(raw_reply)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def test_native_bridges_hardware_discovery() -> None:
    from agent.model_metadata import MINIMUM_CONTEXT_LENGTH

    assert MINIMUM_CONTEXT_LENGTH == 64_000
    assert AssistLLMBridge is AssistLexBridge
    llm_hw = AssistLexBridge.hardware_profile()
    vox_hw = AssistVoxBridge.hardware_profile()
    assert llm_hw.cpu_cores >= 1
    assert llm_hw.ram_total_mb > 0
    assert vox_hw.cpu_cores >= 1
    assert vox_hw.ram_mb > 0
    assert AssistVoxBridge.version() == "1.3.0"


def test_external_api_mode_passthrough() -> None:
    cfg = LLMConfig(
        mode="external_api",
        base_url="https://api.openai.com/v1",
        api_key="sk-test-key",
        model="gpt-4o-mini",
        provider="openai",
    )
    with AssistFlowRuntime(cfg) as rt:
        kwargs = rt.llm.to_agent_kwargs()
        assert kwargs["base_url"] == "https://api.openai.com/v1"
        assert kwargs["api_key"] == "sk-test-key"
        assert kwargs["model"] == "gpt-4o-mini"
        assert kwargs["provider"] == "openai"
        assert rt.llm.relay_stats() is None
        agent = rt.create_agent(
            quiet_mode=True,
            skip_context_files=True,
            skip_memory=True,
            skip_background_review=True,
            enabled_toolsets=[],
        )
        assert rt.prewarm(agent) == 0.0


def test_live_agent_turn_and_prewarm_through_assistlexflow_relay() -> None:
    _MockOpenAIHandler.seen_payloads.clear()
    _MockOpenAIHandler.seen_headers.clear()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _MockOpenAIHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        up_url = f"http://127.0.0.1:{srv.server_address[1]}"
        cfg = LLMConfig(
            mode="local_relay",
            upstream_url=up_url,
            model="local",
            sampling_profile="balanced",
        )
        with AssistFlowRuntime(cfg) as rt:
            agent = rt.create_agent(
                quiet_mode=True,
                skip_context_files=True,
                skip_memory=True,
                skip_background_review=True,
                enabled_toolsets=[],
            )
            prewarm_ms = rt.prewarm(agent, slot_id=0)
            assert prewarm_ms > 0.0
            assert len(_MockOpenAIHandler.seen_payloads) >= 1
            warm_payload = _MockOpenAIHandler.seen_payloads[-1]
            assert warm_payload.get("max_tokens") == 1
            assert warm_payload.get("id_slot") == 0
            assert warm_payload.get("cache_prompt") is True

            deltas: list[str] = []
            text, timing, _raw = rt.run_turn(
                agent,
                "Selam",
                on_delta=lambda chunk: deltas.append(chunk) if chunk else None,
            )
            assert "AssistFlow!" in text
            assert timing.relay_requests >= 1
            assert rt.llm.relay_stats().requests_total >= 2
            assert timing.total_turn_ms > 0.0
            assert len(_MockOpenAIHandler.seen_payloads) >= 2
            seen = _MockOpenAIHandler.seen_payloads[-1]
            assert seen.get("cache_prompt") is True
            assert "temperature" in seen
    finally:
        srv.shutdown()
        srv.server_close()
