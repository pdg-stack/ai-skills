# Plan: `fibonacci-color-palette` skill

## Goal

Add an Agent Skill to the `ai-skills` repo, installable through skills.sh
(`npx skills add pdg-stack/ai-skills/fibonacci-color-palette`). Given a hue, a brand hex or a mood
word, it generates a four-color UI palette from the Fibonacci HSB rule, validates WCAG contrast,
offers a minimally adjusted accessible variant, exports common formats and renders a preview.

## The rule

| Role | Hue | Saturation | Brightness |
|---|---|---|---|
| Primary | H (0-360) | 55 | 89 |
| Text | H | 89 | 55 |
| Background | H | 5 | 100 |
| Accent | (H + 144) mod 360 | 55 | 89 |

55, 89 and 144 are Fibonacci numbers. Text and background keep the primary hue; accent keeps the
primary saturation and brightness. These assumptions are configurable in the engine. The rule
ignores contrast, so the skill always validates and warns.

## Decisions

- Strict Fibonacci output is the default. An accessible variant is produced alongside it.
- v1 is palette only (no typography or spacing). Dark mode, neutrals, semantic colors and
  alternate accent offsets (89, 233) are v2.
- The skill is named `fibonacci-color-palette` (the Agent Skills spec allows lowercase letters,
  digits and hyphens). Python files, functions and export filenames are snake_case.
- Scripts use only the Python standard library so the installed skill is self-contained. Development
  tooling runs through `uv`.

## Architecture

Input resolver -> palette engine -> validator -> exporters -> preview.

```
fibonacci-color-palette/
  SKILL.md
  scripts/    palette.py  contrast.py  export.py
  references/ mood_to_hue.md  fibonacci_rule.md  accessibility_notes.md
  assets/     preview_template.html
  tests/      test_palette.py  test_contrast.py  test_export.py
```

- `palette.py`: HSB/RGB/hex/HSL conversion, mood-to-hue lookup, four-color palette builder.
- `contrast.py`: WCAG 2.x luminance and contrast ratio, pass/fail table for four pairs
  (text on background, text on primary: 4.5:1; accent and primary on background: 3:1), and an
  auto-adjust routine that steps brightness down in small increments and reports every change.
- `export.py`: markdown table, CSS variables, Tailwind config, design-tokens JSON, Figma variables
  JSON, HTML preview showing strict and accessible variants side by side.

## Acceptance criteria

- Hue 210 gives primary (210, 55, 89), text (210, 89, 55), background (210, 5, 100), accent hue 354.
- Hue 300 gives accent hue 84.
- Hex to hue to hex round trip stays within 1 unit per channel.
- Black on white is 21:1.
- CSS parses, JSON is valid, the Tailwind config is valid JavaScript.
- The strict output is never altered by the adjust step.
- The skill description triggers on palette/brand-color requests and not on unrelated design work.

## Delivery

- Git: `master` renamed to `main`; `staging` created; work on `feat/fibonacci-color-palette`,
  merged to `staging` by PR, then `staging` to `main` by PR with human approval.
- CI (GitHub Actions): ruff, black, mypy, pytest on pull requests and on pushes to `staging`.
- Docs updated in the same PR: README, architecture notes, ADR, code tree.
- Build order: palette, contrast, SKILL.md, export, preview, packaging.
