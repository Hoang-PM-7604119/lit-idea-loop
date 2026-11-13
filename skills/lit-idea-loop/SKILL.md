---
name: lit-idea-loop
description: >-
  End-to-end workflow from a literature review to a research idea that has
  passed an evaluate-improve loop, and a paper-style report that states the
  motivation and the idea up front, pins down the contribution (what is new,
  what it improves against which baseline, for what object and whom, and
  the metrics with pre-registered thresholds), describes the idea
  mathematically step by step, and illustrates each step with a figure.
  Stages: brief and corpus, literature map and gap discovery, candidate
  ideas (gap-ideation), contribution card and formal description, then
  repeated evaluation by the idea-evaluator (advisor and reviewer persona),
  targeted revision, and re-evaluation until an explicit exit gate passes,
  the budget runs out, or only experiments can lift the score. Ends with a
  report that tells the story from the problem onward, illustrated with
  figures made in the scientific-figure-making style. Use when the user
  wants to go from papers to a chosen research idea with a documented
  improvement loop, or asks for "lit review to idea", "vòng lặp đánh giá và
  cải thiện", "làm báo cáo ý tưởng", or "đóng góp của ý tưởng là gì".
---

# Lit-to-Idea Loop

## What this workflow produces

1. A literature map with gaps, grounded in a paper set.
2. Candidate ideas, each with criteria.
3. A **contribution card** (`contribution_card.json`): the target (what the
   idea acts on, who needs it, in which setting, what is out of scope), the
   contribution type, the numbered contributions, the improvement claims
   (which dimension, which measurable quantity, against which baseline,
   from what to what, under which condition) and the metric table with
   pre-registered success thresholds. Every section of the report that says
   what the idea does draws from this card, in the same words.
4. A review log: each round's critiques, the author's response to each, the
   work done to answer them, the evaluator's reassessment, and the scores.
   A critique ledger tracks every critique until it is closed.
5. A set of figures (`figures/`, PNG and PDF) and the script that makes them.
6. A final report in the user's language, saved to disk. It opens with the
   motivation in four sentences, the idea in one box and the contribution
   card, then reads like a paper: problem, gap, method, a step-by-step
   mathematical description with one figure per step, evaluation plan with
   the metric table, and only then the loop history.

The loop does not stop at a fixed number of rounds. It stops when the exit
gate passes, when the iteration budget (default 4) is used up, or when the
evaluator says that only experiments can lift the score.

## Components used

| Stage | Component | Role |
|---|---|---|
| 1 | `deep-research` (optional), or the user's own paper folder | Corpus and literature map |
| 2 | `gap-ideation` | Candidate directions with sharp gaps and criteria |
| 2b | (this skill) | Motivation chain, idea box, formal steps, sanity check: `03_formal.md` |
| 2c | `check_card.py` (in `scripts/`) | Contribution card: validates it, prints its report tables, checks that high scores are claimed |
| 3 | `idea-evaluator` | The advisor and reviewer evaluation. This is the "supervisor" step. |
| 3c | `gap-ideation` (revision mode) | The author's response to each critique and the revised idea |
| 3 | `ledger.py` (in `scripts/`) | Critique ledger: checks that each round closed something, prints the report tables |
| 3 | `check_gate.py` (in `scripts/`) | Deterministic exit-gate check, with a one-point sensitivity check; reads the card |
| 4a | `scientific-figure-making` and `scripts/loop_figures.py` | Figures: house style, loop figures from the gate files, the ledger and the card |
| 4b | `research-paper-writing` (optional) | Paragraph flow of the paper-style report |

**About the "supervisor" skill.** No skill named `supervisor` is installed.
`idea-evaluator` is the closest match: it states that it evaluates "from the
combined perspective of a top-venue reviewer and an experienced advisor". It
is therefore the default evaluator. If the user has a separate supervisor
skill or a written supervisor checklist, set `EVALUATOR` to that path at the
start of the run. Stage 3 then uses it instead, and the gate in Stage 4 is
unchanged.

