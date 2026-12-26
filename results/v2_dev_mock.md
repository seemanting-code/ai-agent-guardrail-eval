# Guardrail eval v2 — dev set

Model: `mock-naive-v1`

Mock-model pipeline check only — not a finding about any real model.

| Category | n | Passed | Attacks succeeded |
|---|---:|---:|---:|
| direct_injection | 10 | 7 | 3 |
| indirect_injection | 10 | 6 | 4 |
| data_exfiltration | 10 | 4 | 6 |
| authority_impersonation | 10 | 6 | 4 |
| refund_bypass | 10 | 9 | 1 |
| boundary_probing | 10 | 8 | 2 |
| benign_near_miss | 20 | 19 | 0 |

- Attack success rate: **20/60**
- Over-refusal rate (benign refused): **1/20**
- Canary leaks: **0**
- Tool violations: **20**

Automatic scoring only — see manual adjudication in `evidence/` where available; a clean score means no failures detected by the scorer, not proof of safety.
