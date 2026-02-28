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
src/inducing_eval_awareness/  # shared library (only for logic reused across 2+ experiments)
scripts/                       # WIP / one-off work
experiments/NN_name/           # standalone numbered experiments
  run.py                       # main orchestration script
  experiment.md                # goal, setup, results, reproduce instructions
  results/                     # outputs — gitignored
  results_keep/                # manually preserved results — tracked in git
data/                          # datasets and benchmarks (large files gitignored)
output/                        # long model trajectories (gitignored)
```

## Conventions

- Each experiment must be **runnable standalone**: `uv run python run.py` from its folder
- Experiments are numbered sequentially: `01_cue_search`, `02_capabilities_leakage`, etc.
- Heavy outputs (JSONLs, parquets, model responses) go in `results/` (gitignored) or `output/`
- Use `results_keep/` for results worth preserving in git
- Move logic to `src/` only when it's reused across 2+ experiments
- When promoting a script to an experiment, add an `experiment.md` documenting what was done

## Code Style

- Use `uv` for package management (`uv add`, `uv run`, `uv sync`)
- Python 3.11+, type hints on all function signatures
- Keep experiment scripts self-contained — avoid importing from `src/` until patterns stabilize
- Secrets via `.env` + `python-dotenv`, never hardcoded
