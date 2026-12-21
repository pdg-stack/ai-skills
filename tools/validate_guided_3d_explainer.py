"""Sanity checks for the guided-3d-explainer skill.

What it checks (offline unless --online is given):
  * SKILL.md frontmatter: name matches the folder, description is within the 1024 character limit.
  * Every relative link in SKILL.md points at a file that exists.
  * Every URL in references/ belongs to one of the four known sites (no stray or invented hosts).
  * Lesson counts match what was read from the sites: 40 system design, 86 algorithms,
    68 electronics.
  * No secrets or personal paths in any file.
With --online it also fetches the Electronics 101 sitemap and confirms every electronics slug
exists.

Side effects: none offline. --online makes one HTTPS GET to the Electronics 101 sitemap.
Usage:  uv run python tools/validate_guided_3d_explainer.py [--online]
Exit code is 0 when all checks pass, 1 otherwise.
"""

import re
import sys
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent / "guided-3d-explainer"
REFS = SKILL_DIR / "references"
HOSTS = {
    "designed-to-scale.vercel.app",
    "protocol-explorer-alpha.vercel.app",
    "byte-sized-algorithms.vercel.app",
    "electronics-101-six.vercel.app",
    "x.com",
}
SECRET_PATTERN = re.compile(
    r"AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|@gmail\.|C:\\Users|admin_2", re.I
)
problems: list[str] = []


def check(ok: bool, message: str) -> None:
    """Record a failure message when a check does not hold, and print the result."""
    print(("PASS  " if ok else "FAIL  ") + message)
    if not ok:
        problems.append(message)


def frontmatter_checks(skill_md: str) -> None:
    """Validate the name and description fields in SKILL.md."""
    match = re.match(r"---\n(.*?)\n---", skill_md, re.S)
    check(match is not None, "SKILL.md has frontmatter")
    if not match:
        return
    fields = dict(re.findall(r"^(\w+): (.*)$", match.group(1), re.M))
    check(
        fields.get("name") == SKILL_DIR.name,
        f"name '{fields.get('name')}' matches folder '{SKILL_DIR.name}'",
    )
    check(
        0 < len(fields.get("description", "")) <= 1024,
        f"description length {len(fields.get('description', ''))} <= 1024",
    )


def lean_checks() -> None:
    """The installed skill should carry only SKILL.md and references/, nothing else."""
    extra = sorted(p.name for p in SKILL_DIR.iterdir() if p.name not in {"SKILL.md", "references"})
    check(not extra, f"skill folder holds only SKILL.md and references/ (extra: {extra})")


def link_checks(skill_md: str) -> None:
    """Every relative markdown link in SKILL.md must resolve to a real file."""
    for target in re.findall(r"\]\(((?!http)[^)#]+)\)", skill_md):
        check((SKILL_DIR / target).exists(), f"link target exists: {target}")


def url_checks() -> None:
    """All URLs in the reference files must use a known host."""
    hosts: set[str] = set()
    for path in sorted(REFS.glob("*.md")):
        hosts.update(
            url.split("/")[2]
            for url in re.findall(r"https?://[^\s|)>]+", path.read_text(encoding="utf8"))
        )
    unknown = sorted(hosts - HOSTS)
    check(not unknown, f"all reference URLs use known hosts (unknown: {unknown})")


def count_checks() -> list[str]:
    """Compare lesson counts against the numbers read from the live sites.

    Returns the electronics slugs so the online check can reuse them.
    """
    system = set(
        re.findall(
            r"designed-to-scale\.vercel\.app/#/([a-z0-9-]+)/1",
            (REFS / "system_design.md").read_text(encoding="utf8"),
        )
    )
    check(len(system) == 40, f"system design lessons: {len(system)} (expected 40)")
    algo_text = (REFS / "algorithms.md").read_text(encoding="utf8")
    rows = re.findall(r"^\| \d\d [^|]+\| ([^|]+) \|$", algo_text, re.M)
    algo = [slug.strip() for row in rows for slug in row.split(",")]
    check(
        len(algo) == 86 and len(set(algo)) == 86,
        f"algorithm lessons: {len(algo)} unique {len(set(algo))} (expected 86)",
    )
    modules = "|".join(
        ["Basics", "Resistors", "LEDs and diodes", "Capacitors", "Switches"]
        + ["Transistors", "Sensors", "Op-amps", "555 timer", "Logic"]
    )
    elec_text = (REFS / "electronics.md").read_text(encoding="utf8")
    elec = re.findall(rf"^\| (?:{modules}) \| [^|]+\| ([a-z0-9-]+) \|$", elec_text, re.M)
    check(
        len(elec) == 68 and len(set(elec)) == 68, f"electronics lessons: {len(elec)} (expected 68)"
    )
    return elec


def online_check(slugs: list[str]) -> None:
    """Confirm each electronics slug appears in the live sitemap."""
    with urllib.request.urlopen(
        "https://electronics-101-six.vercel.app/sitemap.xml", timeout=20
    ) as response:
        live = set(re.findall(r"vercel\.app/([a-z0-9-]+)<", response.read().decode("utf8")))
    missing = [slug for slug in slugs if slug not in live]
    check(not missing, f"all electronics slugs are in the live sitemap (missing: {missing})")


def secret_checks() -> None:
    """Fail when any skill file contains something that looks like a secret or a personal path."""
    for path in SKILL_DIR.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".py", ".json"}:
            check(
                not SECRET_PATTERN.search(path.read_text(encoding="utf8")),
                f"no secrets or personal paths: {path.relative_to(SKILL_DIR)}",
            )


def main() -> int:
    """Run all checks and return a process exit code."""
    skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf8")
    frontmatter_checks(skill_md)
    link_checks(skill_md)
    lean_checks()
    url_checks()
    elec = count_checks()
    secret_checks()
    if "--online" in sys.argv:
        online_check(elec)
    print(f"\n{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
