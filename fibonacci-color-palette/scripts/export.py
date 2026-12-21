"""Export a Fibonacci palette (strict + accessible) to common formats and an HTML preview.

Writes snake_case files into ``--out-dir``:

    fibonacci_palette_<variant>.md            hex / RGB / HSL table
    fibonacci_palette_<variant>.css           CSS custom properties
    fibonacci_palette_<variant>_tailwind.js   Tailwind ``theme.extend.colors`` config
    fibonacci_palette_<variant>_tokens.json   design tokens (W3C draft ``$value``/``$type``)
    fibonacci_palette_<variant>_figma.json    Figma variables (import via plugin or connector)
    fibonacci_palette_preview.html            interactive page: pills, contrast, mock dashboard,
                                              light/dark x strict/accessible

<variant> is ``strict`` or ``accessible``.

Example:
    python export.py --hue 210      # prints a file:// link to the preview (files go to a temp dir)
"""

from __future__ import annotations

import argparse
import json
import tempfile
import webbrowser
from dataclasses import asdict
from pathlib import Path

from contrast import check_palette, make_accessible, text_scores
from palette import ROLES, Color, build_dark_palette, build_palette, resolve_hue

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


def to_css(palette: dict[str, Color], dark: dict[str, Color] | None = None) -> str:
    """CSS custom properties on ``:root`` (light), plus ``[data-theme="dark"]`` if given."""

    def block(selector: str, pal: dict[str, Color]) -> str:
        lines = [f"  --color-{role}: {pal[role].hex};" for role in ROLES]
        return selector + " {\n" + "\n".join(lines) + "\n}\n"

    css = block(":root", palette)
    return css if dark is None else css + "\n" + block('[data-theme="dark"]', dark)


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


def _color_data(color: Color) -> dict[str, object]:
    """One color in every format the preview offers for copying."""
    return {
        "hex": color.hex,
        "rgb": list(color.rgb),
        "hsl": [round(v) for v in color.hsl],
        "hsb": [round(color.h), round(color.s), round(color.b)],
    }


def _variant_data(palette: dict[str, Color], theme: str, changes: list[str]) -> dict[str, object]:
    """Everything the preview needs for one theme + variant: colors, pairs, text scores."""
    pairs = []
    for r in check_palette(palette, theme):
        row = asdict(r)
        row["aaa"] = r.ratio >= 7.0
        row["aa_large"] = r.ratio >= 3.0
        pairs.append(row)
    return {
        "colors": {role: _color_data(palette[role]) for role in ROLES},
        "pairs": pairs,
        "scores": text_scores(palette),
        "changes": changes,
    }


def build_data(hue: float, source: str) -> dict[str, object]:
    """All four palettes (light/dark x strict/accessible) as JSON-ready data for the preview."""
    themes: dict[str, object] = {}
    for theme, builder in (("light", build_palette), ("dark", build_dark_palette)):
        strict = builder(hue)
        accessible, changes = make_accessible(strict, theme)
        themes[theme] = {
            "strict": _variant_data(strict, theme, []),
            "accessible": _variant_data(accessible, theme, changes),
        }
    return {"hue": round(hue), "source": source, "themes": themes}


def to_preview(hue: float, source: str) -> str:
    """Fill the single-file interactive preview template with the palette data."""
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    # "</" is escaped so the JSON can never close the surrounding <script> tag.
    data = json.dumps(build_data(hue, source)).replace("</", "<\\/")
    return template.replace("{{hue}}", f"{hue:.0f}").replace("{{data}}", data)


def write_all(hue: float, out_dir: Path, source: str = "") -> list[Path]:
    """Generate every export for ``hue`` into ``out_dir`` and return the written paths.

    ``source`` is a human-readable description of the input (shown in the preview).
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    strict = build_palette(hue)
    dark_strict = build_dark_palette(hue)
    accessible, _ = make_accessible(strict, "light")
    dark_accessible, _ = make_accessible(dark_strict, "dark")
    written: list[Path] = []
    for variant, pal, dark in (
        ("strict", strict, dark_strict),
        ("accessible", accessible, dark_accessible),
    ):
        base = f"fibonacci_palette_{variant}"
        files = {
            f"{base}.md": to_markdown(pal),
            f"{base}.css": to_css(pal, dark),
            f"{base}_tailwind.js": to_tailwind(pal),
            f"{base}_tokens.json": to_tokens(pal),
            f"{base}_figma.json": to_figma(pal),
        }
        for name, content in files.items():
            path = out_dir / name
            path.write_text(content, encoding="utf-8")
            written.append(path)
    preview = out_dir / "fibonacci_palette_preview.html"
    preview.write_text(to_preview(hue, source or f"hue {hue:.0f}"), encoding="utf-8")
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
    parser.add_argument(
        "--no-open", action="store_true", help="do not open the preview in the default browser"
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="where to write files (default: a temp folder, so no project folder is cluttered)",
    )
    args = parser.parse_args(argv)
    hue = resolve_hue(args.hue, args.hex_color, args.mood, args.seed)
    if args.hex_color:
        source = f"brand color {args.hex_color}"
    elif args.mood:
        source = f'mood "{args.mood}"'
    else:
        source = f"hue {hue:.0f}"
    out_dir = args.out_dir or Path(tempfile.gettempdir()) / f"fibonacci_palette_{hue:.0f}"
    write_all(hue, out_dir, source)
    # A file:// link the user can click to open the interactive preview in a browser.
    url = (out_dir / "fibonacci_palette_preview.html").resolve().as_uri()
    print(url)
    if not args.no_open:
        webbrowser.open(url)  # open it straight away so the user does not have to click
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
