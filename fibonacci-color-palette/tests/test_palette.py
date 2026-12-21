"""Tests for the Fibonacci palette engine."""

import pytest
from palette import (
    build_palette,
    hex_to_rgb,
    hsb_to_rgb,
    mood_to_hue,
    resolve_hue,
    rgb_to_hex,
    rgb_to_hsb,
)


def test_hue_210_matches_rule() -> None:
    p = build_palette(210)
    assert (p["primary"].h, p["primary"].s, p["primary"].b) == (210, 55, 89)
    assert (p["text"].h, p["text"].s, p["text"].b) == (210, 89, 55)
    assert (p["background"].h, p["background"].s, p["background"].b) == (210, 5, 100)
    assert p["accent"].h == 354


def test_accent_wraps_around() -> None:
    assert build_palette(300)["accent"].h == 84


def test_hue_is_wrapped() -> None:
    assert build_palette(570)["primary"].h == 210


def test_known_hsb_to_rgb() -> None:
    assert hsb_to_rgb(0, 100, 100) == (255, 0, 0)
    assert hsb_to_rgb(120, 100, 100) == (0, 255, 0)
    assert hsb_to_rgb(0, 0, 100) == (255, 255, 255)


@pytest.mark.parametrize("hex_color", ["#3366CC", "#FF8800", "#123456", "#FFFFFF", "#000000"])
def test_hex_round_trip(hex_color: str) -> None:
    h, s, b = rgb_to_hsb(*hex_to_rgb(hex_color))
    back = hsb_to_rgb(h, s, b)
    assert all(abs(x - y) <= 1 for x, y in zip(back, hex_to_rgb(hex_color), strict=True))
    assert rgb_to_hex(back) == hex_color


def test_short_hex_and_errors() -> None:
    assert hex_to_rgb("#fff") == (255, 255, 255)
    with pytest.raises(ValueError):
        hex_to_rgb("#12345")


def test_mood_lookup_and_random_seed() -> None:
    assert mood_to_hue("calm fintech") == 210  # first matching word wins
    assert mood_to_hue("fintech") == 215
    assert mood_to_hue("surprise me", seed=1) == mood_to_hue("surprise me", seed=1)


def test_resolve_hue_requires_input() -> None:
    with pytest.raises(ValueError):
        resolve_hue()
    assert resolve_hue(hex_color="#FF0000") == 0


def test_dark_palette_uses_fibonacci_numbers() -> None:
    from palette import build_dark_palette

    p = build_dark_palette(210)
    assert (p["background"].h, p["background"].s, p["background"].b) == (210, 21, 13)
    assert (p["text"].s, p["text"].b) == (5, 100)
    assert p["primary"] == build_palette(210)["primary"]
    assert p["accent"].h == 354
