# Fibonacci Color Palette

An Agent Skill that turns one hue, a brand hex or a mood word into a four-color UI palette
(primary, text, background, accent) using the "Fibonacci HSB rule", checks WCAG contrast, and
opens an interactive report you can copy from and export (PNG, JPG, PDF, HTML).

```sh
npx skills add pdg-stack/ai-skills/fibonacci-color-palette
```

Then ask your agent: "make me a color palette for #3366CC" or "Fibonacci palette for a calm fintech app".

| Role | Hue | Saturation | Brightness |
|---|---|---|---|
| Primary | H | 55 | 89 |
| Text | H | 89 | 55 |
| Background | H | 5 | 100 |
| Accent | H + 144 | 55 | 89 |

The strict rule ignores contrast, so the report also offers an accessible variant that only
lowers (or, in dark mode, raises) brightness as far as WCAG AA needs.

- How the agent uses it: [SKILL.md](SKILL.md)
- Needs only Python 3.12+ (standard library, no packages).
- MIT licensed: free to use, copy, modify and share. Please keep the attribution.
- Star or browse more skills: <https://github.com/pdg-stack/ai-skills>
