"""Tests for exporters: every output must be well-formed."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from export import to_css, to_tailwind, to_tokens, write_all
from palette import build_palette


def test_css_parses() -> None:
    css = to_css(build_palette(210))
    assert css.startswith(":root {") and css.rstrip().endswith("}")
    assert len(re.findall(r"--color-\w+: #[0-9A-F]{6};", css)) == 4


def test_tokens_json_valid() -> None:
    data = json.loads(to_tokens(build_palette(210)))
    assert set(data["color"]) == {"primary", "text", "background", "accent"}


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_tailwind_is_valid_js(tmp_path: Path) -> None:
    cfg = tmp_path / "tailwind.config.js"
    cfg.write_text(to_tailwind(build_palette(210)), encoding="utf-8")
    out = subprocess.run(
        ["node", "-e", f"console.log(JSON.stringify(require({json.dumps(str(cfg))})))"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(out.stdout)["theme"]["extend"]["colors"]["primary"].startswith("#")


def test_write_all_snake_case_files(tmp_path: Path) -> None:
    paths = write_all(210, tmp_path)
    assert len(paths) == 11
    assert all(re.fullmatch(r"[a-z0-9_.]+", p.name) for p in paths)
    for p in paths:
        if p.suffix == ".json":
            json.loads(p.read_text(encoding="utf-8"))
    html_text = (tmp_path / "fibonacci_palette_preview.html").read_text(encoding="utf-8")
    assert "{{" not in html_text and "Strict" in html_text and "Accessible" in html_text
