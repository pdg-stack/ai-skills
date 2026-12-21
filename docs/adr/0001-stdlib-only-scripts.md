# 0001: Standard-library-only skill scripts

## Context
Skills are installed by `npx skills add` into arbitrary agent environments. We cannot assume a
virtualenv, `uv`, or network access when the skill runs.

## Options considered
1. Depend on `colormath` or `coloraide` for conversions and contrast.
2. Use only the Python standard library (`colorsys`, `argparse`, `json`).

## Decision
Option 2. HSB/RGB/HSL conversion and WCAG luminance are a few lines each.

## Rationale and trade-offs
- Installed skills run with plain `python`; no dependency install step to fail.
- Less code reuse and no wider color spaces (APCA, OKLCH). Acceptable for v1; revisit for v2.
- Dev tools (pytest, ruff, black, mypy) are dev-only and managed with `uv`.
