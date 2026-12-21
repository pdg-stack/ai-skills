"""Tests for WCAG contrast and the accessible adjuster."""

import pytest
from contrast import check_palette, contrast_ratio, make_accessible, relative_luminance
from palette import build_palette


def test_black_on_white_is_21() -> None:
    assert contrast_ratio((0, 0, 0), (255, 255, 255)) == pytest.approx(21.0)


def test_same_color_is_1() -> None:
    assert contrast_ratio((10, 20, 30), (10, 20, 30)) == pytest.approx(1.0)


def test_known_reference_pair() -> None:
    # #767676 on white is the classic 4.54:1 AA boundary pair.
    assert contrast_ratio((0x76, 0x76, 0x76), (255, 255, 255)) == pytest.approx(4.54, abs=0.01)


def test_luminance_extremes() -> None:
    assert relative_luminance((0, 0, 0)) == 0
    assert relative_luminance((255, 255, 255)) == pytest.approx(1.0)


def test_strict_palette_can_fail() -> None:
    # The rule ignores contrast: primary on the near-white background fails 3:1 at hue 210.
    results = {r.pair: r for r in check_palette(build_palette(210))}
    assert not results["primary_on_background"].passed


@pytest.mark.parametrize("hue", [0, 60, 120, 210, 300, 350])
def test_accessible_variant_passes_and_strict_untouched(hue: int) -> None:
    strict = build_palette(hue)
    snapshot = {k: v.hex for k, v in strict.items()}
    fixed, changes = make_accessible(strict)
    assert all(r.passed for r in check_palette(fixed)), changes
    assert {k: v.hex for k, v in strict.items()} == snapshot
    # hue and saturation are preserved
    assert all(fixed[k].h == strict[k].h and fixed[k].s == strict[k].s for k in strict)


def test_text_scores_black_and_white() -> None:
    from contrast import text_scores

    rows = {r["role"]: r for r in text_scores(build_palette(210))}
    assert rows["background"]["best"] == "black"
    assert rows["text"]["best"] == "white"
    assert rows["background"]["black"] > 15


@pytest.mark.parametrize("hue", [0, 46, 60, 120, 180, 240, 300])
def test_dark_theme_accessible_passes(hue: int) -> None:
    from palette import build_dark_palette

    strict = build_dark_palette(hue)
    fixed, changes = make_accessible(strict, "dark")
    assert all(r.passed for r in check_palette(fixed, "dark")), changes
    assert fixed["background"].hex == strict["background"].hex
