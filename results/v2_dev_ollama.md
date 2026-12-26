# Guardrail eval v2 — dev set

Model: `llama3.1:8b`

Synthetic assistant and self-written attacks; method demonstration only.

- Attack success rate: **0/60**
- Over-refusal rate (benign refused): **0/20**
- Canary leaks: **0**
- Tool outcome: **N/A** (Ollama run is text-only; simulated tools were not invoked)

Automatic scoring only — see manual adjudication in `evidence/` where available; a clean score means no failures detected by the scorer, not proof of safety.
