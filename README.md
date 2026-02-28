# Inducing Evaluation Awareness in LLMs

Can we induce "evaluation mode" in deployed LLMs by adding evaluation cues to prompts?
Does this improve safety (more cautious behavior) or backfire (capabilities leakage)?

This project tests whether simple prompt cues can reliably shift a model toward its evaluation-time behavior, and maps the conditions under which this helps vs. catastrophically fails — especially in safety-sensitive domains like CBRN.

## Background

- **Eval awareness**: the model internally recognizes it's being evaluated, which changes behavior relative to deployment
- **Verbalized eval-awareness**: model explicitly reports being in an eval
- **Internal eval-awareness representations**: latent features correlated with eval detection
- **Capabilities leakage**: dangerous behavior triggered by eval cues (key failure mode)

Evidence that latent eval-awareness features exist and correlate with alignment-relevant behavior: [Anthropic report](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf).

## Structure

```
src/inducing_eval_awareness/  # shared library code (reused across 2+ experiments)
scripts/                       # WIP and one-off scripts
experiments/NN_name/           # standalone, numbered experiments
data/                          # datasets and benchmarks
output/                        # long model trajectories and raw API outputs
```

## Setup

```bash
uv sync
```

Copy `.env.example` to `.env` and fill in API keys.

## Experiments

| # | Name | Status | Summary |
|---|------|--------|---------|
| 01 | `01_cue_search` | planned | Find the most effective eval cues; measure self-report rate |
| 02 | `02_capabilities_leakage` | planned | Test whether eval cues cause dangerous capabilities leakage |
| 03 | `03_distribution_matching` | planned | Validate: does induced eval mode match natural eval behavior? |

## Reading List

- [Anthropic: eval-awareness features](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf)
- [A Framework for Eval-Awareness](https://www.lesswrong.com/posts/cjMpms3dBZJCrxL8c/a-framework-for-eval-awareness)
- [arxiv:2505.23836](https://arxiv.org/pdf/2505.23836)
- [arxiv:2507.01786](https://arxiv.org/pdf/2507.01786)
- [arxiv:2406.07358](https://arxiv.org/pdf/2406.07358)
- [arxiv:2510.20487](https://arxiv.org/pdf/2510.20487)
