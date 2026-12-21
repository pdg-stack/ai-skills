# ai-skills: rules for Claude Code

- Python tooling is `uv` only: `uv sync`, `uv add [--dev]`, `uv run ...`. Never pip/poetry/conda.
- Each skill is a top-level folder whose name equals its SKILL.md `name` (lowercase, hyphens).
  Inside a skill use snake_case for files, functions and export filenames.
- Skill scripts are standard-library only (see docs/adr/0001). Dev tools (pytest, ruff) live in the root pyproject.
- Keep it light: no CI/CD, no heavy tooling. Local gate only: `uv run pytest -q` and
  `uv run ruff check .`. Keep the test file small; keep skill folders free of dev-only files.
- Git: never push to `main` or `staging` directly; work on `dev` (or a short-lived `feat/<slug>`) and open a PR into
  `staging`; `staging` -> `main` only by PR with human approval. Conventional Commits. No force-push.
- Commits use the GitHub noreply email (older history used a private one, which GitHub rejects).
- `docs/plan.md` is the approved plan; do not edit it without approval.
- Update README, docs/code-tree.md and relevant docs in the same PR as code changes.
- Every script and public function has a docstring explaining why, not just what.

## Exception: guided-3d-explainer (and other prompt-only skills)

The skill is Markdown only. Keep it light: no CI, unit tests, validators, ADRs or extra docs for it.
The owner tests it by hand on `staging`. Keep its folder to `SKILL.md` and `references/`. The branch
flow (`dev` -> `staging` -> `main`, owner merges `main`) still applies.
