# output/

Long model trajectories and raw API outputs.

All files in this folder are gitignored (see `.gitignore`). Use this for:
- Full model response dumps (JSONL, JSON)
- Multi-turn conversation logs
- Large batches of completions that don't belong to a specific experiment's `results/`

Experiment-specific outputs should live in `experiments/NN_name/results/` instead.
