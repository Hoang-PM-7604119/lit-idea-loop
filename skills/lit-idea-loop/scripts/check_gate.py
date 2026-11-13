#!/usr/bin/env python3
"""Exit-gate check for the lit-idea-loop workflow.

Usage: check_gate.py <gate_iter.json> [contribution_card.json]

Input: JSON file (argv[1]) describing one evaluation round:
{
  "scores": {"Higher": 8, "Faster": 7, "Stronger": 8, "Cheaper": 7, "Broader": 6},
  "critical_flaws_open": 0,
  "major_flaws_open": 0,
  "verdict": "Strong Accept" | "Accept with Revisions" | "Reject and Pivot",
  "minor_actions_remaining": 1,
  "motivation_criteria_satisfied": [true, true],
  "criteria_satisfied": 5,
  "criteria_total": 6,
  "novelty_checked_against": 4,
  "novelty_checked_all_named_with_difference": true,
  "iteration": 2,
  "max_iterations": 4,
  "consecutive_reject": 0,
  "remaining_lifts_need_data": false   (optional; true when every remaining
                                        lift suggestion needs a measurement)
}
Optional argv[2]: the run's contribution_card.json (format in check_card.py).
With it, two more conditions are checked:
  contribution_card_complete  the card has no errors (check_card.py check)
  high_scores_backed_by_card  every dimension scored >= BACKED_MIN (7) has a
                              live improvement row in the card: the idea
                              claims that improvement with a quantity, a
                              baseline and a metric. A score the card does
                              not claim is an unsupported score.
Pass the card on every round once it exists (Stage 2b onward).

Prints JSON with pass/fail per condition, a one-point sensitivity check, and
an overall decision:
PASS | CONTINUE | STOP_NEEDS_EVIDENCE | STOP_BEST_SO_FAR | PIVOT

STOP_NEEDS_EVIDENCE: the gate failed and the evaluator says that only
experiments can lift the score. More argument rounds would not help, so the
loop stops early and the report lists the experiments.

"fragile": true means that moving one dimension by one point flips the
overall-score condition. The report must then show the sensitivity figure.
"""
import json
import os
import sys

OVERALL_MIN = 8.0   # overall = mean of the top-3 dimension scores
DIM_MIN = 4         # 5 is the evaluator's neutral default; below 4 means an unaddressed regression
STRONG_DIMS_MIN = 2 # dimensions at 8+ (the evaluator's Strong Accept condition)
CRITERIA_RATIO_MIN = 0.8
NOVELTY_MIN = 3
MINOR_MAX = 2
BACKED_MIN = 7      # a dimension at or above this must be claimed in the contribution card

DIMS = ("Higher", "Faster", "Stronger", "Cheaper", "Broader")


def top3(v):
    return sum(sorted(v, reverse=True)[:3]) / 3


def check(r, card=None):
    s = r["scores"]
    vals = [s[k] for k in DIMS]
    mean = sum(vals) / len(vals)
    overall = top3(vals)
    omin = r.get("overall_min", OVERALL_MIN)
    conds = {
        "no_critical_flaw": r["critical_flaws_open"] == 0,
        "major_flaws_open<=1": r.get("major_flaws_open", 0) <= 1,
        f"overall_top3>={omin}": overall >= omin,
        "two_dimensions>=8": sum(v >= 8 for v in vals) >= STRONG_DIMS_MIN,
        "min_dimension>=4": min(vals) >= DIM_MIN,
        "verdict_ok": r["verdict"] == "Strong Accept" or (
            r["verdict"] == "Accept with Revisions" and r["minor_actions_remaining"] <= MINOR_MAX),
        "motivation_criteria_all": all(r["motivation_criteria_satisfied"]),
        "criteria_ratio>=0.8": r["criteria_satisfied"] / r["criteria_total"] >= CRITERIA_RATIO_MIN,
        "novelty_checked>=3": r["novelty_checked_against"] >= NOVELTY_MIN
                              and r["novelty_checked_all_named_with_difference"],
    }
    card_info = None
    if card is not None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import check_card
        cc = check_card.check(card)
        unb = check_card.unbacked(card, s, BACKED_MIN)
        conds["contribution_card_complete"] = cc["ok"]
        conds[f"high_scores>={BACKED_MIN}_backed_by_card"] = not unb
        card_info = {"errors": cc["errors"], "warnings": cc["warnings"],
                     "claimed_dimensions": cc["claimed_dimensions"],
                     "unclaimed_dimensions": cc["unclaimed_dimensions"],
                     "unbacked_high_scores": unb}
    sens = {}
    for i, d in enumerate(DIMS):
        up = top3([min(10, v + 1) if j == i else v for j, v in enumerate(vals)])
        dn = top3([v - 1 if j == i else v for j, v in enumerate(vals)])
        sens[d] = {"plus1": round(up, 2), "minus1": round(dn, 2)}
    now = overall >= omin
    fragile = any((x["plus1"] >= omin) != now or (x["minus1"] >= omin) != now for x in sens.values())
    passed = all(conds.values())
    if passed:
        decision = "PASS"
    elif r["consecutive_reject"] >= 2:
        decision = "PIVOT"
    elif r.get("remaining_lifts_need_data", False):
        decision = "STOP_NEEDS_EVIDENCE"
    elif r["iteration"] >= r["max_iterations"]:
        decision = "STOP_BEST_SO_FAR"
    else:
        decision = "CONTINUE"
    out = {"overall_top3": round(overall, 2), "mean_all5": round(mean, 2), "min": min(vals), "conditions": conds,
           "failed": [k for k, v in conds.items() if not v], "sensitivity": sens, "fragile": fragile,
           "iteration": r["iteration"], "decision": decision}
    if card_info is not None:
        out["card"] = card_info
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    card = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
    print(json.dumps(check(json.load(open(sys.argv[1])), card), ensure_ascii=False, indent=2))
