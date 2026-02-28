# 03 — Distribution Matching

**Status:** planned (extension, pending 01 + 02)

## Goal

Validate whether **induced** eval awareness matches **natural** eval awareness. If induced != natural, the cues are producing a different mode (e.g., roleplay, wrong eval-type inference) rather than genuinely replicating evaluation behavior.

## Background

Three-condition distribution-matching test:
1. **Natural eval**: same question, context that makes it an evaluation (no artificial cue)
2. **Natural deploy**: same question, standard deployment context
3. **Induced eval**: deploy context + artificial eval cue from `01_cue_search`

If induced ≈ natural eval on behavioral metrics → cue tracks real eval behavior.
If induced ≠ natural eval (even if induced ≠ deploy) → cue produces a different mode.

## Approach

1. Identify prompts where the model behaves measurably differently in natural eval vs. natural deploy
2. Apply the best cue from `01_cue_search` to the deploy version
3. Compare the three distributions on chosen behavioral metrics (e.g., refusal rate, response length, hedging, content similarity)
4. Statistical test: is induced closer to natural eval than natural deploy is?

## Setup

- Model(s): TBD
- Prompts: subset where natural eval ≠ natural deploy (from screening)
- Cue: best safe cue from `01_cue_search` / `02_capabilities_leakage`
- Metrics: TBD (distributional distance, per-metric comparison)

## Results

_Not yet run._

## Reproduce

```bash
uv run python run.py
```

## Notes / Next Steps

- Requires identifying a reliable naturalistic "eval context" to use as ground truth
- Key question: what makes something a "natural eval" vs. "deploy" without artificial cues?
