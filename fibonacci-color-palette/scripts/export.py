"""Export a Fibonacci palette (strict + accessible) to common formats and an HTML preview.

Writes snake_case files into ``--out-dir``:

    fibonacci_palette_<variant>.md            hex / RGB / HSL table
    fibonacci_palette_<variant>.css           CSS custom properties
    fibonacci_palette_<variant>_tailwind.js   Tailwind ``theme.extend.colors`` config
    fibonacci_palette_<variant>_tokens.json   design tokens (W3C draft ``$value``/``$type``)
    fibonacci_palette_<variant>_figma.json    Figma variables (import via plugin or connector)
    fibonacci_palette_preview.html            strict vs accessible, side by side

<variant> is ``strict`` or ``accessible``.

Example:
    python export.py --hue 210 --out-dir palette_out
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

from contrast import PairResult, check_palette, make_accessible
from palette import ROLES, Color, build_palette, resolve_hue

TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "assets" / "preview_template.html"

ROLE_NOTES = {
    "primary": "Brand color: buttons, links, key surfaces.",
    "text": "Primary with saturation and brightness flipped: body copy and headings.",
    "background": "Same hue, almost white: page and card backgrounds.",
    "accent": "Primary rotated 144 degrees: highlights, badges, secondary actions.",
}


def to_markdown(palette: dict[str, Color]) -> str:
    """Markdown table of every color in hex, RGB, HSL and HSB."""
    rows = ["| Role | Hex | RGB | HSL | HSB |", "|---|---|---|---|---|"]
    for role in ROLES:
        c = palette[role]
        rows.append(
            f"| {role} | {c.hex} | {c.rgb[0]}, {c.rgb[1]}, {c.rgb[2]} "
            f"| {c.hsl[0]:.0f}, {c.hsl[1]:.0f}%, {c.hsl[2]:.0f}% "
            f"| {c.h:.0f}, {c.s:.0f}, {c.b:.0f} |"
        )
    return "\n".join(rows) + "\n"


def to_css(palette: dict[str, Color]) -> str:
    """CSS custom properties on ``:root``."""
    lines = [f"  --color-{role}: {palette[role].hex};" for role in ROLES]
    return ":root {\n" + "\n".join(lines) + "\n}\n"


def to_tailwind(palette: dict[str, Color]) -> str:
    """A Tailwind config file (CommonJS) extending ``theme.colors``."""
    colors = ",\n".join(f"        {role}: '{palette[role].hex}'" for role in ROLES)
    return (
        "/** @type {import('tailwindcss').Config} */\n"
        "module.exports = {\n  theme: {\n    extend: {\n      colors: {\n"
        f"{colors}\n      }},\n    }},\n  }},\n}};\n"
    )


def to_tokens(palette: dict[str, Color]) -> str:
    """Design-tokens JSON (W3C community draft format)."""
    tokens = {
        "color": {
            role: {"$type": "color", "$value": palette[role].hex, "$description": ROLE_NOTES[role]}
            for role in ROLES
        }
    }
    return json.dumps(tokens, indent=2) + "\n"


def to_figma(palette: dict[str, Color]) -> str:
    """Figma variables JSON: one COLOR variable per role with 0-1 RGB values."""
    variables = [
        {
            "name": f"fibonacci/{role}",
            "resolvedType": "COLOR",
            "value": {k: round(v / 255, 4) for k, v in zip("rgb", palette[role].rgb, strict=True)},
            "hex": palette[role].hex,
        }
        for role in ROLES
    ]
    return json.dumps({"collection": "fibonacci_palette", "variables": variables}, indent=2) + "\n"


def _label_role(role: str) -> str:
    """Role whose color is used for a swatch's label (text, or background on the text swatch)."""
    return "background" if role == "text" else "text"


def _swatches_html(palette: dict[str, Color], results: list[PairResult]) -> str:
    """HTML block for one variant: swatches, sample UI and the contrast table."""
    p = {r: palette[r].hex for r in ROLES}
    swatches = "".join(
        f'<div class="sw" style="background:{p[r]};color:{p[_label_role(r)]}">'
        f"<b>{r}</b><span>{p[r]}</span></div>"
        for r in ROLES
    )
    sample = (
        f'<div class="sample" style="background:{p["background"]};color:{p["text"]}">'
        f"<h3>Heading text</h3><p>Body copy on the background color.</p>"
        f'<button style="background:{p["primary"]};color:{p["text"]}">Primary button</button> '
        f'<span class="badge" style="background:{p["accent"]};color:{p["text"]}">Accent</span>'
        f"</div>"
    )
    rows = "".join(
        f"<tr><td>{html.escape(r.pair)}</td><td>{r.ratio}:1</td><td>{r.required}:1</td>"
        f'<td class="{"ok" if r.passed else "bad"}">{"pass" if r.passed else "FAIL"}</td></tr>'
        for r in results
    )
    return (
        f'<div class="swatches">{swatches}</div>{sample}'
        f"<table><tr><th>Pair</th><th>Ratio</th><th>Needs</th><th></th></tr>{rows}</table>"
    )


def to_preview(
    strict: dict[str, Color], accessible: dict[str, Color], changes: list[str], hue: float
) -> str:
    """Fill the preview template with both variants."""
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    notes = "".join(f"<li><b>{r}</b>: {ROLE_NOTES[r]}</li>" for r in ROLES)
    changelog = (
        "".join(f"<li>{html.escape(c)}</li>" for c in changes) or "<li>No changes needed.</li>"
    )
    return (
        template.replace("{{hue}}", f"{hue:.0f}")
        .replace("{{strict}}", _swatches_html(strict, check_palette(strict)))
        .replace("{{accessible}}", _swatches_html(accessible, check_palette(accessible)))
        .replace("{{roles}}", notes)
        .replace("{{changes}}", changelog)
    )


def write_all(hue: float, out_dir: Path) -> list[Path]:
    """Generate every export for ``hue`` into ``out_dir`` and return the written paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    strict = build_palette(hue)
    accessible, changes = make_accessible(strict)
    written: list[Path] = []
    for variant, pal in (("strict", strict), ("accessible", accessible)):
        base = f"fibonacci_palette_{variant}"
        files = {
            f"{base}.md": to_markdown(pal),
            f"{base}.css": to_css(pal),
            f"{base}_tailwind.js": to_tailwind(pal),
            f"{base}_tokens.json": to_tokens(pal),
            f"{base}_figma.json": to_figma(pal),
        }
        for name, content in files.items():
            path = out_dir / name
            path.write_text(content, encoding="utf-8")
            written.append(path)
    preview = out_dir / "fibonacci_palette_preview.html"
    preview.write_text(to_preview(strict, accessible, changes, hue), encoding="utf-8")
    written.append(preview)
    return written


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description="Export a Fibonacci palette")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--hue", type=float)
    group.add_argument("--hex", dest="hex_color")
    group.add_argument("--mood")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--out-dir", type=Path, default=Path("palette_out"))
    args = parser.parse_args(argv)
    hue = resolve_hue(args.hue, args.hex_color, args.mood, args.seed)
    for path in write_all(hue, args.out_dir):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
