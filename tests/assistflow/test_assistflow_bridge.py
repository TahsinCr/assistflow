"""Offline unit tests for the AssistFlow integration bridge."""

from __future__ import annotations

import pytest

from assistflow import (
    AssistFlowRuntime,
    AssistLexBridge,
    AssistLLMBridge,
    AssistVoxBridge,
    LLMConfig,
    VoiceConfig,
)


def test_llm_config_defaults_and_alias() -> None:
    assert AssistLLMBridge is AssistLexBridge
    cfg = LLMConfig()
    assert cfg.mode == "local_managed"
    assert cfg.context == 65536
    assert cfg.prune_old_tool_outputs is False
    assert cfg.ensure_cache_prompt is True
    assert cfg.compact_all_tool_json is True


def test_external_api_mode_requires_base_url_or_provider() -> None:
    bridge = AssistLexBridge(LLMConfig(mode="external_api"))
    with pytest.raises(ValueError, match="requires base_url or provider"):
        bridge.start()


def test_external_api_passthrough_kwargs_and_prewarm_noop() -> None:
    cfg = LLMConfig(
        mode="external_api",
        base_url="https://api.example.com/v1",
        api_key="test-token",
        model="gpt-4.1",
        provider="openai",
    )
    with AssistFlowRuntime(cfg) as rt:
        kwargs = rt.llm.to_agent_kwargs()
        assert kwargs == {
            "model": "gpt-4.1",
            "base_url": "https://api.example.com/v1",
            "api_key": "test-token",
            "provider": "openai",
        }
        assert rt.prewarm(object(), slot_id=0) == 0.0
        assert rt.last_prewarm_ms == 0.0


def test_local_mode_agent_kwargs_shape() -> None:
    bridge = AssistLexBridge(LLMConfig(mode="local_relay", upstream_url="http://127.0.0.1:8080"))
    kwargs = bridge.to_agent_kwargs()
    assert kwargs["model"] == "local"
    assert kwargs["api_key"] == "assistlexflow-local"
    assert kwargs["api_mode"] == "chat_completions"


def test_voice_bridge_lazy_validation() -> None:
    with AssistVoxBridge(VoiceConfig()) as vox:
        with pytest.raises(ValueError, match="stt_model_path"):
            vox.ensure_stt()
        with pytest.raises(ValueError, match="tts_model_path"):
            vox.ensure_tts()
