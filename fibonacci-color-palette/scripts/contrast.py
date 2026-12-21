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

from palette import Color, build_palette, make_color, resolve_hue

NORMAL_TEXT = 4.5  # WCAG AA, normal text
LARGE_OR_UI = 3.0  # WCAG AA, large text and UI components

# (label, foreground role, background role, required ratio)
PAIRS: tuple[tuple[str, str, str, float], ...] = (
    ("text_on_background", "text", "background", NORMAL_TEXT),
    ("text_on_primary", "text", "primary", NORMAL_TEXT),
    ("accent_on_background", "accent", "background", LARGE_OR_UI),
    ("primary_on_background", "primary", "background", LARGE_OR_UI),
)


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


def check_palette(palette: dict[str, Color]) -> list[PairResult]:
    """Return the pass/fail table for the four standard pairs."""
    results = []
    for label, fg, bg, required in PAIRS:
        ratio = contrast_ratio(palette[fg].rgb, palette[bg].rgb)
        results.append(PairResult(label, fg, bg, round(ratio, 2), required, ratio >= required))
    return results


def make_accessible(
    palette: dict[str, Color], step: float = 1.0
) -> tuple[dict[str, Color], list[str]]:
    """Return a copy of ``palette`` that passes every pair, plus a log of what changed.

    Only brightness is lowered, one ``step`` at a time, so hue and saturation (the rule's
    character) are kept. Order matters: primary and accent are fixed against the background
    first, then text is darkened against background and primary. Text only ever gets darker,
    so fixing it for one pair cannot break another.

    If a pair cannot pass even at brightness 0, a note says so.
    """
    fixed = dict(palette)
    changes: list[str] = []
    order = (
        "primary_on_background",
        "accent_on_background",
        "text_on_background",
        "text_on_primary",
    )
    pairs = {label: (fg, bg, req) for label, fg, bg, req in PAIRS}
    for label in order:
        fg, bg, required = pairs[label]
        color = fixed[fg]
        start = color.b
        while contrast_ratio(color.rgb, fixed[bg].rgb) < required and color.b > 0:
            color = make_color(fg, color.h, color.s, max(0.0, color.b - step))
        fixed[fg] = color
        if color.b != start:
            changes.append(f"{fg}: brightness {start:g} -> {color.b:g} to pass {label}")
        if contrast_ratio(color.rgb, fixed[bg].rgb) < required:
            changes.append(f"{label}: cannot reach {required}:1 by brightness alone")
    return fixed, changes


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point: print strict and accessible contrast tables as JSON."""
    parser = argparse.ArgumentParser(description="WCAG contrast for the Fibonacci palette")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--hue", type=float)
    group.add_argument("--hex", dest="hex_color")
    args = parser.parse_args(argv)
    strict = build_palette(resolve_hue(args.hue, args.hex_color))
    accessible, changes = make_accessible(strict)
    out = {
        "strict": [r.__dict__ for r in check_palette(strict)],
        "accessible": [r.__dict__ for r in check_palette(accessible)],
        "changes": changes,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
