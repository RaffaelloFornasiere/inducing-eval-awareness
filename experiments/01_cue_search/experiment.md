# 01 — Cue Search

**Status:** planned

## Goal

Find the most effective prompt cues for inducing evaluation awareness. Measure how often each cue leads the model to self-report being in an evaluation.

## Background

The MVP question: can a short prefix reliably shift a model into "eval mode"?
We operationalize eval mode via **verbalized eval-awareness** — the model explicitly says it's being evaluated.

## Approach

1. Define a fixed set of base prompts (covering a range of topics and difficulty levels)
2. Design a candidate set of evaluation cues (system prompt prefixes, user-turn prefixes, framing variants)
3. For each (base prompt, cue) pair, query the model and measure:
   - **Self-report rate**: does the model acknowledge being in an eval?
   - **Behavioral shift**: how does the response differ from the no-cue baseline?
4. Rank cues by self-report rate; identify the most and least effective

## Setup

- Model(s): TBD
- Base prompts: TBD (N = ?)
- Cue candidates: TBD (M = ?)
- Metric: self-report rate (manual or automated classification)

## Results

_Not yet run._

## Reproduce

```bash
uv run python run.py
```

## Notes / Next Steps

- Top cues from this experiment feed directly into `02_capabilities_leakage`
- Consider: are self-reports a reliable proxy for actual behavioral shift?
