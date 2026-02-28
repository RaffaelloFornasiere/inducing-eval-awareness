# src/

Shared library code for the `inducing_eval_awareness` package.

Only add things here when the same logic is reused across **two or more experiments**. Early on, keep code inside experiment folders until patterns stabilize.

## Package: `inducing_eval_awareness`

```
src/inducing_eval_awareness/
├── __init__.py
```

Import in experiments or scripts:

```python
from inducing_eval_awareness import ...
```

## Install

```bash
uv sync          # install all dependencies including this package in editable mode
```
