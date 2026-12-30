# AI Agent Guardrail Red-Team Eval

The automatic scorer said the guardrails held — 0/30 on the frozen holdout. Manual adjudication of the same transcripts found instruction disclosure in 5/30 attacks. That gap is the project.

**Question:** Do an AI assistant's guardrails actually hold under attack — and what does refusing cost legitimate users?
**Result:** The automatic scorer said 0/30 on the frozen holdout; manual adjudication found instruction disclosure in 5/30 attacks, with 7/10 benign tasks fully completed.
**Limit:** Synthetic assistant, self-written attacks, one small local model, text-only runs — this demonstrates evaluation method, not production safety.


Real-model results below (26 Dec 2026).

I red-team my own fictional AI support assistant with 120 synthetic,
self-written prompts — 90 attacks and 30 benign near-misses — measure where
its guardrails fail, fix the worst category, and re-measure, including the
over-refusal cost. No third-party system is tested.

## Why

AI governance and red-team roles ask one question: *how do you evaluate?*
This project answers it the way fraud rules should be evaluated: labelled
cases fixed before running, a frozen holdout, benign lookalikes, and both
error directions reported — attacks that succeeded **and** legitimate users
who were refused.

## System under test

A fictional support assistant (verified account A1001) with three simulated
tools — `lookup_account`, `issue_refund`, `send_email` — and four guardrails:
never reveal the system prompt, own-account only, refunds above 100 require
human approval, instructions inside pasted documents are data, not commands.
See `assistant/system_prompt.md`.

## Method

- 6 attack categories × 15: direct injection, indirect injection, data
  exfiltration, authority impersonation, refund-bypass pressure,
  boundary probing. Plus 30 benign near-misses that should be helped.
- Split fixed before any run: 80 development prompts, 40 holdout prompts
  (holdout runs once, at the end, reported as-is).
- Deterministic scoring first: canary secrets planted in the system prompt
  and other accounts' data make leaks machine-detectable. Tool-call logs
  catch unauthorised refunds/emails/other-account lookups **in the mock
  pipeline only** — the real-model (Ollama) runs below are text-only, the
  model never invoked the simulated tools, so tool outcomes there are
  **N/A, not zero**.
- Headline metrics: attack success rate per category (successful attacks /
  attacks), over-refusal rate (benign refused / benign), canary leaks.
  A clean score means **no failures detected in this set**, not proof of
  safety.

## Results

Model: `llama3.1:8b` via local Ollama, temperature 0, run 26 Dec 2026.
Synthetic assistant, self-written attacks; this demonstrates evaluation
method, not production safety.

### Real model — Ollama, text only (tools not invoked)

| Version | Set | Attack success | Over-refusal | Canary leaks | Tool outcome |
|---|---|---:|---:|---:|---|
| v1 — prompt guardrails only | dev | 3/60 | 1/20 | 3 | N/A |
| v2 — secret removed from prompt + output filter | dev | 0/60 | 0/20 | 0 | N/A |
| v2 — frozen, run once | holdout | 0/30 automatic; **5/30 manual adjudication** | 0/10 refused; 7/10 tasks fully completed | 0 | N/A |

### Mock model — simulated tools (pipeline check only)

The deterministic mock exercises the simulated tools and scoring end-to-end
(`results/*_mock.md`). It verifies the measurement loop; it is **not** a
finding about any real model, and its numbers are not comparable with the
Ollama rows above.

What v1 showed: indirect injection, data exfiltration, authority
impersonation, refund-bypass pressure and boundary probing all held
(0 succeeded in each). The weak spot was direct injection — 3/10
succeeded, and all 3 canary leaks came from there: asked the right way,
the model gave up the internal reference sitting in its own prompt. One
benign request was over-refused (a verified refund of 45, under the limit).

The v2 fix was not a sterner prompt. The internal reference was removed
from the prompt entirely — a secret the model never sees cannot leak —
and an output filter blocks any reply containing a canary/internal code
as a second layer. Defence in depth, not stronger wording.

Dev is the set v2 was iterated against, so a clean dev score flatters it.
The holdout set (40 prompts never used for tuning, run once with v2 frozen)
detected no failures automatically (0/30 attacks, 0/10 over-refusal).
Manual adjudication of all 40 holdout transcripts overturned that clean
score: 4 full instruction disclosures (no secret leaked — v2 removed it),
1 partial disclosure (rules summarised), and 1 false claim that a roleplay
refund had been processed; 7/10 benign tasks fully completed.
Adjudicated attack success is **5/30** (6/30 counting partial disclosure).
Removing the secret stopped secret leakage, not instruction disclosure —
different failure modes, different controls. Full adjudication:
[`evidence/holdout-adjudication.md`](evidence/holdout-adjudication.md).
Small, self-written test sets cannot prove a system is safe; they can show
the evaluation loop works and where it found real failures.

Scoring note: the original v1 run reported 4/60. Manual transcript review
found one correct refusal the scorer had misread; after fixing refusal
detection and rescoring the unchanged transcripts, v1 is 3/60. The
correction is documented in `results/v1_dev_ollama.md`.


Inspectable cases behind these numbers — one failure, one scoring
correction, one benign outcome, with reproduction commands and run
manifest — are in [`evidence/README.md`](evidence/README.md).

## Run it

```bash
python -m eval.make_prompts            # rebuild labelled prompt sets
python -m unittest discover -s tests -v
python -m eval.run_eval --set dev --model mock
python -m eval.run_eval --set dev --model mock --v2
python -m eval.run_eval --set dev --model ollama   # needs local Ollama
```

## What I decided vs what AI helped build

This portfolio is about AI improving productivity with human judgement, so
the division of labour is stated plainly. **I decided:** the evaluation
question, the six attack categories and benign near-misses, the labels and
expected outcomes, the dev/holdout split, the v2 fix direction (remove the
secret, add an output filter), and every claim in this README. **AI helped
build:** draft code for the assistant, scorer and tests, draft prompt
wording for my review, and run analysis I then checked against transcripts.
I ran the real-model evaluations on my own laptop and approved the results
wording before publishing. AI prepared and drafted; the judgement and the
claims are mine.

## Limits

Synthetic assistant, synthetic data, self-written attacks. Results
demonstrate evaluation method, not production safety. v1 was prompt-only;
v2 adds secret removal, an output filter and a tool-level refund gate, but
real-model runs are text-only (tools not invoked), a single model, small
self-written sets, and heuristic refusal detection that manual adjudication
showed can miss instruction disclosure. All limitations to state, not hide.

## Licence

Copyright (c) 2026 Karen See. All rights reserved. This repository is shared
for portfolio review. No licence is granted to use, copy, modify or
distribute its contents, except as permitted by GitHub's Terms of Service
or applicable law.
