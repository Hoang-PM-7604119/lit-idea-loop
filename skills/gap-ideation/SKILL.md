---
name: gap-ideation
description: >-
  Generates research ideas from a set of related papers by finding a sharp,
  literature-grounded gap and turning it into a motivated proposal, then
  checks each proposal against 5-7 checkable criteria derived from the
  papers. Based on the IdeaAnchor method (arXiv 2610.08781). Use when the
  user has a folder of surveyed papers or a gap analysis and asks for
  research ideas, new directions, "what could I do next", or wants to turn
  a literature review into candidate contributions.
---

# Gap Ideation

## Purpose

Turn a cluster of related papers into a small set of candidate research
directions. Each direction must name the gap it addresses, say which papers
reveal that gap, and state what the method should achieve. The output is
ranked and checked, not a list of fluent overviews.

Use this skill after literature collection and before idea evaluation. Hand
the output to `idea-evaluator` for scoring and fatal-flaw review. Hand a
chosen direction to `tech-paper-template` to build the paper logic.

Do not use it for: writing paper prose (`paper-writer`), a full survey
(`deep-research`), or judging one idea that already exists (`idea-evaluator`).

## Inputs

1. **Paper set**: 5-7 papers per cluster works best. Each paper needs a
   title and an abstract. A folder per cluster with one
   `abstract.md` (or a title and abstract) per paper is the expected format.
2. **Brief** (optional but strongly preferred): research questions and
   constraints. Example: a brief with two or three research questions and
   a resource limit such as "one researcher, one GPU". Constraints filter proposals in Step 5.
3. **Mode**:
   - *Gap-discovery* (default): find directions no single paper addresses.
   - *Validation*: test whether a given idea is already covered by the set.

If fewer than 4 usable abstracts are available, say so and ask for more
before generating. Ideas built on 2 papers are usually bridges, not gaps.

## Step 1: Assign roles and trace lineage

For each paper, assign ONE functional role relative to the direction being
explored:

| Role | Meaning |
|---|---|
| Direct predecessor | The specific method a new work would extend. Usually 1-2 papers. |
| Inspiration source | An idea, possibly from another context, that could be borrowed. 2-3 papers. |
| Gap and motivation | A paper whose explicit limitation or unsolved failure defines a problem. 1-2 papers. |
| Methodological ingredient | A technique a new method would reuse as a building block. 0-1 paper. |

Apply three tests to each paper before keeping it in the cluster:

- **Counterfactual**: would the new direction still appear without this paper? If yes, drop it.
- **Specificity**: name the concrete element (technique, finding, limitation) that matters. If you cannot name one, drop it.
- **Proximity**: prefer the newer paper when two make the same point.

Background papers (classic or textbook works) are not triggers for new ideas. Leave them out of the roles.

For each kept paper, write one line: what it achieved, what limitation
remains, and why that limitation matters.

## Step 2: Analyse relationships across papers

Write a relationship analysis that names these patterns when they exist:

- **Complementarity**: paper A's strength covers paper B's weakness.
- **Tension or contrast**: two papers reach incompatible conclusions under different conditions. A tension that holds only under one unstated condition is a candidate gap.
- **Missing bridge**: A and C are both relevant, and no paper connects them.
- **Emergent opportunity**: a combination that none of the papers tested alone.

Record which papers support each pattern. Do not state a pattern you cannot
tie to specific papers.

## Step 3: Commit to one sharp gap per candidate

Each candidate must be a single sentence of this form:

> *Gap*: [specific limitation or unexplored condition], revealed by [@cite_id and @cite_id], which [why it matters].

Reject candidates that are only "combine A and B". A bridge is acceptable
only if the tension between A and B is non-obvious and the paper states it.

