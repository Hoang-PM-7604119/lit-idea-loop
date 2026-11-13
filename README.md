# lit-idea-loop

Claude Code skills (the workflow plus every skill it calls) that take a set of papers to a research idea that has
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
| `example_contribution_card.json` | An illustrative, domain-neutral card with placeholder citations |
| `example_make_figures.py`, `example_step_figures.py` | Domain-neutral templates for the idea-specific figures and the per-step figures; copy into `<run>/figures/` and replace the placeholders |

The skills are domain-independent: they carry no content from any earlier
research project, and work for any field with a paper set.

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

## Bundled dependency skills

The loop calls these skills; they are bundled here so one clone gives a
working setup. They are third-party work, kept unchanged under their own
licenses, for personal use in this private repo.

| Skill | Role in the loop | Source and license |
|---|---|---|
| `skills/idea-evaluator` | Default evaluator (advisor and reviewer persona) | CC-BY-4.0, per its SKILL.md |
| `skills/deep-research` | Optional survey when only a topic is given | CC-BY-NC-SA-4.0, per its SKILL.md |
| `skills/scientific-figure-making` | Figure house style | Built on [figures4papers](https://github.com/ChenLiu-1996/figures4papers) by Chen Liu |
| `skills/research-paper-writing` | Optional paragraph flow of the report | [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills), MIT (LICENSE in the folder) |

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
