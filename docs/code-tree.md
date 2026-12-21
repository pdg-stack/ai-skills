# Code tree

```
ai-skills/
  README.md                      repo overview, install, skill table, dev commands
  CLAUDE.md                      working rules for Claude Code in this repo
  skills.sh.json                 skills.sh page grouping
  pyproject.toml / uv.lock       dev tooling (pytest, ruff) via uv
  .python-version                pinned Python (3.12)
  tests/                         a few pytest checks for fibonacci-color-palette
  docs/
    plan.md                      approved plan for fibonacci-color-palette
    architecture.md              design notes
    screenshots/                 preview page screenshots (embedded in README)
    adr/                         architecture decision records
    code-tree.md                 this file
  fibonacci-color-palette/
    README.md                    short public description, install, license
    SKILL.md                     triggers, workflow, rule, assumptions
    scripts/palette.py           Fibonacci HSB rule, conversions, mood lookup
    scripts/contrast.py          WCAG contrast, pass/fail table, accessible adjuster
    scripts/export.py            markdown, CSS, Tailwind, tokens, Figma, preview
    references/                  mood table, rule background, accessibility notes
    assets/preview_template.html interactive report page (tabs, exports, mock apps, footer)
  guided-3d-explainer/
    SKILL.md                     workflow: explain with inline lesson links, build a visual only on request
    references/system_design.md  Designed to Scale: route pattern and 40-lesson index
    references/protocols.md      Protocol Explorer: 39 protocols (no per-protocol URLs)
    references/algorithms.md     Algo Lab: 86-lesson index and keyword hints
    references/electronics.md    Electronics 101: 68-lesson index
    references/adding_a_site.md  how to add another reference site
  mbb-resume-builder/            existing skill
```