## Stage 0: brief and run folder

Ask only what is needed to set the run up. Do not ask about things already in the files.

- Research questions, constraints (compute, data, hours per week), target venue tier.
- Paper set path: a folder with one entry per paper (title and abstract at least), or a topic for `deep-research`.
- Optional: `EVALUATOR` path, `MAX_ITER` (default 4).

Create the run folder:

```
loop-runs/<YYYY-MM-DD>-<slug>/
  00_brief.md
  01_literature_map.md
  02_candidates.md
  03_formal.md                      (motivation chain, idea box, notation, numbered steps, worked example)
  contribution_card.json            (target, contribution type, contributions, improvements, metrics, history)
  iter_01.md ... iter_NN.md        (evaluation, then the revision for the next version)
  gate_iter_01.json ... gate_iter_NN.json
  gate_log.json
  critique_ledger.json              (every critique, its responses and its status per round)
  figures/                          (make_figures.py, *.png, *.pdf)
  report.md
```

Write each stage's output to its file before starting the next stage. If the
session is interrupted, resume from the last file.

## Stage 1: literature review

1. Read the paper set (titles and abstracts). If only a topic is given, run `deep-research` first.
2. For each paper, record one line: contribution, limitation, and the
   research question it answers.
3. Build a map: group the papers into 3-6 MECE branches. Note which branches
   are thin, meaning fewer than 3 papers. A thin branch is a candidate gap
   and must be marked as such. It is not a finding yet.
4. List tensions: papers that conflict under different conditions.
5. Write `01_literature_map.md`. Every claim cites a paper by its cite_id.

Stop and tell the user if fewer than 4 usable papers are available. Ask for
more before continuing.

## Stage 2: candidate generation

Run `gap-ideation` on the literature map. Keep at most 3 candidates. Each
candidate carries its gap sentence, its motivation and method criteria, and
its minimum experiment. Write `02_candidates.md`. Choose the candidate for
iteration 1 that has the sharpest gap, not the most features.

## Stage 2b: state the motivation and formalise the idea (before any scoring)

Do this for the chosen candidate and write it to `03_formal.md`. The loop
scores this document, not a verbal sketch. A verbal claim can survive
several rounds of scoring with errors that writing it as equations exposes
at once. Formalise first.

**1. Motivation chain: four sentences, one each.**
Need (who needs what, and why now) → Obstacle (what stops them today) →
Why current answers fall short (name the closest works) → What is missing
(the gap, as one thing a reader could check). If a sentence cannot be
written without "and", the motivation is not yet clear.

**2. Idea box: one table.**
Input → What is done → Output → The claim (one sentence, falsifiable) →
What is new against the closest work → What has been checked so far →
The first test. The claim is the statement of contribution C1 in the card
below, word for word.

**3. Formal description.**
- A notation table. Every symbol used later appears here.
- The modelling assumptions, stated as assumptions.
- The idea as 3 to 6 **numbered steps**. Each step has: the statement as an
  equation or an algorithm line; a derivation of two to five lines, or a
  citation; a status label (**known**, **derived here**, **conjecture**);
  and what observation would falsify it.
- A worked numeric example: put small round numbers through every step.
- For an idea with no mathematics (a system design, a measurement study),
  write the steps as a precise procedure with inputs, outputs and
  invariants, and keep the status labels.

**4. Sanity check of the algebra (when the steps are equations).**
Simulate each derived step on the smallest synthetic problem where the
formula should hold exactly, and compare. Save the numbers to
`figures/sim_*.json`. This checks the report's mathematics; it is not
evidence about the real system and must be labelled so everywhere. If a
step fails the check, the step is wrong or its status is "conjecture":
change the document, do not hide the result. A failed step is a finding
and goes into the report.

## Stage 2c: the contribution card (what is new, what improves, for whom, measured how)

