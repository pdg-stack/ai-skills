"""Small safety net for the fibonacci-color-palette skill (run with: uv run pytest)."""

import json
import re
from pathlib import Path

import pytest
from contrast import check_palette, contrast_ratio, make_accessible
from export import to_css, to_preview, to_tokens, write_all
from palette import build_dark_palette, build_palette, hex_to_rgb, hsb_to_rgb, rgb_to_hsb


def test_rule_and_accent_wraparound() -> None:
    p = build_palette(210)
    assert [(c.h, c.s, c.b) for c in (p["primary"], p["text"], p["background"])] == [
        (210, 55, 89),
        (210, 89, 55),
        (210, 5, 100),
    ]
    assert p["accent"].h == 354
    assert build_palette(300)["accent"].h == 84


@pytest.mark.parametrize("hex_color", ["#3366CC", "#FF8800", "#E866E8"])
def test_hex_round_trip(hex_color: str) -> None:
    back = hsb_to_rgb(*rgb_to_hsb(*hex_to_rgb(hex_color)))
    assert all(abs(a - b) <= 1 for a, b in zip(back, hex_to_rgb(hex_color), strict=True))


def test_black_on_white_is_21() -> None:
    assert contrast_ratio((0, 0, 0), (255, 255, 255)) == pytest.approx(21.0)


@pytest.mark.parametrize("hue", [0, 46, 120, 210, 300])
def test_accessible_variants_pass_and_strict_is_untouched(hue: int) -> None:
    for theme, build in (("light", build_palette), ("dark", build_dark_palette)):
        strict = build(hue)
        before = {k: v.hex for k, v in strict.items()}
        fixed, _ = make_accessible(strict, theme)
        assert all(r.passed for r in check_palette(fixed, theme))
        assert {k: v.hex for k, v in strict.items()} == before


def test_exports_are_well_formed(tmp_path: Path) -> None:
    pal = build_palette(210)
    assert len(re.findall(r"--color-\w+: #[0-9A-F]{6};", to_css(pal))) == 4
    assert set(json.loads(to_tokens(pal))["color"]) == {"primary", "text", "background", "accent"}
    paths = write_all(300, tmp_path, "test")
    assert all(re.fullmatch(r"[a-z0-9_.]+", p.name) for p in paths)
    page = (tmp_path / "fibonacci_palette_preview.html").read_text(encoding="utf-8")
    assert "<title>Fibonacci Color Palette</title>" in page and "{{" not in page
    assert page.count("</script>") == 1
    assert "</script>" not in to_preview(300, 'x"</script>').split("const DATA")[1].split(";\n")[0]
