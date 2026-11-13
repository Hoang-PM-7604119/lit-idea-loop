#!/usr/bin/env python3
"""Contribution card for the lit-idea-loop workflow.

The card is the single statement of WHAT the idea contributes, WHAT it
improves (as a measurable quantity against a named baseline), FOR WHAT
object and whom, and HOW each claim is measured. The idea box, the
introduction, the evaluation plan and the final evaluation of the report
all draw from this file, so that the same contribution is stated in the
same words everywhere, and so that the evaluator's five dimension scores
can be checked against what the idea actually claims.

File: <run_dir>/contribution_card.json
{
  "idea": "short name of the idea",
  "version": 3,                       (the version of 03_formal.md it describes)
  "target": {
    "object": "what the idea acts on, e.g. the estimator of one scalar quantity from n noisy measurements",
    "beneficiary": "who needs it, e.g. the designer of an on-device inference runtime",
    "setting": "the regime in which the claims hold, e.g. streaming input, fixed memory budget m << n",
    "out_of_scope": ["what the idea does not promise"]
  },
  "contribution_type": "new problem" | "new method" | "new theory" | "new measurement"
                       | "new artifact" | "negative result" | "system",
  "contributions": [
    {"id": "C1",
     "kind": "theory" | "method" | "measurement" | "artifact" | "negative" | "problem",
     "statement": "one falsifiable sentence",
     "new_against": ["cite_id", "..."],          (the closest works, at least one)
     "difference": "what differs from them, one sentence",
     "steps": ["S4", "S5"],                      (numbered steps of 03_formal.md that carry it)
     "metrics": ["M1"],                          (metric ids that test it, at least one)
     "evidence_now": "none" | "argument" | "derivation" | "synthetic" | "real-data",
     "status": "claimed" | "checked" | "narrowed" | "refuted" | "limitation"}
  ],
  "improvements": [
    {"id": "I1",
     "dimension": "Higher" | "Faster" | "Stronger" | "Cheaper" | "Broader",
     "quantity": "the measurable thing that improves, e.g. certified output error bound C",
     "baseline": "what it is compared with, e.g. the global-radius coreset bound of Cohen 2609.06327",
     "from": "baseline value or 'unknown'",
     "to": "claimed value, bound or direction with magnitude",
     "condition": "when the improvement holds",
     "metric": "M1",
     "contribution": "C1",
     "status": "claimed" | "checked-synthetic" | "measured" | "refuted"}
  ],
  "metrics": [
    {"id": "M1", "name": "...", "primary": true,
     "definition": "formula or measurement procedure",
     "unit": "...", "direction": "lower" | "higher",
     "measured_on": "dataset, model or testbed",
     "baselines": ["..."],
     "success_threshold": "the number, written before the experiment",
     "experiment": "E1"}
  ],
  "history": [
    {"round": 2, "critique": "F2", "change": "I1.to tightened from 2 tanh(d) rho_v to 2 tanh(d/2) rho_v"}
  ]
}

Usage:
  check_card.py check <card.json>          errors, warnings, claimed and unclaimed dimensions, as JSON
  check_card.py table <card.json>          Markdown tables for the report
  check_card.py backing <card.json> <gate_iter.json> [min_score]
                                           dimensions scored >= min_score (default 7) with no live improvement row
"""
import json
import re
import sys

DIMS = ("Higher", "Faster", "Stronger", "Cheaper", "Broader")
TYPES = ("new problem", "new method", "new theory", "new measurement", "new artifact", "negative result", "system")
KINDS = ("theory", "method", "measurement", "artifact", "negative", "problem")
EVIDENCE = ("none", "argument", "derivation", "synthetic", "real-data")
C_STATUS = ("claimed", "checked", "narrowed", "refuted", "limitation")
I_STATUS = ("claimed", "checked-synthetic", "measured", "refuted")
NO_IMPROVEMENT_KINDS = ("negative", "measurement", "problem")   # a contribution of this kind may have no improvement row
VAGUE = re.compile(r"\b(better|improved?|robust(ness)?|efficient|effective|novel|significant(ly)?|good|high quality)\b", re.I)
BACKED_MIN = 7   # a dimension scored at or above this needs a live improvement row in the card


def _s(x):
    return isinstance(x, str) and x.strip() != ""


