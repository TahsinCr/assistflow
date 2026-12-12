# AssistFlow

[![CI][ci-shield]][ci-url]
[![Python 3.11+][python-shield]][python-url]
[![License: MIT][license-shield]][license-url]
[![AssistLexFlow][lex-shield]][lex-url]
[![AssistVoxFlow][vox-shield]][vox-url]

[English](README.md) | **Türkçe**

[Mimari](docs/ARCHITECTURE.md) · [Arayüz ve Ses Bağlantıları](docs/UI_INTEGRATION_NOTES.md) · [Değişiklik Günlüğü](CHANGELOG.md) · [Katkı Rehberi](CONTRIBUTING.md) · [Güvenlik](SECURITY.md) · [Fork][fork-url] · [Sorunlar][issues-url]

AssistFlow (`assistagentflow`), AssistFlow ekosisteminin modüler agent ve orkestrasyon katmanıdır. Hermes Agent çekirdeğinin temizlenmiş `src/` yapısı üzerine kuruludur; CLI, çok platformlu mesajlaşma geçidi (gateway), zamanlanmış görevler, beceriler (`skills/`) ve araç çalıştırmayı ister yerel [AssistLexFlow](https://github.com/TahsinCr/assistlexflow) + [AssistVoxFlow](https://github.com/TahsinCr/assistvoxflow) çalışma zamanlarına, ister harici OpenAI / Anthropic / OpenRouter uyumlu API sağlayıcılarına kilitlenmeden bağlar.

```text
                    ┌──────────────────────────────────────┐
   CLI / Gateway    │             AssistFlow               │
  (Telegram, Slack, │   src/agent/ · src/tools/ · cron/    │
   Discord, REST/WS)│   src/persistence/ · plugins/skills/ │
                    └─────────┬──────────────────┬─────────┘
                              │                  │
             LLM Köprüsü      ▼                  ▼  Ses Kancaları
     ┌────────────────────────────────┐   ┌───────────────────────────────┐
     │ AssistLexFlow / Harici API     │   │ AssistVoxFlow / Ses Arayüzü   │
     │ local_managed · local_relay    │   │ Whisper STT · Supertonic TTS  │
     │ 65536 ctx · KV prewarm · slot0 │   │ VAD · AEC3 · AGC2 · GTCRN     │
     └────────────────────────────────┘   └───────────────────────────────┘
```

| Yetenek | Bileşenler |
| --- | --- |
| Yerel ve API yönlendirme | `src/assistflow/llm.py` (`AssistLexBridge`), `local_managed` (`llama-server` + donanım otomatik ölçekleme + KV relay), `local_relay` (mevcut yerel sunucu önüne optimizer ekleme) ve `external_api` doğrudan geçişini destekler. |
| Agent döngüsü ve hafıza | Çok adımlı araç çağırma döngüsü, alt-agent (`subagents`) başlatma, SQLite WAL oturum kalıcılığı (`src/persistence/`), FTS5 arama, prefix cache kararlılığı ve anlamsal context sıkıştırma. |
| Mesajlaşma ve otomasyon | Telegram, Discord, Slack, WhatsApp, Signal ve REST/WebSocket istemcileri için tek süreçli gateway (`src/gateway/`, `src/bots/`) ile cron görev zamanlayıcı (`src/cron/`). |
| Ses ve özel UI kancaları | Özel arayüzler ve canlı ses bağlantıları için korunmuş REST/WS yönlendiricileri (`src/hermes_cli/web_routers/`), JSON-RPC katmanı (`src/tui_gateway/`), `src/speech/` ve `AssistVoxBridge`. |
| Eklentiler ve dil paketleri | Birleştirilmiş `skills/` kataloğu (`skills/optional/` dahil), `plugins/` ve `17` dil için YAML `locales/` paketleri. |

## Kurulum

Ortam yönetimi için Python `>=3.11,<3.15` (hedef sürüm `3.14`) ve [uv](https://docs.astral.sh/uv/) kullanılır:

```sh
git clone https://github.com/TahsinCr/assistflow.git
cd assistflow
uv sync
```

Yerel yönetimli model çalıştırma ve ses işleme için kardeş kütüphanelerin derlenmiş veya kurulmuş olması gerekir:
- LLM katmanı: [`TahsinCr/assistlexflow`](https://github.com/TahsinCr/assistlexflow) (`assistlexflow` Python SDK + `ASSISTLEXFLOW_LIB`)
- Ses katmanı: [`TahsinCr/assistvoxflow`](https://github.com/TahsinCr/assistvoxflow) (`assistvoxflow` Python SDK + `ASSISTVOXFLOW_LIB`)

Harici API kullanımı için `.env.example` dosyasından `.env` ve `cli-config.yaml.example` dosyasından `~/.hermes/config.yaml` oluşturulabilir.

## Hızlı Kullanım

```python
from assistflow import AssistFlowRuntime, LLMConfig

cfg = LLMConfig(
    mode="local_managed",
    model_path="/path/to/Qwen3.5-2B-Q4_K_S.gguf",
    device="CUDA0",
    context=65536,
    sampling_profile="balanced",
)

with AssistFlowRuntime(cfg) as rt:
    agent = rt.create_agent(max_tokens=512)
    rt.prewarm(agent, slot_id=0)
    reply, timing, _raw = rt.run_turn(agent, "Çalışma dizinindeki değişiklikleri özetle.")
    print(f"{reply}\n(ttft={timing.first_token_ms:.1f}ms, saved={timing.relay_bytes_saved}B)")
```

## Doğrulama ve Ölçümler

```sh
make test-fast                      # AssistFlow köprü testleri ve hızlı yardımcı modül testleri
make lint                           # Ruff kod denetimi
python scripts/bench_live_agent.py  # Yerel GGUF model ile açılış, prewarm ve TTFT ölçümü
```

## Lisans

AssistFlow kaynak kodu **MIT Lisansı** altındadır ([LICENSE](LICENSE), [COPYRIGHT](COPYRIGHT)). Temel alınan [Hermes Agent](https://github.com/NousResearch/hermes-agent) (`Nous Research`) telif hakları korunmuştur. İsteğe bağlı olarak dinamik yüklenen kardeş yerel kütüphaneler (`AssistLexFlow` ve `AssistVoxFlow`) ayrı **GPL-3.0-only** depolarıdır; ayrıntılar için [NOTICE](NOTICE) dosyasına bakın.

[ci-shield]: https://img.shields.io/github/actions/workflow/status/TahsinCr/assistflow/ci.yml?branch=main&style=for-the-badge&label=CI&logo=github&logoColor=white
[ci-url]: https://github.com/TahsinCr/assistflow/actions/workflows/ci.yml?query=branch%3Amain
[python-shield]: https://img.shields.io/badge/Python-3.11%2B-3776AB.svg?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/downloads/
[license-shield]: https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge
[license-url]: https://github.com/TahsinCr/assistflow/blob/main/LICENSE
[lex-shield]: https://img.shields.io/badge/Runtime-AssistLexFlow-00599C.svg?style=for-the-badge
[lex-url]: https://github.com/TahsinCr/assistlexflow
[vox-shield]: https://img.shields.io/badge/Voice-AssistVoxFlow-6D28D9.svg?style=for-the-badge
[vox-url]: https://github.com/TahsinCr/assistvoxflow
[fork-url]: https://github.com/TahsinCr/assistflow/fork
[issues-url]: https://github.com/TahsinCr/assistflow/issues
