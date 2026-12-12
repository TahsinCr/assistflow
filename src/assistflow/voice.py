"""AssistVoxFlow bridge for AssistFlow."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_DEFAULT_VOX_ROOT = Path(__file__).resolve().parents[3] / "local-voice-runtime"


def _ensure_assistvoxflow_env() -> None:
    if os.environ.get("ASSISTVOXFLOW_LIB"):
        return
    for cand in (
        _DEFAULT_VOX_ROOT / "build" / "libassistvoxflow.so",
        _DEFAULT_VOX_ROOT / "build" / "libassistvoxflow.dylib",
        _DEFAULT_VOX_ROOT / "build" / "assistvoxflow.dll",
    ):
        if cand.is_file():
            os.environ["ASSISTVOXFLOW_LIB"] = str(cand)
            return


@dataclass(slots=True)
class VoiceConfig:
    enabled: bool = False
    backend: str = "auto"
    stt_model_path: str | None = None
    tts_model_path: str | None = None
    language: str = "tr"


class AssistVoxBridge:
    """Lazy wrapper around ``assistvoxflow`` (STT / TTS / Hardware)."""

    def __init__(self, config: VoiceConfig | None = None) -> None:
        self.config = config or VoiceConfig()
        self._stt: Any = None
        self._tts: Any = None

    @staticmethod
    def version() -> str:
        _ensure_assistvoxflow_env()
        import assistvoxflow as avf

        return avf.__version__

    @staticmethod
    def hardware_profile():
        _ensure_assistvoxflow_env()
        import assistvoxflow as avf

        return avf.hardware_profile()

    @staticmethod
    def capabilities():
        _ensure_assistvoxflow_env()
        import assistvoxflow as avf

        return avf.capabilities()

    def ensure_stt(self):
        if self._stt is None:
            if not self.config.stt_model_path:
                raise ValueError("VoiceConfig.stt_model_path is required to initialize STT")
            _ensure_assistvoxflow_env()
            import assistvoxflow as avf

            self._stt = avf.STT(
                model=self.config.stt_model_path,
                language=self.config.language,
                backend=self.config.backend,
            )
        return self._stt

    def ensure_tts(self):
        if self._tts is None:
            if not self.config.tts_model_path:
                raise ValueError("VoiceConfig.tts_model_path is required to initialize TTS")
            _ensure_assistvoxflow_env()
            import assistvoxflow as avf

            self._tts = avf.TTS(
                model=self.config.tts_model_path,
                backend=self.config.backend,
            )
        return self._tts

    def close(self) -> None:
        if self._stt is not None:
            try:
                self._stt.close()
            finally:
                self._stt = None
        if self._tts is not None:
            try:
                self._tts.close()
            finally:
                self._tts = None

    def __enter__(self) -> AssistVoxBridge:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()
