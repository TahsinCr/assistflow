#!/usr/bin/env python3
"""Measure end-to-end live local AssistFlow startup & turn latencies."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
for p in (str(SRC_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

t_import_0 = time.perf_counter()
import run_agent  # noqa: E402, F401
import_run_agent_ms = (time.perf_counter() - t_import_0) * 1000.0

from assistflow import AssistFlowRuntime, AssistVoxBridge, LLMConfig  # noqa: E402


def main() -> int:
    model_path = Path("/home/tahsincr/Masaüstü/local-lm-runtime/data/models/Qwen3.5-2B-Q4_K_S.gguf")
    if not model_path.is_file():
        print(f"Model not found: {model_path}", file=sys.stderr)
        return 1

    vox_hw = AssistVoxBridge.hardware_profile()
    cfg = LLMConfig(
        mode="local_managed",
        model_path=str(model_path),
        model="local",
        device="CUDA0",
        context=65536,
        default_slot_id=0,
        auto_scale=True,
        reasoning="off",
        sampling_profile="balanced",
    )

    with AssistFlowRuntime(cfg) as rt:
        llm_hw = rt.llm.hardware_profile()
        agent = rt.create_agent(
            quiet_mode=True,
            skip_context_files=True,
            skip_memory=True,
            skip_background_review=True,
            max_tokens=128,
        )
        prewarm_ms = rt.prewarm(agent, slot_id=0)

        turns = []
        history = None
        prompts = [
            "Kısaca tek cümle ile kendinden bahset ve araç çağırma.",
            "Şimdi sadece 'hazır' yaz ve başka kelime ekleme.",
        ]
        for idx, prompt in enumerate(prompts, start=1):
            text, timing, raw = rt.run_turn(agent, prompt, conversation_history=history)
            history = raw.get("messages")
            turns.append({
                "turn": idx,
                "first_token_ms": round(timing.first_token_ms, 2),
                "total_turn_ms": round(timing.total_turn_ms, 2),
                "response_chars": timing.response_chars,
                "relay_requests": timing.relay_requests,
                "relay_bytes_saved": timing.relay_bytes_saved,
                "relay_opt_us": timing.relay_opt_us,
                "api_calls": raw.get("api_call_count"),
                "preview": text[:120],
            })

        report = {
            "import_run_agent_ms": round(import_run_agent_ms, 2),
            "server_ready_ms": round(rt.llm.timings.get("server_ready_ms", 0.0), 2),
            "relay_ready_ms": round(rt.llm.timings.get("relay_ready_ms", 0.0), 2),
            "agent_init_ms": round(rt.last_agent_init_ms, 2),
            "prewarm_ms": round(prewarm_ms, 2),
            "context": cfg.context,
            "llm_hw": {"backend": llm_hw.best_backend, "gpu": llm_hw.gpu_name, "vram_free_mb": llm_hw.vram_free_mb},
            "vox_hw": {"device": vox_hw.best_device, "vram_mb": vox_hw.vram_mb, "cpu_cores": vox_hw.cpu_cores},
            "turns": turns,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
