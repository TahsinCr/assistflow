"""Hook stub for pruned local TTS engines (NeuTTS, Piper, KittenTTS).

AssistAgentFlow delegates local voice synthesis to AssistVoxFlow or configured
TTS plugins/external APIs via ``speech.synthesis.plugins`` and
``speech.command_provider``.
"""

from __future__ import annotations

from typing import Any

_LOCAL_TTS_MODEL_CACHES: dict[str, dict[str, Any]] = {"piper": {}, "kittentts": {}}

_PRUNED_MSG = (
    "Bundled local TTS engines (Piper/KittenTTS/NeuTTS) were pruned in AssistAgentFlow; "
    "connect AssistVoxFlow or configure a TTS plugin / API provider."
)


def _load_piper_voice_for_config(cfg: dict[str, Any]) -> tuple[Any, ...]:
    raise RuntimeError(_PRUNED_MSG)


def _load_kittentts_model_for_config(cfg: dict[str, Any]) -> tuple[Any, ...]:
    raise RuntimeError(_PRUNED_MSG)


def _generate_piper_tts(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise RuntimeError(_PRUNED_MSG)


def _generate_kittentts(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise RuntimeError(_PRUNED_MSG)


def _generate_neutts(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise RuntimeError(_PRUNED_MSG)
