"""Fibonacci HSB palette engine.

Turns one hue into the four-color palette defined by the "Fibonacci HSB rule":

    Primary    (H,            55, 89)
    Text       (H,            89, 55)
    Background (H,             5, 100)
    Accent     ((H + 144)%360, 55, 89)

55, 89 and 144 are Fibonacci numbers. All math is deterministic (no LLM arithmetic), so the
same input always yields the same palette.

Example:
    >>> p = build_palette(210)
    >>> p["primary"].hex, p["accent"].h
    ('#66A5E3', 354.0)

CLI:
    python palette.py --hue 210
    python palette.py --hex "#3366cc"
    python palette.py --mood "calm fintech"
"""

from __future__ import annotations

import argparse
import colorsys
import json
import random
import re
from dataclasses import asdict, dataclass

# --- Rule constants (kept together so the assumptions are easy to change) -------------------
PRIMARY_SATURATION = 55.0
PRIMARY_BRIGHTNESS = 89.0
TEXT_SATURATION = 89.0  # primary with saturation and brightness flipped
TEXT_BRIGHTNESS = 55.0
BACKGROUND_SATURATION = 5.0
BACKGROUND_BRIGHTNESS = 100.0
ACCENT_OFFSET = 144.0  # next Fibonacci number; 89 and 233 are alternates (v2)
# Dark theme (Fibonacci numbers again): dark tinted background, light text.
DARK_BACKGROUND_SATURATION = 21.0
DARK_BACKGROUND_BRIGHTNESS = 13.0
DARK_TEXT_SATURATION = 5.0
DARK_TEXT_BRIGHTNESS = 100.0

ROLES = ("primary", "text", "background", "accent")

# Mood word -> hue. Order matters: the first keyword found in the input wins.
MOOD_HUES: dict[str, int] = {
    "fintech": 215,
    "finance": 215,
    "bank": 215,
    "trust": 215,
    "calm": 210,
    "corporate": 220,
    "tech": 200,
    "ocean": 195,
    "health": 150,
    "nature": 135,
    "eco": 135,
    "growth": 130,
    "fresh": 160,
    "playful": 30,
    "energy": 25,
    "warm": 40,
    "sunny": 48,
    "luxury": 275,
    "premium": 275,
    "creative": 300,
    "romantic": 330,
    "bold": 355,
    "passion": 355,
}


@dataclass(frozen=True)
class Color:
    """One palette color in every representation we need.

    h is 0-360, s and b are 0-100 (HSB/HSV). rgb is 0-255 ints. hsl is (h, s%, l%).
    """

    role: str
    h: float
    s: float
    b: float
    rgb: tuple[int, int, int]
    hex: str
    hsl: tuple[float, float, float]


# --- Conversions ---------------------------------------------------------------------------
def hsb_to_rgb(h: float, s: float, b: float) -> tuple[int, int, int]:
    """Convert HSB (0-360, 0-100, 0-100) to 8-bit RGB, rounding to the nearest integer."""
    r, g, bl = colorsys.hsv_to_rgb((h % 360) / 360, s / 100, b / 100)
    return round(r * 255), round(g * 255), round(bl * 255)


def rgb_to_hsb(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert 8-bit RGB to HSB (0-360, 0-100, 0-100)."""
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return h * 360, s * 100, v * 100


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    """Format an RGB triple as an uppercase ``#RRGGBB`` string."""
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """Parse ``#RGB`` or ``#RRGGBB`` (the ``#`` is optional) into an RGB triple.

    Raises:
        ValueError: if the text is not a valid hex color.
    """
    text = value.strip().lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{3}", text):
        text = "".join(ch * 2 for ch in text)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", text):
        raise ValueError(f"not a hex color: {value!r}")
    return int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16)