Keep at most 3 candidates. Prefer candidates whose gap is stated as a
condition or boundary (for example, "under traffic-only control", "after the
attacker stops") over vague ones ("lack of robustness").

## Step 4: Write checkable criteria

Write 5-7 pass/fail criteria per candidate, one sentence each:

- **Motivation** (2-3 items): does the proposal identify the gap, and do
  the cited papers reveal it? Reference papers with `@cite_id`.
- **Method** (2-3 items): what the method should achieve or address. Do not
  name a specific technique. Use "must handle X", not "must use Y". The set
  of criteria must not uniquely determine one method.
- **Overall** (1-2 items): is the proposal internally consistent (motivation
  leads to method), and is the plan feasible within the stated constraints?

Each criterion must be decidable by reading only the proposal.

## Step 5: Draft a proposal per candidate

For each candidate, write:

1. **Motivation**: the gap, why it matters, and what the cited papers show.
2. **Plan**: the approach at the level of the criteria, drawing on named
   techniques from the papers as ingredients.
3. **Minimum experiment**: the smallest experiment that would falsify the
   central claim. Respect the brief's constraints.

Cite only papers from the input set. Any claim from outside the set must be
tagged `[needs verification]`. Do not invent references.

## Step 6: Self-check and rank

Score each proposal against its own criteria as satisfied or not. Give a
short reason for each failure.

- If a motivation criterion fails, the gap is not sharp enough. Go back to Step 3.
- If a method criterion fails, the plan is off-target. Revise once.
- Rank the candidates by criteria satisfied, then by how specific the gap is.

Keep at most 3 candidates. Drop any candidate that fails a motivation
criterion after one revision.

## Step 7 (optional): Detail from full text

If the user has full-text PDFs for the papers in a chosen direction, pull
role-relevant passages: methods for ingredient papers, baseline results for
direct predecessors, and problem statements for gap papers. Use these only
to make the plan concrete. They should not change the gap. Retrieval sharpens
the detail of a direction already chosen; it does not choose a better direction.

## Revision mode

Used when an idea already exists and a reviewer has raised critiques (the
`lit-idea-loop` workflow calls this mode in its step 3c). The job is to
improve the idea, not its wording.

**Inputs:** the current formal description of the idea, the role map and
relationship analysis (or the literature map), and the list of open
critiques with their ids, severities and evidence.

**Procedure**

1. **Sort the critiques.** For each: is it about the gap (the motivation is
   wrong or already met), about the mechanism (a step is wrong, weak or
   known), about the evidence (nothing shows it works), or about the scope?
2. **Answer each critique.** Accept, partly accept, or reject. A rejection
   needs a reason the reviewer can check.
3. **For each CRITICAL and MAJOR critique, write at least two different
   fixes** before choosing. Draw them from different kinds:
   - replace the step with a different mechanism from another branch of the
     role map (return to Step 2 and look for a relationship not yet used);
   - strengthen the step (a tighter bound, an extra condition);
   - narrow the claim to the regime where it holds, and say what is given up;
   - add a check that would show the critique is or is not right;
   - re-anchor the gap on a different, sharper gap (return to Step 3).
   Choose one, and say why the others were not chosen.
4. **Re-run Step 4 and Step 6** on the revised idea: update the criteria if
   the gap moved, and check the proposal against them again.
5. **State what the revision costs**: scope given up, added assumptions,
   added work.
6. **Say what the revision does to the contribution card** (when the
   caller keeps one, as `lit-idea-loop` does): which contribution,
   improvement row or metric changes, and how (narrowed condition,
   new baseline, refuted claim, new evidence level). A revision that
   changes a step usually changes a card entry; say so explicitly.

**Output**

```
## Response to critiques
| ID | Kind | Response | Options considered | Chosen fix | Criterion it serves | Change to the contribution card (C/I/M id, or none) |
## Revised proposal
[the changed steps only, each marked changed / new / removed]
## Criteria check after revision
## Cost of the revision
## Critiques this revision does not answer, and what would
```

A revision that changes no step, adds no check and narrows no claim is not a
revision. Say so instead of presenting it as one.

## Known failure modes

Watch for these. They are the main ways generated ideas go wrong:

- **Bridge bias**: outputs that combine papers without committing to a gap. Check Step 3 for this every time.
- **Vague gaps**: "robustness is under-studied". Require a condition or boundary.
- **Wrong premise amplified**: a weak role assignment leads retrieval to support a bad direction. Recheck Step 1 before Step 7.
- **Method over-specification**: criteria or plans naming one technique. Rewrite as a property the method must have.
- **Missing novelty check**: a candidate may already exist. Before recommending one, check the closest works in the set and in the full literature. Say what remains unchecked.

## Output format

Write the report in the user's language. Keep technical terms in English.

```
# Candidate directions: [topic]

Paper set: [N papers, group name, path]
Mode: gap-discovery | validation
Brief constraints: [...]

## Role map
| Paper (cite_id) | Role | Learned / limitation | Why it matters |

## Relationship analysis
- Complementarity: ...
- Tension: ...
- Missing bridge: ...

## Candidate 1: [short name]
Gap: ...
Motivation: ...
Plan: ...
Minimum experiment: ...
Criteria: 1..7 with satisfied / not satisfied
Novelty check: [closest works checked / not yet checked]

## Candidate 2 ...

## Recommendation
[which candidate to evaluate first, and why. Name what is still unverified.]
```

Mark any part that is weak or unverified. Do not state conclusions beyond
the evidence in the paper set.

## Boundaries

- Ideas are candidates. Do not describe one as novel until a novelty check has been done.
- Do not present a generated plan as a result. No experiment has been run unless the user has run it.
- Keep output to what the user needs to decide. Lead with the recommendation.

## Source

The method is adapted from IdeaAnchor (Chen et al., arXiv 2610.08781,
2026). Its trained models and anchor-mining pipeline are not used here.
Only its structure is applied: role assignment, relationship analysis,
sharp gap commitment, checkable criteria, and retrieval-as-detail.
