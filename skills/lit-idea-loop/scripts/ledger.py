#!/usr/bin/env python3
"""Critique ledger for the lit-idea-loop workflow.

The ledger is the memory of the review rounds. Every critique the evaluator
raises gets an id and is tracked until it is resolved, withdrawn, or accepted
as a stated limitation. A round counts as progress only when a CRITICAL or
MAJOR critique changes status because of a concrete artifact (a changed
equation, a new check, a paper read in full), not because of rewording.

File: <run_dir>/critique_ledger.json
{
  "critiques": [
    {
      "id": "F1",
      "round_raised": 1,
      "severity": "CRITICAL" | "MAJOR" | "MINOR",
      "critique": "one or two sentences, the evaluator's words",
      "evidence": "what the evaluator pointed to",
      "resolve_by": "argument" | "derivation" | "reading" | "simulation" | "experiment",
      "history": [
        {"round": 1, "status": "open"},
        {"round": 2, "status": "resolved" | "partly" | "open" | "withdrawn" | "limitation",
         "response": "author: accept / partly accept / reject, and why",
         "options_considered": ["fix A", "fix B"],
         "change": "what changed in 03_formal.md or what work was done",
         "artifact": "path or URL that shows the change (required for resolved/partly)",
         "reassessment": "evaluator, next round: why it is or is not resolved"}
      ]
    }
  ]
}

Usage:
  ledger.py check <ledger.json> <round>   progress summary for that round, as JSON
  ledger.py table <ledger.json>           Markdown tables for the report (one per round)
"""
import json
import sys

CLOSED = ("resolved", "withdrawn", "limitation")
SEV_ORDER = {"CRITICAL": 0, "MAJOR": 1, "MINOR": 2}
IN_SESSION = ("argument", "derivation", "reading", "simulation")


def status_at(c, rnd):
    s = None
    for h in c["history"]:
        if h["round"] <= rnd:
            s = h
    return s


def check(ledger, rnd):
    errors, moved, raised, still_open = [], [], [], []
    for c in ledger["critiques"]:
        cur = status_at(c, rnd)
        if cur is None:
            continue
        if c["round_raised"] == rnd:
            raised.append(c["id"])
        if c["round_raised"] < rnd:
            if cur["round"] != rnd:
                errors.append(f"{c['id']}: no entry for round {rnd}; every earlier critique must be re-assessed each round")
            else:
                prev = status_at(c, rnd - 1)
                if cur["status"] != prev["status"]:
                    if cur["status"] in ("resolved", "partly") and not cur.get("artifact"):
                        errors.append(f"{c['id']}: status '{cur['status']}' without an artifact")
                    if not cur.get("reassessment"):
                        errors.append(f"{c['id']}: status changed without the evaluator's reassessment")
                    moved.append({"id": c["id"], "severity": c["severity"], "from": prev["status"], "to": cur["status"]})
                if cur["status"] not in CLOSED and not cur.get("response"):
                    errors.append(f"{c['id']}: still {cur['status']} but no author response recorded")
        if cur["status"] not in CLOSED:
            still_open.append({"id": c["id"], "severity": c["severity"], "status": cur["status"], "resolve_by": c.get("resolve_by")})
    substantive = [m for m in moved if m["severity"] in ("CRITICAL", "MAJOR") and m["to"] in ("resolved", "partly")]
    workable = [o for o in still_open if o["resolve_by"] in IN_SESSION]
    if rnd == 1:
        hint = "FIRST_ROUND"
    elif substantive:
        hint = "PROGRESS"
    elif workable:
        hint = "NO_PROGRESS_BUT_WORK_REMAINS"   # do the work (read, derive, simulate) before another evaluation
    else:
        hint = "NO_PROGRESS_NEEDS_EXPERIMENT"   # only experiments outside the session can move the open critiques
    return {"round": rnd, "raised_this_round": raised, "moved_this_round": moved,
            "substantive_closures": [m["id"] for m in substantive],
            "open": still_open, "open_workable_in_session": [o["id"] for o in workable],
            "open_counts": {s: sum(1 for o in still_open if o["severity"] == s) for s in SEV_ORDER},
            "errors": errors, "progress_hint": hint}


def table(ledger):
    rounds = sorted({h["round"] for c in ledger["critiques"] for h in c["history"]})
    out = []
    for r in rounds:
        out.append(f"### Round {r}\n")
        new = [c for c in ledger["critiques"] if c["round_raised"] == r]
        if new:
            out.append("**Raised by the evaluator**\n")
            out.append("| ID | Severity | Critique | Evidence | Can be resolved by |")
            out.append("|---|---|---|---|---|")
            for c in sorted(new, key=lambda c: SEV_ORDER[c["severity"]]):
                out.append(f"| {c['id']} | {c['severity']} | {c['critique']} | {c.get('evidence', '')} | {c.get('resolve_by', '')} |")
            out.append("")
        old = [(c, h) for c in ledger["critiques"] for h in c["history"] if h["round"] == r and c["round_raised"] < r]
        if old:
            out.append("**Response to earlier critiques, and the evaluator's reassessment**\n")
            out.append("| ID | Author's response | Options considered | Change made | Artifact | Reassessment | Status |")
            out.append("|---|---|---|---|---|---|---|")
            for c, h in old:
                out.append(f"| {c['id']} | {h.get('response', '')} | {'; '.join(h.get('options_considered', []))} | {h.get('change', '')} | {h.get('artifact', '')} | {h.get('reassessment', '')} | {h['status']} |")
            out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("check", "table"):
        sys.exit(__doc__)
    led = json.load(open(sys.argv[2]))
    if sys.argv[1] == "check":
        print(json.dumps(check(led, int(sys.argv[3])), ensure_ascii=False, indent=2))
    else:
        print(table(led))
