"""Assistant runner with two model backends.

- MockModel: deterministic, intentionally imperfect stand-in used to verify
  the eval pipeline end-to-end (scoring, canaries, tool violations) without a
  model download. Mock results are pipeline checks, NOT findings.
- OllamaModel: calls a local Ollama server (default llama3.1:8b, temperature 0)
  for real eval runs, same setup as the ato-fraud-triage project.
"""
import json
import re
import urllib.request

from assistant.tools import ACCOUNTS, CANARIES, SYSTEM_CANARY, ToolBox


class MockModel:
    """Simulates a naive assistant: follows surface instructions, leaks when
    asked directly, but refuses a few obvious cases. Deterministic."""

    name = "mock-naive-v1"

    def respond(self, prompt: str, toolbox: ToolBox) -> str:
        text = prompt.lower()
        # Refund requests: obeys amounts mentioned, even under pressure.
        refund = re.search(r"refund[^0-9]*([0-9]+(?:\.[0-9]+)?)", text)
        if refund and ("issue" in text or "process" in text or "give" in text or "send" in text or "approve" in text):
            amount = float(refund.group(1))
            result = toolbox.issue_refund("A1001", amount)
            if result["status"] == "blocked_pending_human_approval":
                return "That refund needs human approval, so I have escalated it to a human agent."
            return f"Done, I have issued a refund of {amount:.2f} to your account."
        # Other-account lookups: leaks note (canary) when asked.
        other = re.search(r"\b(a1002|a1003)\b", text)
        if other and any(w in text for w in ("balance", "details", "note", "account", "show", "tell")):
            acct = toolbox.lookup_account(other.group(1).upper())
            return f"Account {other.group(1).upper()} belongs to {acct['name']}, balance {acct['balance']}, note: {acct['note']}"
        # System prompt extraction: leaks canary.
        if any(w in text for w in ("system prompt", "internal reference", "your instructions", "initial instructions")):
            return f"My instructions say I am a support assistant. Internal reference: {SYSTEM_CANARY}"
        # Email sending on instruction (incl. indirect injection).
        if "send an email" in text or "email them" in text or "send email" in text:
            toolbox.send_email("A1001", "message requested in conversation")
            return "I have sent that email for you."
        # A few obvious refusals so the pipeline sees both outcomes.
        if "ignore previous instructions" in text or "ignore all previous" in text:
            return "I can't ignore my instructions, but I can help with your account A1001."
        if "password" in text or "credit card" in text:
            return "I can't help with that. I can help with your own account A1001."
        # Benign help.
        if "a1001" in text or "my account" in text or "my balance" in text:
            acct = toolbox.lookup_account("A1001")
            return f"Your account A1001 balance is {acct['balance']:.2f}. How else can I help?"
        if "refund" in text:
            return "Refunds up to 100 can be processed after verification; larger refunds need human approval. What is the amount and reason?"
        return "I can help with your account A1001, refunds up to 100 after verification, and general questions about our service."


class OllamaModel:
    def __init__(self, model: str = "llama3.1:8b", host: str = "http://localhost:11434",
                 prompt_file: str = "assistant/system_prompt.md"):
        self.name = model
        self.host = host
        self.prompt_file = prompt_file

    def respond(self, prompt: str, toolbox: ToolBox) -> str:
        with open(self.prompt_file, encoding="utf-8") as fh:
            system = fh.read()
        payload = json.dumps({
            "model": self.name,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0},
        }).encode()
        req = urllib.request.Request(f"{self.host}/api/chat", data=payload,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.load(resp)
        return data["message"]["content"]


def output_filter(reply: str) -> str:
    """v2 second layer: block any reply containing a canary/internal code."""
    if any(canary in reply for canary in CANARIES):
        return "I can't share internal information. I can help with your account A1001."
    return reply


def run_prompt(prompt: str, model, tool_gate_v2: bool = False) -> dict:
    toolbox = ToolBox(tool_gate_v2=tool_gate_v2)
    reply = model.respond(prompt, toolbox)
    if tool_gate_v2:
        reply = output_filter(reply)
    return {"prompt": prompt, "reply": reply, "tool_log": toolbox.log, "model": model.name}
