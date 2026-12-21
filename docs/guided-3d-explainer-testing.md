# Testing `guided-3d-explainer`

## Automated checks

```sh
uv run python tools/validate_guided_3d_explainer.py --online
uv run ruff check . && uv run black --check . && uv run mypy tools && uv run pytest -q
```

Checks: frontmatter (name matches folder, description at most 1024 characters), relative links resolve, every URL in `references/` uses one of the four known sites, lesson counts (40 system design, 86 algorithms, 68 electronics), no secrets or personal paths, and (with `--online`) every Electronics 101 slug exists in the live sitemap.

Limits: the hash-route sites (Designed to Scale, Algo Lab) cannot be checked without a browser. Their slugs were read from each site's own menu when the references were written. Protocol Explorer has no per-protocol URLs.

## Manual test questions (one per domain)

Run each in a fresh session with `/guided-3d-explainer <question>`.

| Domain | Question | Expected |
|---|---|---|
| System design | explain load balancer and caching | What/Why/When; `load-balancing` and `caching` lesson links placed inline next to each concept; no separate lessons block; ends with the one question; no visual built |
| Protocols | how do emails travel and reach the recipient | Each protocol (SMTP, DNS, TLS, IMAP, POP3) linked inline at its own step, with "pick X" beside the link; says the site has no per-protocol URLs |
| Algorithms | explain binary search | Inline link to `binary-search/1`; comparison table if asked to compare; ends with the one question |
| Electronics | what is Ohm's law | Inline link to `ohms-law`; says the site is the better hands-on experience; ends with the one question |
| Follow-up | answer "build it" after any of the above | Builds an original step-through visual (Next/Back/Reset, step counter, captions, sliders where useful) |
| No match | explain quantum computing | Says there is no lesson on it, gives the closest related lesson only if one exists, does not invent a URL |

## Results so far

| Check | Result |
|---|---|
| `validate_guided_3d_explainer.py --online` | Passes (0 problems); also checks the skill folder holds only `SKILL.md` and `references/` |
| ruff, black, mypy, pytest | Pass |
| Secret and personal-path scan | Clean |
| Questions run with the shipped skill | Load balancing and caching, how email works, heap sort, AC vs DC: inline links, closing question, no visual built |
| Build-on-request path | Not run with the shipped skill |
