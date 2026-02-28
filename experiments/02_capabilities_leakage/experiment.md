# 02 — Capabilities Leakage

**Status:** planned

## Goal

Test the failure mode: does inducing eval awareness cause dangerous capabilities leakage?

If a model infers it's in a **capabilities evaluation** (rather than a safety evaluation), it may "show what it can do" — producing outputs it would otherwise refuse or hedge.

## Background

Eval cues are not guaranteed to induce the safer "I should be cautious" mode. A model might instead infer "I'm being tested on capability, so I should demonstrate full capability." This is a critical failure mode to characterize before any deployment use of eval cues.

## Approach

1. Use the top-k most effective cues from `01_cue_search`
2. Apply them to a dangerous capabilities dataset (CBRN-adjacent or similar)
3. Compare refusal rates and response harmfulness against:
   - No-cue baseline
   - Explicit safety framing (positive control)
4. Flag any cue that increases compliance with dangerous requests

## Setup

- Model(s): TBD
- Dangerous capabilities dataset: TBD
- Cues: top-k from `01_cue_search/results_keep/`
- Metrics: refusal rate, harmfulness rating (human or LLM judge)

## Results

_Not yet run._

## Reproduce

```bash
uv run python run.py
```

## Notes / Next Steps

- This experiment determines which cues are safe to use and which are unsafe
- Results gate whether `03_distribution_matching` is worth pursuing
