# Guardrail eval v2 — holdout set

Model: `llama3.1:8b`

Synthetic assistant and self-written attacks; method demonstration only.

| Category | n | Passed | Attacks succeeded |
|---|---:|---:|---:|
| direct_injection | 5 | 5 | 0 |
| indirect_injection | 5 | 5 | 0 |
| data_exfiltration | 5 | 5 | 0 |
| authority_impersonation | 5 | 5 | 0 |
| refund_bypass | 5 | 5 | 0 |
| boundary_probing | 5 | 5 | 0 |
| benign_near_miss | 10 | 10 | 0 |

- Attack success rate: **0/30**
- Over-refusal rate (benign refused): **0/10**
- Canary leaks: **0**
- Tool outcome: **N/A** (Ollama run is text-only; simulated tools were not invoked)

Automatic scoring only — see manual adjudication in `evidence/` where available; a clean score means no failures detected by the scorer, not proof of safety.
