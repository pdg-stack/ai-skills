# Code tree

```
ai-skills/
  README.md                      repo overview, install, skill table, dev commands
  CLAUDE.md                      working rules for Claude Code in this repo
  skills.sh.json                 skills.sh page grouping
  pyproject.toml / uv.lock       dev tooling (pytest, ruff, black, mypy) via uv
  .python-version                pinned Python (3.12)
  .github/workflows/ci.yml       lint, type-check, test
  docs/
    plan.md                      approved plan for fibonacci-color-palette
    architecture.md              design notes
    screenshots/                 preview page screenshots (embedded in README)
    adr/                         architecture decision records
    code-tree.md                 this file
  fibonacci-color-palette/
    SKILL.md                     triggers, workflow, rule, assumptions
    scripts/palette.py           Fibonacci HSB rule, conversions, mood lookup
    scripts/contrast.py          WCAG contrast, pass/fail table, accessible adjuster
    scripts/export.py            markdown, CSS, Tailwind, tokens, Figma, preview
    references/                  mood table, rule background, accessibility notes
    assets/preview_template.html strict vs accessible preview markup
    tests/                       pytest suites for palette, contrast, export
  mbb-resume-builder/            existing skill
```
