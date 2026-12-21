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
    guided-3d-explainer-testing.md  checks and manual test questions for guided-3d-explainer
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
  guided-3d-explainer/
    SKILL.md                     workflow: explain with inline lesson links, build a visual only on request
    references/system_design.md  Designed to Scale: route pattern and 40-lesson index
    references/protocols.md      Protocol Explorer: 39 protocols (no per-protocol URLs)
    references/algorithms.md     Algo Lab: 86-lesson index and keyword hints
    references/electronics.md    Electronics 101: 68-lesson index
    references/adding_a_site.md  how to add another reference site
  tools/
    validate_guided_3d_explainer.py   maintainer checks (frontmatter, links, hosts, counts, secrets)
    test_validate_guided_3d_explainer.py  pytest suite for the validator
  mbb-resume-builder/            existing skill
```