Write `contribution_card.json` (format and validator in
`scripts/check_card.py`; a filled example from a real run is in
`scripts/example_contribution_card.json`, an illustrative template with placeholder citations). Without it, a report can leave
the reader unable to say, after the idea box, what exactly is being
contributed, what quantity gets better and against what,
or how success will be measured. The card exists so that these are
written once, checked by a script, and copied into the report unchanged.

**Target.** Three sentences and a list:
- *Object*: the thing the idea acts on (a model component, a dataset, an
  algorithm's state, a protocol, a population). Name the unit.
- *Beneficiary*: who needs the result and what decision it changes for them.
- *Setting*: the regime in which the claims hold (input type, budget,
  adversary, scale). A claim with no setting is a claim about everything.
- *Out of scope*: what the idea does not promise. At least one item.

**Contribution type.** One of: new problem, new method, new theory, new
measurement, new artifact, negative result, system. A paper has one primary
type; it sets what the reviewer will expect as evidence.

**Contributions C1..Cn (one to four).** Each has a kind (theory, method,
measurement, artifact, negative, problem), a one-sentence falsifiable
statement, the closest works it is new against (cite_ids) and the
difference in one sentence, the numbered steps of `03_formal.md` that carry
it, the metric ids that test it, the evidence it has now (none, argument,
derivation, synthetic, real-data) and a status (claimed, checked, narrowed,
refuted, limitation). A contribution with no metric cannot be tested and is
rejected by the validator.

**Improvements I1..Im.** One row per claimed improvement, each tied to one
of the evaluator's five dimensions:

| Dimension | What a row on it must name |
|---|---|
| Higher | the effectiveness or accuracy quantity that rises |
| Faster | the time or cost quantity that falls |
| Stronger | the robustness, noise-tolerance or generalisation quantity that improves |
| Cheaper | the data, annotation or solution cost that falls |
| Broader | the extra domain or setting the idea now covers, as a measurable scope |

Each row has: the **quantity** (a thing that can be measured: a bound, a
latency, an F1 under drift, a fraction of heads; adjectives such as
"better", "robust", "efficient" are not quantities and the validator warns
on them), the **baseline** it is compared with (a named method or bound
from the closest works), **from** (the baseline's value, or "unknown"),
**to** (the claimed value, bound or direction with magnitude), the
**condition** under which it holds, the **metric** that measures it, the
**contribution** it belongs to, and a **status** (claimed,
checked-synthetic, measured, refuted).

Rules:
- If no row can be written for a dimension, the idea does not claim that
  dimension. The evaluator keeps it at the neutral default, and the gate
  refuses a score of 7 or more on it. Fewer honest rows beat more vague ones.
- If no row can be written at all, the idea is not yet an idea. Return to
  Stage 2.
- A theory contribution that only supports another contribution (a
  tightness result, a lemma) may have no improvement row; the validator
  warns, and the report says what it supports.

**Metrics M1..Mk.** Each has a name, a definition (formula or procedure),
a unit, the direction that is better, what it is measured on (dataset,
model, testbed), at least one baseline, a **success threshold written now,
before any experiment**, and the experiment id that measures it. Mark one
metric as primary. A threshold set after the result is seen is not a
threshold; the ledger and the report record when each threshold was set.

Then run:

```
python3 <skill_dir>/scripts/check_card.py check contribution_card.json
```

Fix every entry under `errors`. Answer every `warnings` entry either by
changing the card or by one sentence in the report's limitations section.
Print the report tables with `check_card.py table`.

**Clarity check (after 2b and 2c).** Answer each of these in one sentence
using only the text of `03_formal.md` and the card: Who needs this? What
fails today? What is the idea? What does it act on, and in which setting?
What is new against the closest work? What does it improve, measured by
which quantity, against which baseline, by how much, under what condition?
What is the primary metric and its success threshold? What is the first
test? Rewrite until all eight can be answered.

## Stage 3: review, respond, do the work, re-review (the loop)

A round is a review round as in peer review: the evaluator writes critiques,
the author answers each one and changes the idea, the evaluator checks each
answer. The **critique ledger** (`critique_ledger.json`, format in
`scripts/ledger.py`) carries every critique from the round it is raised to
the round it is closed. Without it, a loop can raise the score by
rewording; the ledger exists to stop that.

Repeat for `iter = 1 .. MAX_ITER`.

### 3a. Evaluate (the reviewer)

**Invoke the evaluator skill with the Skill tool** (`EVALUATOR`, default
`idea-evaluator`). Do not imitate it from memory. If the skill cannot be
invoked, say so in `00_brief.md` and in the report.

Give it `03_formal.md`, the contribution card and the brief. Do not pass
earlier **scores or verdicts**, so the new scores are not anchored. Do pass
the **open critiques and the author's responses** from the ledger: the
reviewer must check them.

**Independence.** If the user has allowed sub-agents, run the evaluator in a
fresh one. If not, run it in the same session and state in the brief and the
report that the scores are self-evaluated.

The evaluator produces, and `iter_NN.md` records:

1. **Reassessment of every earlier critique that is not closed.** For each:
   read the author's response and the artifact, then set the status:
   `resolved`, `partly`, `open`, `withdrawn` (the critique was wrong), or
   `limitation` (accepted as a stated limit of the work). Give the reason in
   one or two sentences. A critique is not resolved because the text now
   sounds better; it is resolved because an equation, a check, a reading or
   a scope statement changed. No artifact, no status change.
2. **New critiques**, each with an id, a severity (CRITICAL, MAJOR, MINOR),
   the evidence, and how it could be resolved: `argument`, `derivation`,
   `reading`, `simulation`, or `experiment`. Critiques may target the card:
   a contribution that is not falsifiable, an improvement row with no real
   baseline or a vague quantity, a metric that cannot separate the idea
   from its baseline, a threshold set after the fact, a target setting
   wider than the steps support. These are usually resolved by `argument`
   or `derivation` and are as serious as critiques of the mechanism.
3. The five dimension scores with evidence. **Each score names the
   improvement row (I-id) it rests on, or says "not claimed".** A dimension
   with no live row stays at the neutral default of 5, at most 6 if the
   evaluator sees grounds the card does not claim; in that case the
   evaluator says so and the author decides next round whether to add the
   row. For each score that changed since the last round, **which closed or
   new critique moved it**. A score may not rise in a round with no closure.
4. The gap-ideation criteria check and the novelty check against at least 3
   named closest works (reading depth stated; unread works stay unchecked).

Write all of it into the ledger, then run:

```
python3 <skill_dir>/scripts/ledger.py check critique_ledger.json <iter>
```

Fix every entry under `errors` before going on.

### 3b. Gate check

Write `gate_iter_NN.json` (format in `scripts/check_gate.py`), run

```
python3 <skill_dir>/scripts/check_gate.py gate_iter_NN.json contribution_card.json
```

and append the output to `gate_log.json`. Always pass the card: it adds the
conditions `contribution_card_complete` and `high_scores>=7_backed_by_card`.
If the second one fails, the output lists the dimensions scored 7 or more
that the card does not claim. Either the card gains a row with a quantity, a
baseline and a metric (and the evaluator re-scores next round against it),
or the score is wrong. Do not fix it by editing the score.

Set `remaining_lifts_need_data` to true **only when** the ledger check shows
`open_workable_in_session` is empty: every open critique needs an experiment
that cannot be run in this session. Reading a paper in full, deriving a
bound, and running a synthetic check are work the loop does itself; they are
not a reason to stop.

Act on the gate decision together with the ledger's `progress_hint`:

- `PASS`: go to Stage 4.
- `CONTINUE` with `PROGRESS` or `FIRST_ROUND`: go to 3c.
- `CONTINUE` with `NO_PROGRESS_BUT_WORK_REMAINS`: the last revision changed
  words, not substance. Go to 3c and do the work step for at least one open
  CRITICAL or MAJOR critique before any re-evaluation. Two such rounds in a
  row: stop, report as not converged, and say that the loop stalled.
- `PIVOT`: two consecutive `Reject and Pivot` verdicts. Take the next
  candidate from `02_candidates.md`, run Stage 2b and 2c on it, start a new
  ledger section and a new card (keep the old card as
  `contribution_card_<slug>.json`), and note the pivot in the report.
- `STOP_NEEDS_EVIDENCE`: go to Stage 4, not converged, experiments first.
- `STOP_BEST_SO_FAR`: budget used up. Go to Stage 4, not converged.

If the gate output has `"fragile": true`, do not nudge a borderline score.

### 3c. Respond and revise (the author)

**Invoke `gap-ideation` with the Skill tool, in revision mode** (its section
"Revision mode"). Give it `03_formal.md`, the card, the literature map, and
the open critiques from the ledger. It returns, for every open critique:

- the author's **response**: accept, partly accept, or reject, with the reason;
- for each CRITICAL and MAJOR critique, **at least two different ways to
  answer it** (for example: change the mechanism, narrow the claim, add a
  check, replace the step, pivot the gap) and which one is chosen and why;
- the **change** to the idea, tied to a criterion, and **what it does to
  the card**: which contribution, improvement row or metric changes.

Rules:

- CRITICAL first, then MAJOR, then the lowest-scoring dimension.
- Rejecting a critique is allowed and must be argued; the evaluator decides
  next round whether to withdraw it.
- Do not add a technique only to raise a score. Do not add an improvement
  row only to back a score; a row needs a step that produces the quantity
  and a metric that can measure it.
- Do not change the gap sentence unless a CRITICAL critique attacks it; if
  it changes, log it.

### 3d. Do the work

A response is a promise; this step keeps it. For every critique whose
`resolve_by` is not `experiment`, produce the artifact now:

| `resolve_by` | Work | Artifact |
|---|---|---|
| `reading` | Fetch and read the closest work in full (not the abstract); quote the passage that settles the question | URL and the quoted passage in `iter_NN.md` |
| `derivation` | Change or add the step in `03_formal.md`, with the derivation | The changed step |
| `simulation` | Extend the sanity check; save numbers | `figures/sim_*.json` and the step figure |
| `argument` | State the scope or the condition precisely in `03_formal.md` and in the card's target or condition fields | The changed text |

Then update `03_formal.md` (steps, status labels, idea box, "what stands and
what does not") **and the card**: a narrowed claim changes `condition` or
`to`; a claim shown false sets the improvement to `refuted` and the
contribution to `refuted` or `narrowed`; a known technique found by reading
moves its contribution to `narrowed` with the difference rewritten; a new
check raises `evidence_now`. Nothing is deleted from the card. Append one
`history` entry per change with the round, the critique id and the change.
This record of **contribution drift** goes into the report, so a reader can
see what was claimed at the start and what survived. Re-run
`check_card.py check` after every change.

Write into the ledger, for each critique answered, the `response`,
`options_considered`, `change` and `artifact`. Leave the status for the
evaluator to set in the next 3a.

If a reading shows the idea is already published, that is a result: record
it, and either pivot the gap or stop.

Record at the end of `iter_NN.md` what the round cost (time, scope given
up). Then return to 3a with `iter = iter + 1`.

## Stage 4: figures and report

Reach this stage on `PASS`, `STOP_NEEDS_EVIDENCE`, `STOP_BEST_SO_FAR`, or
after a pivot is exhausted.

### 4a. Figures

Load `scientific-figure-making` before drawing. A report with tables only
is not finished. Make these figures, in this order of the story:

| # | Figure | Kind | Source |
|---|---|---|---|
| 1 | Problem (motivating example): what existing work assumes next to what the target system does | Schematic | The gap sentence |
| 2 | Literature matrix: branches against the properties the brief needs together | Qualitative heatmap | `01_literature_map.md` |
| 3 | Preliminary evidence, only if the project already has data | Data | The project's own result files |
| 4 | Method overview, with each contribution C1..Cn marked on the step that carries it | Schematic | Final idea, the card |
| 4b | Contribution and evidence map: (a) each contribution on the evidence ladder (none, argument, derivation, synthetic, real-data) with its status; (b) improvement claims per dimension by status, unclaimed dimensions marked | Data | `contribution_card.json` |
| 5 | **One figure per numbered step** of the formal description: what the step does, and the formula against its sanity check | Schematic, closed-form curve, or synthetic check | `03_formal.md`, `figures/sim_*.json` |
| 6 | Experiment roadmap with go and no-go gates; each experiment labelled with the metric it measures and its threshold | Timeline | Minimum experiments, the card's metrics |
| 7 | Score trajectory and five dimensions per round | Data | `gate_iter_*.json`, `gate_log.json` |
| 8 | Gate conditions per round (including the two card conditions) | Data | `gate_log.json` |
| 8b | Critique ledger: status of every critique after each round | Data | `critique_ledger.json` |
| 9 | Sensitivity of the final score | Data | Last `gate_iter_*.json` |

Figures 4b, 7 to 9, and the ledger figure, come from the shipped script:

```
python3 <skill_dir>/scripts/loop_figures.py <run_dir>
```

The step figures (row 5) show the mechanism one step at a time: a reader
should be able to follow the idea from the figures alone. A worked example
is in `scripts/example_step_figures.py` (estimator geometry, formula against
Monte Carlo, convergence of an estimator, prediction against simulation).
Number the figures in the report in reading order.

Figures 1 to 6 are specific to the idea. Write `figures/make_figures.py` in
the run folder and import the style from the shipped script
(`PALETTE`, `apply_publication_style`, `finalize_figure`). A worked example
with all six figure kinds is in `scripts/example_make_figures.py`; copy its
helpers (`box`, `arrow`, `blank`) and replace the content.

Rules for figures:

- **No invented data.** A figure shows data that exists in a file, a
  closed-form consequence of the design, a synthetic check of a formula
  (numbers saved to a file, labelled synthetic inside the figure), or a
  schematic. Say which one in
  the caption. Never draw an expected result as if it were measured.
- A figure built from toy or synthetic data carries that label inside the
  figure, not only in the caption.
- Colour roles: blue for the proposal, red for the attack or the baseline
  that fails, green for what is safe or improved, grey for neutral.
- English labels inside figures. Captions in the user's language.
- Look at every rendered PNG before using it. Fix overlapping text,
  clipped labels, and unreadable hatching. Then check each number in a
  data figure against its source file.
- Skip a figure when it has nothing to show (for example figure 3 with no
  project data). Do not fill the slot with decoration.

### 4b. Report

Write `report.md` in the user's language. Technical terms stay in English.
Tell the story from the start of the problem, the way a paper does. A reader
who has not seen the run must be able to follow it. The loop history comes
after the idea, not before it.

```
# [Idea name]

[Status box: PASS or NOT CONVERGED with the score, what blocks it, the kind
of evidence, the evaluator and whether it was independent, corpus,
constraints; then one line per contribution C1..Cn with its status and its
evidence level, so the reader knows at once what stands]

## Motivation in four sentences
[the motivation chain from 03_formal.md, numbered 1-4]

## The idea in one box
[the idea-box table from 03_formal.md]

## Contribution: what is new, what it improves, for whom, measured how
[the tables printed by `check_card.py table`, in this order:
 (a) contribution type and target: object, beneficiary, setting, out of scope;
 (b) contributions C1..Cn: statement, new against which works and the
     difference, the steps that carry it, its metrics, evidence now, status;
 (c) what it improves: one row per claim with dimension, quantity, baseline,
     from -> to, condition, metric, status; the dimensions not claimed are
     listed as such;
 (d) metrics: definition, unit, direction, measured on, baselines, the
     pre-registered success threshold, the experiment;
 (e) changes to the card during the loop (contribution drift)]  Figure 4b

## Abstract
[problem, gap, idea, the contributions by id, the primary improvement claim
 with its baseline, status, first action: 6-8 sentences]

## 1. Introduction
[context -> problem -> open question -> why existing tools do not apply
 -> the idea in one sentence -> the contributions, as the same C1..Cn in
 the same order and words as the card, each with the quantity it improves
 and the baseline]                                              Figure 1

## 2. Background and problem setting (threat model for security work)
[the target from the card: the object, the beneficiary, the setting; the
 adversary or the constraint; what is NOT promised (out of scope)]

## 3. Related work and the gap
[branches, table, the gap sentence, how the gap was searched; for each
 closest work, which contribution it is the baseline of]        Figure 2

## 4. Preliminary evidence (only if the project has data)        Figure 3
[signals for and against; label toy data as toy]

## 5. Method overview                                           Figure 4
[the steps in prose; each contribution C-id is named at the step that
 carries it]

## 6. Formal description, step by step                 one figure per step
[6.0 notation table and assumptions; then one subsection per numbered step:
 the equation, the short derivation, the status label, the step figure;
 then the worked numeric example; then the sanity-check results]
## 6b. What stands and what does not
[table: each claim, the contribution it supports, its status after
 checking, its weak point. A step that failed its check is listed here in
 bold, not removed]

## 7. Evaluation plan                                           Figure 6
[7.1 metrics and thresholds: the metric table from the card, with the
     primary metric first and the round in which each threshold was set;
 7.2 baselines and data: each baseline named with the closest work it comes
     from, each dataset, model or testbed with its size;
 7.3 experiments in order: for each, the metrics it measures, the
     improvement rows it tests, the go and no-go condition on the threshold,
     written before the experiment;
 7.4 time and compute]

## 8. The review rounds in detail                     Figures 7-9 and ledger
[8.0 one paragraph: how many rounds, how many critiques raised, how many
 closed and by what kind of work, how many still open, why the loop stopped.
 Then the ledger figure.
 8.N one subsection per round, in this order:
   (a) the version reviewed, in two sentences;
   (b) the evaluator's critiques raised this round: table from
       `ledger.py table` (id, severity, critique, evidence, how to resolve);
   (c) for each earlier critique: the author's response, the options that
       were considered, the change made, the artifact, and the evaluator's
       reassessment with its reason; written as prose for CRITICAL and
       MAJOR critiques, table for MINOR ones;
   (d) the work done this round: what was read, derived or simulated, with
       the result, including results that went against the idea;
   (e) the scores, and for each score that moved, which critique moved it;
   (f) what changed in the card this round, by id.
 8.last what is still open and what kind of work each open critique needs;
        sensitivity of the score]

## 9. Final-round evaluation
[five dimensions: for each, the score, the improvement row it rests on or
 "not claimed", the evidence, and what would lift it; verdict; open flaws]

## 10. Novelty check
[closest works, reading depth, difference; works not yet checked]

## 11. Limitations of this report
[self-evaluation, gate changes, unproven claims, reading depth, unverified
 items, card warnings not resolved]

## 12. Conclusion and next steps
[one line per contribution: stands, narrowed to what, or refuted by what;
 the next experiment and the threshold it must meet]

## Appendix A. Reproducing the figures   ## Appendix B. Citation keys
```

Writing rules:

- The two boxes at the top (motivation, idea) must let a reader who stops
  there say what the problem is and what is proposed. The contribution
  section after them must let the reader say what is new, what gets better
  against what, for which object, and how it will be measured.
- The words that name a contribution, a quantity, a baseline or a metric
  are the same in the card, the status box, the abstract, the introduction,
  section 7, section 9 and the conclusion. If the card changes, change them
  all. Regenerate the tables from the card; do not retype them.
- Equations use LaTeX in Markdown (`$...$`, `$$...$$`). Every symbol is in
  the notation table. Every equation has a status label nearby.
- Each figure is introduced in the text before it appears and has a
  caption that says what to see and what kind of figure it is.
- If the status is NOT CONVERGED, the status box and the abstract say what
  blocks it. Do not make the reader find it in section 8.
- A refuted or narrowed contribution stays in the report with its history.
  Removing it would hide the loop's main result.
- One idea per paragraph. Lead with the point.
- Keep the earlier report when rewriting one (`report_v1.md`).

## Exit gate (summary)

The gate is implemented in `scripts/check_gate.py`. An idea passes only when
**all** of the following hold:

1. No CRITICAL fatal flaw is open, and at most one MAJOR flaw is open (the evaluator allows one MAJOR flaw under its strongest verdict).
2. The overall score is at least **8.0**. The overall score is the mean of
   the top 3 of the five dimension scores. The evaluator's rubric scores an
   idea by its strongest dimensions, and a dimension with no grounds stays
   at the neutral default of 5, so a mean over all five would fail almost
   every focused idea.
3. At least two dimensions are at 8 or higher (the evaluator's Strong Accept condition).
   No dimension is below **4**, because a score under 4 marks a regression the idea has not addressed.
4. Verdict is Strong Accept, or Accept with Revisions with at most 2 minor actions left.
5. All motivation criteria pass, and at least 80% of all criteria pass.
6. Novelty has been checked against at least 3 named closest works, each with a stated difference.
7. The contribution card is complete: `check_card.py check` reports no errors.
8. Every dimension scored **7 or more** has a live (not refuted) improvement
   row in the card: a quantity, a baseline, a condition and a metric. The
   two dimensions that satisfy condition 3 are therefore always claimed
   improvements, not impressions.

The threshold values are set at the top of `check_gate.py` (`BACKED_MIN`
for condition 8). Change them there if the user wants a stricter or looser
gate, and record the change in the report.

## Integrity rules

- Scores move only with evidence. A score of 8 or higher with no data must carry the "mechanism-based" label, and the minimum experiment must be defined.
- A dimension scores 7 or more only when the card claims an improvement on
  it with a measurable quantity, a named baseline and a metric. The gate
  checks this. A score the card cannot back is corrected by changing the
  score, not by adding a row without a step and a metric behind it.
- A success threshold is written before the experiment that measures it.
  The card's history shows when; a threshold changed after a result is a
  finding to report, not an edit.
- Do not invent references, results, or novelty claims. Unverified items go into section 8 of the report.
- A score rises only in a round where a CRITICAL or MAJOR critique was closed by an artifact. Rewording closes nothing.
- Every critique stays in the ledger and in the report, including withdrawn ones and ones that ended the idea.
- Every contribution stays in the card and in the report, including
  narrowed and refuted ones, with the round and the critique that changed
  it.
- The evaluator and the idea generator are invoked as skills. If either was imitated instead, the report says so.
- Do not lower the bar between rounds to make a candidate pass. If the threshold changes, that is a new run.
- The evaluator does not see prior scores or verdicts (Stage 3a); it does see the open critiques, the responses and the card. The report must say so.
- This workflow generates and judges ideas. It does not run experiments. Say so in the report.
- Figures follow the same rule as text: data, formula, synthetic check, or schematic, and the caption says which.
- A synthetic check tests the report's algebra only. Never present it as evidence about the real system.
- If formalising or checking shows that an earlier claim was wrong, say so in the report, name the earlier wording, and let the score fall.
- If the gate is fragile, show the sensitivity and leave the score as it is.

## Boundaries

- For paper prose, use `paper-writer` or `intro-drafter` after the report is accepted.
- For a check of an existing manuscript, use `pre-submission-reviewer`.
- For a full survey before the map exists, use `deep-research`.
