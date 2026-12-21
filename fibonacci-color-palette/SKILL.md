---
name: fibonacci-color-palette
description: Generate a four-color UI palette (primary, text, background, accent) from the Fibonacci HSB rule, check WCAG contrast, offer a minimally adjusted accessible variant, and export to CSS variables, Tailwind, design tokens JSON, Figma variables, plus an HTML preview. Use when the user asks to "make me a color palette", "pick brand colors", "Fibonacci palette", "colors for my landing page", gives a hue, mood ("calm fintech") or brand hex and wants matching text, background and accent colors, or asks for CSS/Tailwind/token color exports. Not for typography, spacing, or extracting colors from images.
license: MIT
---

# Fibonacci color palette

Builds a four-color palette from one hue using the "Fibonacci HSB rule", validates WCAG 2.x
contrast, and exports it. **Always run the scripts; never compute colors or contrast yourself.**

## The strict rule

Fibonacci numbers: 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144.

| Role | Hue | Saturation | Brightness |
|---|---|---|---|
| Primary | H (0-360) | 55 | 89 |
| Text | H | 89 | 55 |
| Background | H | 5 | 100 |
| Accent | (H + 144) mod 360 | 55 | 89 |

Assumptions (the source is ambiguous): text and background keep the primary's hue; accent keeps the
primary's saturation and brightness. Known gap: the rule ignores contrast, so the strict palette
often fails WCAG (for example primary on background at hue 210 is 2.45:1). Say so when it happens.

## Workflow

1. **Resolve one hue.** Use the user's hue, or a brand hex (its hue is used; saturation and
   brightness are replaced by the rule), or a mood word (see `references/mood_to_hue.md`). If the
   input is ambiguous, ask one short question; for "surprise me" pass a mood the script treats as
   unknown, optionally with `--seed`.
2. **Generate and export** (needs only Python 3.12+, no packages). Run from the skill folder:

   ```sh
   python scripts/export.py --hue 210
   python scripts/export.py --hex "#3366cc"
   python scripts/export.py --mood "calm fintech"
   ```

   Files go to a temp folder by default (never create folders in the user's project unless they
   ask; then pass `--out-dir`). The script opens the preview in the user's default browser and prints its `file://` link as the last line (use `--no-open` to skip opening). This
   writes strict and accessible variants in every format plus `fibonacci_palette_preview.html`. For a quick look, `python scripts/palette.py --hue 210` prints
   the palette as JSON and `python scripts/contrast.py --hue 210` prints both contrast tables.
3. **Reply with the link, not the data.** The preview page already shows every color, contrast
   score and variant, so your reply is a clickable markdown link to it, e.g.
   `[Open the palette](file:///C:/Users/me/AppData/Local/Temp/fibonacci_palette_46/fibonacci_palette_preview.html)`,
   plus at most one short line (say it was opened in their browser). Do not paste hex tables,
   contrast tables or role explanations unless the user asks. Never alter the strict palette
   silently; the page labels strict vs accessible.
4. **About the page.** One self-contained interactive file titled "Fibonacci Color Palette", with
   three tabs: **Palette** (copyable pills, "Copy CSS variables", what each color means),
   **Contrast** (AA/AAA table, light vs dark and strict vs accessible comparison, black-and-white
   text scores) and **Mock apps** (clickable desktop dashboard, mobile app and article page).
   A short sticky strip under the tabs keeps the palette visible on the other tabs. Strict is the
   default variant; the theme is a sun/moon toggle. Every section has an export icon and the
   header exports the full report (whatever tab is open) as PNG, JPG, HTML or a multi-page PDF.
   PDFs are built inside the page, so they also work where printing is blocked.
5. **Explain** the roles only if asked (see the table above and `references/fibonacci_rule.md`).
6. **Figma (optional).** If a Figma connector is available and the user wants variables, use the
   `*_figma.json` file as the source of values; otherwise leave the JSON for manual import.

## Contrast pairs checked

| Pair | Needs |
|---|---|
| text on background | 4.5:1 |
| text on primary | 4.5:1 |
| accent on background | 3:1 |
| primary on background | 3:1 |

See `references/accessibility_notes.md` for how the adjuster works and its limits.

## Out of scope (v1)

Typography, spacing, image-based extraction. Neutrals, semantic colors (success/warning/error) and
alternate accent offsets (89, 233 degrees) are planned for v2; say so if asked.

## Dark theme

Same hue and Fibonacci numbers: background (H, 21, 13), text (H, 5, 100), primary and accent
unchanged. The label on a primary button is the dark background color. Dark checks the same four
pairs; its accessible variant raises brightness instead of lowering it. See
`references/fibonacci_rule.md`.

## Files

- `scripts/palette.py`: rule, conversions, mood lookup.
- `scripts/contrast.py`: WCAG ratios, pass/fail table, accessible adjuster.
- `scripts/export.py`: markdown, CSS, Tailwind, tokens, Figma, preview.
- `references/`: mood table, rule background, accessibility notes.
- `assets/preview_template.html`: preview markup.
