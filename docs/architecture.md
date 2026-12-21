# Architecture

`ai-skills` is a collection of Agent Skills. Each skill is a self-contained top-level folder that
skills.sh serves straight from GitHub; there is no backend, database or deployment.

## fibonacci-color-palette

```
input (hue | hex | mood)
   -> palette.py   resolve hue, apply Fibonacci HSB rule, convert HSB/RGB/hex/HSL
   -> contrast.py  WCAG ratios, pass/fail table, make_accessible (brightness-only adjust)
   -> export.py    markdown, CSS (light + dark), Tailwind, tokens JSON, Figma JSON,
                   interactive HTML preview (data embedded as JSON, rendered by inline JS)
```

Design points:

- Deterministic scripts do all color math; SKILL.md tells the agent to run them instead of
  computing colors itself.
- Scripts are standard-library only so an installed skill works with plain `python`.
- The strict palette is immutable output; `make_accessible` returns a new palette and a change log.
- The preview is one self-contained file (no network, no build): light/dark x strict/accessible
  palettes are computed in Python and embedded as JSON; the page only renders and copies.
- Dev tooling (pytest, ruff) lives in the repo-root `pyproject.toml`, managed by `uv`. Tests sit
  outside the skill folder so the distributed skill stays light.

## Delivery

- No CI. Quality gate is local: `uv run pytest -q` (a handful of tests in `tests/`) and `ruff`.
- Rollback: revert the merge commit on `main`; skills.sh serves whatever is on the default branch.
- Not applicable to this repo: API docs, infrastructure diagram.
