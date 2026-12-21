"""WCAG 2.x contrast checks and a minimal "accessible variant" adjuster.

The strict Fibonacci rule ignores contrast, so this module measures it and, on request, nudges
colors just enough to pass. It never mutates the strict palette: ``make_accessible`` returns a
new palette plus a change log.

Example:
    >>> round(contrast_ratio((0, 0, 0), (255, 255, 255)), 1)
    21.0
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass

from palette import Color, build_dark_palette, build_palette, make_color, resolve_hue

NORMAL_TEXT = 4.5  # WCAG AA, normal text
LARGE_OR_UI = 3.0  # WCAG AA, large text and UI components

# (label, foreground role, background role, required ratio)
PAIRS: tuple[tuple[str, str, str, float], ...] = (
    ("text_on_background", "text", "background", NORMAL_TEXT),
    ("text_on_primary", "text", "primary", NORMAL_TEXT),
    ("accent_on_background", "accent", "background", LARGE_OR_UI),
    ("primary_on_background", "primary", "background", LARGE_OR_UI),
)

# Dark theme: the label on a primary button is the dark background color.
PAIRS_DARK: tuple[tuple[str, str, str, float], ...] = (
    ("text_on_background", "text", "background", NORMAL_TEXT),
    ("background_on_primary", "background", "primary", NORMAL_TEXT),
    ("accent_on_background", "accent", "background", LARGE_OR_UI),
    ("primary_on_background", "primary", "background", LARGE_OR_UI),
)
THEME_PAIRS = {"light": PAIRS, "dark": PAIRS_DARK}

# (pair to fix, role whose brightness moves, direction: -1 darker, +1 lighter), in this order.
ADJUST_PLAN: dict[str, tuple[tuple[str, str, int], ...]] = {
    "light": (
        ("primary_on_background", "primary", -1),
        ("accent_on_background", "accent", -1),
        ("text_on_background", "text", -1),
        ("text_on_primary", "text", -1),
    ),
    "dark": (
        ("text_on_background", "text", 1),
        ("primary_on_background", "primary", 1),
        ("accent_on_background", "accent", 1),
        ("background_on_primary", "primary", 1),
    ),
}


@dataclass(frozen=True)
class PairResult:
    """Contrast result for one foreground/background pair."""

    pair: str
    foreground: str
    background: str
    ratio: float
    required: float
    passed: bool


def _linear(channel: int) -> float:
    """sRGB 8-bit channel -> linear light (WCAG definition)."""
    c = channel / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    """WCAG relative luminance of an sRGB color (0 = black, 1 = white)."""
    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    """WCAG contrast ratio (1-21) between two colors, order-independent."""
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check_palette(palette: dict[str, Color], theme: str = "light") -> list[PairResult]:
    """Return the pass/fail table for the four standard pairs of ``theme`` (light or dark)."""
    results = []
    for label, fg, bg, required in THEME_PAIRS[theme]:
        ratio = contrast_ratio(palette[fg].rgb, palette[bg].rgb)
        results.append(PairResult(label, fg, bg, round(ratio, 2), required, ratio >= required))
    return results


def text_scores(palette: dict[str, Color]) -> list[dict[str, object]]:
    """Contrast of plain white and plain black text on each palette color.

    Returns one row per role with both ratios and which of the two reads better.
    """
    rows: list[dict[str, object]] = []
    for role, color in palette.items():
        white = contrast_ratio((255, 255, 255), color.rgb)
        black = contrast_ratio((0, 0, 0), color.rgb)
        rows.append(
            {
                "role": role,
                "hex": color.hex,
                "white": round(white, 2),
                "black": round(black, 2),
                "best": "white" if white >= black else "black",
            }
        )
    return rows


def make_accessible(
    palette: dict[str, Color], theme: str = "light", step: float = 1.0
) -> tuple[dict[str, Color], list[str]]:
    """Return a copy of ``palette`` that passes every pair, plus a log of what changed.

    Only brightness moves, one ``step`` at a time, so hue and saturation (the rule's character)
    are kept. Light theme: foreground colors get darker. Dark theme: they get lighter. The order
    in ``ADJUST_PLAN`` matters so that fixing one pair cannot break another.

    If a pair cannot pass even at the brightness limit, a note says so.
    """
    fixed = dict(palette)
    changes: list[str] = []
    pairs = {label: (fg, bg, req) for label, fg, bg, req in THEME_PAIRS[theme]}
    for label, role, direction in ADJUST_PLAN[theme]:
        fg, bg, required = pairs[label]
        start = fixed[role].b
        while contrast_ratio(fixed[fg].rgb, fixed[bg].rgb) < required:
            color = fixed[role]
            new_b = min(100.0, max(0.0, color.b + direction * step))
            if new_b == color.b:
                break
            fixed[role] = make_color(role, color.h, color.s, new_b)
        if fixed[role].b != start:
            changes.append(f"{role}: brightness {start:g} -> {fixed[role].b:g} to pass {label}")
        if contrast_ratio(fixed[fg].rgb, fixed[bg].rgb) < required:
            changes.append(f"{label}: cannot reach {required}:1 by brightness alone")
    return fixed, changes


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point: print strict and accessible contrast tables as JSON."""
    parser = argparse.ArgumentParser(description="WCAG contrast for the Fibonacci palette")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--hue", type=float)
    group.add_argument("--hex", dest="hex_color")
    args = parser.parse_args(argv)
    hue = resolve_hue(args.hue, args.hex_color)
    out: dict[str, object] = {}
    for theme, builder in (("light", build_palette), ("dark", build_dark_palette)):
        strict = builder(hue)
        accessible, changes = make_accessible(strict, theme)
        out[theme] = {
            "strict": [r.__dict__ for r in check_palette(strict, theme)],
            "accessible": [r.__dict__ for r in check_palette(accessible, theme)],
            "changes": changes,
        }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