def check(card):
    errors, warnings = [], []
    t = card.get("target", {})
    for k in ("object", "beneficiary", "setting"):
        if not _s(t.get(k)):
            errors.append(f"target.{k}: missing; say what the idea acts on, who needs it, and in which regime the claims hold")
    if not t.get("out_of_scope"):
        warnings.append("target.out_of_scope: empty; a claim with no stated boundary is usually too wide")
    if card.get("contribution_type") not in TYPES:
        errors.append(f"contribution_type: must be one of {list(TYPES)}")

    metrics = {m.get("id"): m for m in card.get("metrics", [])}
    contribs = {c.get("id"): c for c in card.get("contributions", [])}
    improves = card.get("improvements", [])

    if not metrics:
        errors.append("metrics: none; every contribution needs at least one metric with a baseline and a threshold")
    for mid, m in metrics.items():
        if not _s(mid):
            errors.append("metrics: an entry has no id")
            continue
        for k in ("name", "definition", "measured_on", "success_threshold"):
            if not _s(m.get(k)):
                errors.append(f"{mid}.{k}: missing")
        if m.get("direction") not in ("lower", "higher"):
            errors.append(f"{mid}.direction: must be 'lower' or 'higher'")
        if not m.get("baselines"):
            errors.append(f"{mid}.baselines: empty; a metric without a baseline cannot show an improvement")
    if metrics and not any(m.get("primary") for m in metrics.values()):
        warnings.append("metrics: no metric is marked primary")
    if sum(1 for m in metrics.values() if m.get("primary")) > 1:
        warnings.append("metrics: more than one primary metric")

    if not contribs:
        errors.append("contributions: none")
    for cid, c in contribs.items():
        if not _s(cid):
            errors.append("contributions: an entry has no id")
            continue
        if not _s(c.get("statement")):
            errors.append(f"{cid}.statement: missing")
        elif " and " in c["statement"].lower() and len(c["statement"]) > 120:
            warnings.append(f"{cid}.statement: contains 'and' in a long sentence; two contributions in one?")
        if c.get("kind") not in KINDS:
            errors.append(f"{cid}.kind: must be one of {list(KINDS)}")
        if not c.get("new_against"):
            errors.append(f"{cid}.new_against: empty; name the closest works")
        if not _s(c.get("difference")):
            errors.append(f"{cid}.difference: missing; say what differs from the closest works")
        if not c.get("steps"):
            warnings.append(f"{cid}.steps: no step of 03_formal.md is named as carrying this contribution")
        if not c.get("metrics"):
            errors.append(f"{cid}.metrics: empty; a contribution with no metric cannot be tested")
        for mid in c.get("metrics", []):
            if mid not in metrics:
                errors.append(f"{cid}.metrics: '{mid}' is not a metric id")
        if c.get("evidence_now") not in EVIDENCE:
            errors.append(f"{cid}.evidence_now: must be one of {list(EVIDENCE)}")
        if c.get("status") not in C_STATUS:
            errors.append(f"{cid}.status: must be one of {list(C_STATUS)}")
        if c.get("kind") not in NO_IMPROVEMENT_KINDS and not any(i.get("contribution") == cid for i in improves):
            warnings.append(f"{cid}: a '{c.get('kind')}' contribution with no improvement row; what does it improve?")

    if not improves and any(c.get("kind") not in NO_IMPROVEMENT_KINDS for c in contribs.values()):
        errors.append("improvements: none; say which quantity improves, against which baseline, by how much, and when")
    seen_i = set()
    for i in improves:
        iid = i.get("id", "?")
        if iid in seen_i:
            errors.append(f"{iid}: duplicate improvement id")
        seen_i.add(iid)
        if i.get("dimension") not in DIMS:
            errors.append(f"{iid}.dimension: must be one of {list(DIMS)}")
        for k in ("quantity", "baseline", "to", "condition"):
            if not _s(i.get(k)):
                errors.append(f"{iid}.{k}: missing")
        if _s(i.get("quantity")) and VAGUE.search(i["quantity"]):
            warnings.append(f"{iid}.quantity: '{i['quantity']}' uses an adjective; name the measurable quantity instead")
        if i.get("metric") not in metrics:
            errors.append(f"{iid}.metric: '{i.get('metric')}' is not a metric id")
        if i.get("contribution") not in contribs:
            errors.append(f"{iid}.contribution: '{i.get('contribution')}' is not a contribution id")
        if i.get("status") not in I_STATUS:
            errors.append(f"{iid}.status: must be one of {list(I_STATUS)}")

    used = {m for c in contribs.values() for m in c.get("metrics", [])} | {i.get("metric") for i in improves}
    for mid in metrics:
        if mid not in used:
            warnings.append(f"{mid}: metric referenced by no contribution or improvement")

    live = [i for i in improves if i.get("status") != "refuted" and i.get("dimension") in DIMS]
    claimed = sorted({i["dimension"] for i in live}, key=DIMS.index)
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "counts": {"contributions": len(contribs), "improvements": len(improves), "metrics": len(metrics),
                   "refuted_improvements": sum(1 for i in improves if i.get("status") == "refuted")},
        "claimed_dimensions": claimed,
        "unclaimed_dimensions": [d for d in DIMS if d not in claimed],
    }


