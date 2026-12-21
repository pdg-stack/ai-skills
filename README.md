# AI Skills

A collection of reusable Agent Skills, published for install via [skills.sh](https://www.skills.sh/) and the `npx skills` CLI.

## Install

```sh
npx skills add pdg-stack/ai-skills
```

Or install a single skill:

```sh
npx skills add pdg-stack/ai-skills/mbb-resume-builder
npx skills add pdg-stack/ai-skills/fibonacci-color-palette
npx skills add pdg-stack/ai-skills/guided-3d-explainer
```

## Skills in this repo

| Skill | Description |
|---|---|
| [`mbb-resume-builder`](./mbb-resume-builder) | Build or rewrite a resume/CV in the exact style top strategy consulting firms (McKinsey, BCG, Bain) expect, delivered as a one-page `.docx`/`.pdf` plus a reviewer-notes document. |
| [`fibonacci-color-palette`](./fibonacci-color-palette) | Generate a four-color UI palette (primary, text, background, accent) from the Fibonacci HSB rule, check WCAG contrast, offer an accessible variant, and export CSS, Tailwind, design tokens, Figma variables and an HTML preview. |
| [`guided-3d-explainer`](./guided-3d-explainer) | Explain system design, internet protocols, algorithms and electronics concepts with a plain-language What/Why/When answer that links the matching guided 3D lesson inline, next to each concept. Builds its own step-through visual only on request. |

### Palette preview

`fibonacci-color-palette` writes an interactive page: copyable pills, contrast scores, a mock
dashboard and light/dark variants.

![Light, strict, palette tab](docs/screenshots/preview_light_strict.png)
![Dark, dashboard tab](docs/screenshots/preview_dark_dashboard.png)

## Repo layout

Each skill lives in its own top-level folder, named exactly like the skill's `name` field:

```text
ai-skills/
  <skill-name>/
    SKILL.md        # required — frontmatter (name, description) + instructions
    scripts/         # optional — executable helpers the skill can call
    references/      # optional — longer docs loaded on demand, not upfront
    assets/          # optional — templates, fixtures, static files
```

`skills.sh.json` at the repo root groups skills into sections on the repo's skills.sh page (cosmetic only — see [docs](https://www.skills.sh/docs/customize)).

## Contributing / adding a new skill

1. Create a new top-level folder named after the skill.
2. Fill in `SKILL.md` frontmatter: `name` (must match the folder name, lowercase-hyphenated) and `description` (what it does + when an agent should trigger it).
3. Keep `SKILL.md` itself short — move long reference material into `references/` and link to it.
4. If you add `scripts/`, keep them deterministic and document what they do and any side effects (network calls, file writes) in `SKILL.md`. If a script has dependencies, include a `package.json` (or equivalent) inside the skill folder so it's self-contained.
5. Test the skill locally with a coding agent before publishing.
6. Add the skill to the table above and to `skills.sh.json`.
7. Follow the branch flow below. No registry submission is needed: once a skill is on `main`, `npx skills add pdg-stack/ai-skills` works, and skills.sh lists it automatically from install telemetry the first time someone installs it.

### Branch flow

`feat/<name>` or `fix/<name>` -> `dev` (work and checks) -> `staging` (local testing by the owner) -> `main` (public; only the owner merges).

Before a change is merged to `staging`: run the skill's checks (for `guided-3d-explainer`, `uv run python guided-3d-explainer/scripts/validate.py --online`), scan for secrets, review the diff, and update the docs. See [docs/guided-3d-explainer-testing.md](docs/guided-3d-explainer-testing.md).

## Development

Python tooling uses [`uv`](https://docs.astral.sh/uv/). Skill scripts themselves are stdlib-only.

```sh
uv sync                                  # create .venv and install dev tools
uv run pytest -q                         # tests
uv run ruff check . && uv run black --check . && uv run mypy fibonacci-color-palette/scripts
```

Branches: `feat/<slug>` -> PR into `staging` (try skills locally here) -> PR `staging` -> `main`
(human approval). CI runs lint, type-check and tests on every PR. More: [plan](docs/plan.md),
[architecture](docs/architecture.md), [ADRs](docs/adr), [code tree](docs/code-tree.md).

## License

MIT — see [LICENSE](./LICENSE).
