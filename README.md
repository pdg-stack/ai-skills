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

## License

MIT — see [LICENSE](./LICENSE).
