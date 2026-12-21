"""Tests for tools/validate_guided_3d_explainer.py.

Why: the validator is what keeps the reference files honest (counts, links, hosts, secrets), so
it must itself be checked. The tests run offline and only touch files inside the skill folder.
"""

import validate_guided_3d_explainer as validate


def test_offline_validation_passes() -> None:
    """The shipped skill files must pass every offline check."""
    validate.problems.clear()
    skill_md = (validate.SKILL_DIR / "SKILL.md").read_text(encoding="utf8")
    validate.frontmatter_checks(skill_md)
    validate.link_checks(skill_md)
    validate.lean_checks()
    validate.url_checks()
    validate.count_checks()
    validate.secret_checks()
    assert validate.problems == []


def test_check_records_failures() -> None:
    """A failing check must be recorded so main() returns a non-zero exit code."""
    validate.problems.clear()
    validate.check(False, "deliberate failure")
    assert validate.problems == ["deliberate failure"]
    validate.problems.clear()
