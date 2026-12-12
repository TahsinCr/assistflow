# Security Policy

## Reporting a Vulnerability

If you find a security issue in AssistFlow (such as credential leaks, SSRF bypasses, path traversal in file/plugin installers, gateway auth bypasses, or command approval bugs), please **do not** open a public issue or PR.

Report it privately via GitHub Security Advisories on [`TahsinCr/assistflow`](https://github.com/TahsinCr/assistflow/security/advisories/new) with:

- Affected module and line range (e.g. `src/tools/file_tools.py:120-150`)
- Steps to reproduce against `main`
- Environment details (OS, Python version, terminal backend)
- Impact and which trust boundary is crossed

## Trust Model

AssistFlow is a single-tenant agent host. By default, commands run under the operator's host user account. Against an untrusted prompt or tool payload, **OS-level container/VM isolation** (Docker, SSH, or sandbox terminal backends) is the load-bearing boundary — in-process allowlists, URL checks (`src/utils/`), and approval prompts are defense-in-depth layers.

Keep secrets in profile `.env` files (`0600`) rather than `config.yaml`, and never commit local `.env` or API credentials.
