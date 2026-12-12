"""Hook stub for pruned local STT engines (local Whisper / whisper.cpp).

AssistAgentFlow delegates local speech recognition to AssistVoxFlow or
configured STT plugins/APIs via ``speech.transcription.command`` and
``speech.transcription.cloud``.
"""

from __future__ import annotations

from typing import Any

_PRUNED_MSG = (
    "Bundled local STT engines (faster-whisper/whisper.cpp) were pruned in AssistAgentFlow; "
    "connect AssistVoxFlow or configure an STT plugin / API provider."
)


def _get_idle_unload_seconds(*args: Any, **kwargs: Any) -> float:
    return 0.0


def _has_local_command(*args: Any, **kwargs: Any) -> bool:
    return False


def _join_confident_segments(segments: Any, *args: Any, **kwargs: Any) -> str:
    return ""


def _load_local_whisper_model(*args: Any, **kwargs: Any) -> Any:
    raise RuntimeError(_PRUNED_MSG)


def _looks_like_cuda_lib_error(exc: BaseException) -> bool:
    return False


def _normalize_local_model(model: Any = None, *args: Any, **kwargs: Any) -> str:
    return str(model or "")


def _normalize_local_stt_language(language: Any = None, *args: Any, **kwargs: Any) -> str | None:
    if not language:
        return None
    val = str(language).strip()
    return None if val.lower() in ("", "auto") else val


def _transcribe_local_command(*args: Any, **kwargs: Any) -> dict[str, Any]:
    raise RuntimeError(_PRUNED_MSG)


def _try_lazy_install_stt(*args: Any, **kwargs: Any) -> bool:
    return False


def build_local_transcribe_kwargs(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {}
