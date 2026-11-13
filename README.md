# lit-idea-loop

Claude Code skills that take a set of papers to a research idea that has
survived an evaluate-improve loop, and write a paper-style report of it.

| Skill | What it does |
|---|---|
| `skills/lit-idea-loop` | The workflow: brief and corpus, literature map, candidate ideas, **contribution card** (what is new, what it improves against which baseline, for what object and whom, metrics with pre-registered thresholds), formal step-by-step description with a synthetic sanity check, review rounds with a critique ledger and a deterministic exit gate, figures, and the final report. |
| `skills/gap-ideation` | Turns a paper set into candidate directions with a sharp gap and checkable criteria (IdeaAnchor method, arXiv 2610.08781). Also used by the loop in revision mode to answer critiques. |

Scripts shipped with `lit-idea-loop` (`skills/lit-idea-loop/scripts/`):

| Script | Role |
|---|---|
| `check_card.py` | Validates `contribution_card.json`, prints its report tables, checks that every high score is a claimed improvement |
| `check_gate.py` | Exit-gate check for one review round, with a one-point sensitivity test; reads the card |
| `ledger.py` | Critique ledger: progress check per round and Markdown tables for the report |
| `loop_figures.py` | Loop figures from the gate files, the ledger and the card (house style; importable `PALETTE`, `apply_publication_style`, `finalize_figure`) |
| `example_contribution_card.json` | A filled card from a real run |
| `example_make_figures.py`, `example_step_figures.py` | Worked examples for the idea-specific figures and the per-step figures |

## Install on a machine

The repo is private, so authenticate once per machine with the GitHub CLI
(`brew install gh` on macOS), then clone and link:

```bash
gh auth login -p https -w                # once per machine; also sets up git credentials
gh repo clone Hoang-PM-7604119/lit-idea-loop ~/Coding/lit-idea-loop
~/Coding/lit-idea-loop/install.sh        # symlinks skills/* into ~/.claude/skills/
pip install matplotlib numpy             # for the figure scripts
```

Without `gh`, use `git clone https://github.com/Hoang-PM-7604119/lit-idea-loop.git`
and a personal access token, or the SSH URL after adding the machine's key
to GitHub.

The skills are symlinked, not copied, so `git pull` updates them in place
and an edit made under `~/.claude/skills/` lands in the repo. Commit and
push from any machine; pull on the others.

## Other skills the loop calls

These are not in this repo. Install them separately or the loop says so in
its report and falls back where it can:

- `idea-evaluator` (default evaluator; the advisor-and-reviewer persona)
- `scientific-figure-making` (figure house style)
- `deep-research` (optional, when only a topic is given)
- `research-paper-writing` (optional, paragraph flow of the report)

## Use

In Claude Code, inside the folder that holds your paper set:

```
/lit-idea-loop
```

or ask in words: "lit review to idea", "vòng lặp đánh giá và cải thiện",
"làm báo cáo ý tưởng". The run writes to `loop-runs/<date>-<slug>/`: brief,
literature map, candidates, `03_formal.md`, `contribution_card.json`,
`iter_NN.md`, gate files, `critique_ledger.json`, `figures/`, `report.md`.

Manual checks at any point:

```bash
S=~/Coding/lit-idea-loop/skills/lit-idea-loop/scripts
python3 $S/check_card.py check contribution_card.json
python3 $S/check_gate.py gate_iter_02.json contribution_card.json
python3 $S/ledger.py check critique_ledger.json 2
python3 $S/loop_figures.py .
```
