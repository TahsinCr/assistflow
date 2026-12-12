"""Speech hook and plugin interfaces for AssistAgentFlow.

Bundled duplicate local speech engines (whisper.cpp, Piper, KittenTTS, NeuTTS,
openWakeWord/sherpa-onnx weights) are pruned in AssistAgentFlow in favor of
connecting AssistVoxFlow or configuring external/plugin speech providers via:

- ``synthesis``: TTS provider dispatch, plugin registry, delivery, streaming.
- ``transcription``: STT provider dispatch, audio prep, cloud/command/plugin hooks.
- ``voice``: voice mode orchestration and live audio client hooks.
- ``wake_word``: wake-word listener hook surface (no-op stub when pruned).
"""
