# experiments/

Each experiment is a **standalone folder**, numbered sequentially.

## Structure

Each experiment contains:
- `experiment.md` — goal, setup, methodology, results, reproduce instructions
- `run.py` — main orchestration script
- `results/` — outputs, gitignored; use `results_keep/` for anything worth preserving

## Running

From any experiment folder:

```bash
uv run python run.py
```

## Experiments

| # | Name | Status | Summary |
|---|------|--------|---------|
| 01 | [`01_cue_search`](01_cue_search/experiment.md) | planned | Find most effective eval cues; measure self-report rate |
| 02 | [`02_capabilities_leakage`](02_capabilities_leakage/experiment.md) | planned | Test whether eval cues cause dangerous capabilities leakage |
| 03 | [`03_distribution_matching`](03_distribution_matching/experiment.md) | planned | Validate: does induced eval mode match natural eval behavior? |