def unbacked(card, scores, min_score=BACKED_MIN):
    """Dimensions scored >= min_score that no live (non-refuted) improvement row claims."""
    live = {i["dimension"] for i in card.get("improvements", []) if i.get("status") != "refuted"}
    return [d for d in DIMS if scores.get(d, 0) >= min_score and d not in live]


def table(card):
    t = card.get("target", {})
    out = [f"**Contribution type:** {card.get('contribution_type', '')}\n",
           "**Target**\n", "| | |", "|---|---|",
           f"| Object (what the idea acts on) | {t.get('object', '')} |",
           f"| Beneficiary (who needs it) | {t.get('beneficiary', '')} |",
           f"| Setting (where the claims hold) | {t.get('setting', '')} |",
           f"| Out of scope | {'; '.join(t.get('out_of_scope', []))} |", "",
           "**Contributions**\n",
           "| ID | Kind | Statement | New against | Difference | Steps | Metrics | Evidence now | Status |",
           "|---|---|---|---|---|---|---|---|---|"]
    for c in card.get("contributions", []):
        out.append(f"| {c.get('id', '')} | {c.get('kind', '')} | {c.get('statement', '')} | {', '.join(c.get('new_against', []))} | "
                   f"{c.get('difference', '')} | {', '.join(c.get('steps', []))} | {', '.join(c.get('metrics', []))} | "
                   f"{c.get('evidence_now', '')} | {c.get('status', '')} |")
    out += ["", "**What it improves**\n",
            "| ID | Dimension | Quantity | Baseline | From | To | Condition | Metric | Contribution | Status |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for i in card.get("improvements", []):
        out.append(f"| {i.get('id', '')} | {i.get('dimension', '')} | {i.get('quantity', '')} | {i.get('baseline', '')} | "
                   f"{i.get('from', '')} | {i.get('to', '')} | {i.get('condition', '')} | {i.get('metric', '')} | "
                   f"{i.get('contribution', '')} | {i.get('status', '')} |")
    res = check(card)
    if res["unclaimed_dimensions"]:
        out.append(f"\nNot claimed (the evaluator keeps these at the neutral default): {', '.join(res['unclaimed_dimensions'])}")
    out += ["", "**Metrics**\n",
            "| ID | Metric | Definition | Unit | Better is | Measured on | Baselines | Success threshold (pre-registered) | Experiment |",
            "|---|---|---|---|---|---|---|---|---|"]
    for m in card.get("metrics", []):
        name = f"**{m.get('name', '')}** (primary)" if m.get("primary") else m.get("name", "")
        out.append(f"| {m.get('id', '')} | {name} | {m.get('definition', '')} | {m.get('unit', '')} | {m.get('direction', '')} | "
                   f"{m.get('measured_on', '')} | {', '.join(m.get('baselines', []))} | {m.get('success_threshold', '')} | {m.get('experiment', '')} |")
    hist = card.get("history", [])
    if hist:
        out += ["", "**Changes to the card during the loop**\n", "| Round | Critique | Change |", "|---|---|---|"]
        for h in hist:
            out.append(f"| {h.get('round', '')} | {h.get('critique', '')} | {h.get('change', '')} |")
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("check", "table", "backing"):
        sys.exit(__doc__)
    card = json.load(open(sys.argv[2]))
    if sys.argv[1] == "check":
        print(json.dumps(check(card), ensure_ascii=False, indent=2))
    elif sys.argv[1] == "table":
        print(table(card))
    else:
        if len(sys.argv) < 4:
            sys.exit(__doc__)
        gate = json.load(open(sys.argv[3]))
        ms = int(sys.argv[4]) if len(sys.argv) > 4 else BACKED_MIN
        print(json.dumps({"min_score": ms, "unbacked": unbacked(card, gate["scores"], ms)}, indent=2))
