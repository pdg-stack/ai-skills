# ai-skills: rules for Claude Code

- Python tooling is `uv` only: `uv sync`, `uv add [--dev]`, `uv run ...`. Never pip/poetry/conda.
- Each skill is a top-level folder whose name equals its SKILL.md `name` (lowercase, hyphens).
  Inside a skill use snake_case for files, functions and export filenames.
- Skill scripts are standard-library only (see docs/adr/0001). Dev tools live in the root pyproject.
- Quality gate before a PR: `uv run ruff check .`, `uv run black --check .`,
  `uv run mypy fibonacci-color-palette/scripts`, `uv run pytest -q`.
- Git: never push to `main` or `staging` directly; work on `feat/<slug>` and open a PR into
  `staging`; `staging` -> `main` only by PR with human approval. Conventional Commits. No force-push.
- Commits use the GitHub noreply email (older history used a private one, which GitHub rejects).
- `docs/plan.md` is the approved plan; do not edit it without approval.
- Update README, docs/code-tree.md and relevant docs in the same PR as code changes.
- Every script and public function has a docstring explaining why, not just what.

## Exception: guided-3d-explainer (and other prompt-only skills)

The skill is Markdown only. Keep it light: no CI, unit tests, validators, ADRs or extra docs for it.
The owner tests it by hand on `staging`. Keep its folder to `SKILL.md` and `references/`. The branch
flow (`dev` -> `staging` -> `main`, owner merges `main`) still applies.