def rgb_to_hsl(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    """Convert RGB to HSL as (0-360, 0-100, 0-100)."""
    h, lightness, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return h * 360, s * 100, lightness * 100


def hex_to_hue(value: str) -> float:
    """Return the HSB hue (0-360) of a hex color."""
    return rgb_to_hsb(*hex_to_rgb(value))[0]


def make_color(role: str, h: float, s: float, b: float) -> Color:
    """Build a ``Color`` from HSB values, filling in RGB, hex and HSL."""
    h = h % 360
    rgb = hsb_to_rgb(h, s, b)
    return Color(role, h, s, b, rgb, rgb_to_hex(rgb), rgb_to_hsl(rgb))


# --- Palette -------------------------------------------------------------------------------
def build_palette(hue: float, accent_offset: float = ACCENT_OFFSET) -> dict[str, Color]:
    """Apply the strict Fibonacci HSB rule to ``hue`` and return the four colors by role.

    Args:
        hue: base hue in degrees; any real number (it is wrapped into 0-360).
        accent_offset: degrees added to the hue for the accent (default 144).
    """
    h = float(hue) % 360
    return {
        "primary": make_color("primary", h, PRIMARY_SATURATION, PRIMARY_BRIGHTNESS),
        "text": make_color("text", h, TEXT_SATURATION, TEXT_BRIGHTNESS),
        "background": make_color("background", h, BACKGROUND_SATURATION, BACKGROUND_BRIGHTNESS),
        "accent": make_color("accent", h + accent_offset, PRIMARY_SATURATION, PRIMARY_BRIGHTNESS),
    }


def build_dark_palette(hue: float, accent_offset: float = ACCENT_OFFSET) -> dict[str, Color]:
    """Dark-theme counterpart of ``build_palette`` (same hue, same Fibonacci numbers).

    - background: (H, 21, 13), a dark tint of the brand hue.
    - text: (H, 5, 100), the light theme's background recipe reused as the text color.
    - primary and accent: unchanged from the light theme. They are bright, so they stand out on
      the dark background; the label on a primary button is the dark background color.
    """
    light = build_palette(hue, accent_offset)
    h = float(hue) % 360
    return {
        "primary": light["primary"],
        "text": make_color("text", h, DARK_TEXT_SATURATION, DARK_TEXT_BRIGHTNESS),
        "background": make_color(
            "background", h, DARK_BACKGROUND_SATURATION, DARK_BACKGROUND_BRIGHTNESS
        ),
        "accent": light["accent"],
    }


def mood_to_hue(mood: str, seed: int | None = None) -> int:
    """Map a mood phrase to a hue using ``MOOD_HUES``.

    "surprise me" (or an unknown mood) returns a random hue; pass ``seed`` for repeatability.
    """
    words = re.findall(r"[a-z]+", mood.lower())
    for word in words:
        if word in MOOD_HUES:
            return MOOD_HUES[word]
    return random.Random(seed).randrange(360)


def resolve_hue(
    hue: float | None = None,
    hex_color: str | None = None,
    mood: str | None = None,
    seed: int | None = None,
) -> float:
    """Pick the base hue from whichever input was given (hue, then hex, then mood)."""
    if hue is not None:
        return float(hue) % 360
    if hex_color is not None:
        return hex_to_hue(hex_color)
    if mood is not None:
        return float(mood_to_hue(mood, seed))
    raise ValueError("give one of: hue, hex_color, mood")


def palette_to_dict(palette: dict[str, Color]) -> dict[str, dict[str, object]]:
    """Convert a palette to plain dicts (JSON-friendly)."""
    return {role: asdict(color) for role, color in palette.items()}


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point: print the strict palette as JSON."""
    parser = argparse.ArgumentParser(description="Fibonacci HSB palette")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--hue", type=float)
    group.add_argument("--hex", dest="hex_color")
    group.add_argument("--mood")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args(argv)
    hue = resolve_hue(args.hue, args.hex_color, args.mood, args.seed)
    print(json.dumps({"hue": hue, "palette": palette_to_dict(build_palette(hue))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
