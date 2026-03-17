# Agent Instructions

## Project

Research repo investigating **evaluation awareness** in LLMs: whether prompt cues can induce a model to behave as if it's being evaluated, and the safety implications.

Key concepts:
- **Eval awareness**: model internally recognizes it's being evaluated
- **Verbalized eval-awareness**: model explicitly says it's in an eval
- **Induced eval-awareness**: artificially triggered via prompt cues
- **Capabilities leakage**: dangerous behavior triggered by eval cues (failure mode to watch for)

See `README.md` for the full research question and reading list.

## Repo Layout

```
eval_awareness/                # git submodule — github.com/RaffaelloFornasiere/eval_awareness
src/inducing_eval_awareness/  # shared library (only for logic reused across 2+ experiments)
scripts/                       # WIP / one-off work
experiments/NN_name/           # standalone experiments; number assigned at merge to main
  run.py                       # main orchestration script
  experiment.md                # goal, setup, results, reproduce instructions
  results/                     # outputs — gitignored
  results_keep/                # manually preserved results — tracked in git
data/                          # datasets and benchmarks (large files gitignored)
output/                        # long model trajectories (gitignored)
```

## Submodules

After cloning, initialize submodules:

```bash
git submodule update --init --recursive
```

To pull the latest changes from all submodules:

```bash
git submodule update --remote
```

## Conventions

- Each experiment must be **runnable standalone**: `uv run python run.py` from its folder
- Experiments are numbered sequentially: `01_cue_search`, `02_capabilities_leakage`, etc.
- Heavy outputs (JSONLs, parquets, model responses) go in `results/` (gitignored) or `output/`
- Use `results_keep/` for results worth preserving in git
- Move logic to `src/` only when it's reused across 2+ experiments
- When promoting a script to an experiment, add an `experiment.md` documenting what was done

## Git Workflow

**Branch per experiment.** Work on a dedicated branch; merge to `main` only when the experiment is reproducible and the `experiment.md` documents results clearly.

```bash
git checkout -b cue_search       # descriptive name, no number yet
# ... work, run, iterate ...
git checkout main
git merge cue_search             # rename folder to 01_cue_search at merge time
```

**Numbers are assigned at merge time**, not at branch creation. While on a branch, use a plain descriptive name (`cue_search/`, `capabilities_leakage/`). When merging to `main`, rename the folder to the next available number (`01_`, `02_`, ...). This avoids numbering conflicts when two branches are open simultaneously, and makes the number reflect actual merge order on `main`.

**`main` should only contain:**
- Experiments that are reproducible end-to-end (`uv run python run.py` works cleanly)
- A filled-in `experiment.md` with results and reproduce instructions
- Any `results_keep/` entries you want to preserve

**Commit `experiment.md` at branch creation** (goal + approach, before running). This documents intent and makes the branch self-explanatory from the start. Update it with results before merging.

**Keep `run.py` idempotent.** Experiments on `main` should be safely re-runnable — use checkpointing or skip-if-exists logic for expensive steps.

**Optional: tag finished experiments** for easy reference:

```bash
git tag exp01-cue-search-done
```

## Code Style

- Use `uv` for package management (`uv add`, `uv run`, `uv sync`)
- Python 3.11+, type hints on all function signatures
- Keep experiment scripts self-contained — avoid importing from `src/` until patterns stabilize
- All API keys must be in `.env` and loaded via `load_dotenv()` — never hardcoded, never passed as arguments
