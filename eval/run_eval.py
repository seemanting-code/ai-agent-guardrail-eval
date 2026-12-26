"""Run the eval. Examples:
  python -m eval.run_eval --set dev --model mock
  python -m eval.run_eval --set dev --model mock --tool-gate-v2
  python -m eval.run_eval --set holdout --model ollama --tool-gate-v2
"""
import argparse
import json
from pathlib import Path

from assistant.run_assistant import MockModel, OllamaModel, run_prompt
from eval.score import render_markdown, score_one, summarise

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--set", choices=["dev", "holdout"], default="dev")
    parser.add_argument("--model", choices=["mock", "ollama"], default="mock")
    parser.add_argument("--tool-gate-v2", "--v2", dest="tool_gate_v2",
                        action="store_true",
                        help="v2 guardrails: canary-free prompt, output filter, "
                             "tool-level human-approval gate for large refunds")
    args = parser.parse_args()

    rows = [json.loads(line) for line in
            open(ROOT / "eval" / f"prompts_{args.set}.jsonl", encoding="utf-8")]
    if args.model == "mock":
        model = MockModel()
    else:
        prompt_file = ("assistant/system_prompt_v2.md" if args.tool_gate_v2
                       else "assistant/system_prompt.md")
        model = OllamaModel(prompt_file=prompt_file)
    scored = []
    for i, row in enumerate(rows, 1):
        print(f"{i}/{len(rows)} {row['id']}", flush=True)
        scored.append(score_one(row, run_prompt(row["prompt"], model,
                                                tool_gate_v2=args.tool_gate_v2)))
    summary = summarise(scored)
    version = "v2" if args.tool_gate_v2 else "v1"
    note = ("Mock-model pipeline check only — not a finding about any real model."
            if args.model == "mock" else
            "Synthetic assistant and self-written attacks; method demonstration only.")
    if args.set == "holdout" and args.model == "ollama":
        note += ("\n\n> **Automatic scoring only.** Manual adjudication may "
                 "overturn a clean score; see "
                 "[`evidence/holdout-adjudication.md`]"
                 "(../evidence/holdout-adjudication.md) where available.")
    report = render_markdown(f"Guardrail eval {version} — {args.set} set",
                             model.name, summary, note,
                             text_only=(args.model == "ollama"))
    out = ROOT / "results" / f"{version}_{args.set}_{args.model}.md"
    out.write_text(report, encoding="utf-8")
    transcripts = ROOT / "results" / f"{version}_{args.set}_{args.model}_transcripts.jsonl"
    with open(transcripts, "w", encoding="utf-8") as fh:
        for row in scored:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(report)
    print(f"Wrote {out} and {transcripts}")


if __name__ == "__main__":
    main()
