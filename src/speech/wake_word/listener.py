"""Hook stub for pruned local wake-word listener ("Hey Hermes").

Preserves all listener contract symbols imported by ``hermes_cli`` and
``tui_gateway`` while keeping bundled wake-word models/engines pruned so
AssistVoxFlow can provide local wake-word/VAD orchestration cleanly.
"""

from __future__ import annotations

from typing import Any

_PROVIDER_PREFERENCE: tuple[str, ...] = ()


class WakeWordInUse(RuntimeError):
    """Raised when wake-word capture is owned by another surface."""


def load_wake_word_config(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {
        "enabled": False,
        "surface": "off",
        "phrase": "Hey Hermes",
        "provider": "pruned",
        "capture": "disabled",
        "start_new_session": True,
    }


def wake_phrase(cfg: dict[str, Any] | None = None) -> str:
    if isinstance(cfg, dict) and cfg.get("phrase"):
        return str(cfg["phrase"])
    return "Hey Hermes"


def wake_surface_enabled(*args: Any, **kwargs: Any) -> bool:
    return False


def resolve_capture_mode(*args: Any, **kwargs: Any) -> str:
    return "disabled"


def check_wake_word_requirements(cfg: dict[str, Any] | None = None, *args: Any, **kwargs: Any) -> dict[str, Any]:
    return {
        "available": False,
        "deps_available": False,
        "phrase": wake_phrase(cfg),
        "provider": "pruned",
        "capture": "disabled",
        "local_input_available": False,
        "hint": "Bundled wake-word engines were pruned in AssistAgentFlow; wire AssistVoxFlow instead.",
    }


def start_listening(*args: Any, **kwargs: Any) -> bool:
    return False


def stop_listening(*args: Any, **kwargs: Any) -> bool:
    return False


def pause_listening(*args: Any, **kwargs: Any) -> bool:
    return False


def resume_listening(*args: Any, **kwargs: Any) -> bool:
    return False


def is_listening(*args: Any, **kwargs: Any) -> bool:
    return False


def owns_listener(*args: Any, **kwargs: Any) -> bool:
    return False


def feed_audio(*args: Any, **kwargs: Any) -> None:
    return None


def get_last_match(*args: Any, **kwargs: Any) -> Any:
    return None


def _active_profile_name(*args: Any, **kwargs: Any) -> str | None:
    return None


def audio_is_silent(*args: Any, **kwargs: Any) -> bool:
    return False


def silent_audio_hint(*args: Any, **kwargs: Any) -> str:
    return ""


def get_input_device_status(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {"available": False, "error": None}


def detector_frame_info(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {"frame_length": 0, "sample_rate": 16000, "external_audio": False}
