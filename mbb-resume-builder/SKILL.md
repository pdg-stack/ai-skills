---
name: mbb-resume-builder
description: Build or rewrite a resume/CV in the exact style top strategy consulting firms — McKinsey, BCG, Bain, collectively "MBB" — expect, and deliver it as a one-page Word (.docx) and PDF, plus a reviewer-notes document. Use whenever someone wants to write, rewrite, tailor, or get feedback on a resume for management consulting recruiting; mentions McKinsey, BCG, Bain, MBB, or "case interview" applications; asks for a "consulting resume/CV"; pastes inline text, uploads an existing resume (docx/pdf), or shares a LinkedIn/website URL to build a resume from; or asks to improve bullets, formatting, or content for a top consulting firm application — even without saying "resume" explicitly (e.g. "get my CV ready for McKinsey", "turn my LinkedIn into a Bain-ready resume", "make this bullet show more leadership"). Produces MBB-standard structure (five sections, one page), quantified X-Y-Z bullets, ATS-safe formatting, and downloadable .docx + .pdf plus a review doc.
license: MIT
---

# MBB Resume Builder

Builds a resume/CV in the format McKinsey, BCG, and Bain screeners actually expect, then
renders it as a one-page `.docx` and `.pdf`, plus a separate reviewer-notes document. This is a
genuinely different document from a normal corporate resume — the content rules, the
bullet-writing formula, and the formatting constraints are all more specific and less forgiving
than a generic resume template, because MBB screeners spend roughly 1–3 minutes per resume and
use format/content shortcuts to cut over 60% of applicants before anyone reads closely.

This skill is built on McKinsey's own published hiring guidance, Bain's published core values,
and cross-checked, ex-MBB-authored guides (see the top of each reference file for sourcing). It
is **not** based on generic "resume tips" sites — those are deliberately not used as sources
because consulting resumes follow different, stricter rules than a typical corporate resume.

## Never silently cut weak content

This is a workflow-wide policy, referenced throughout the reference files rather than repeated
in each: **never unilaterally delete a bullet, GPA, test score, or any other candidate-provided
content just because it looks weak.** The candidate owns their own resume. When something is
weak:

1. Try to genuinely strengthen it first (find the missing number, sharpen the scope, reframe
   toward a trait — see `references/grammar-style-guide.md`).
2. If it's still weak after that honest attempt, **keep it in the draft** and record it in the
   reviewer-notes document (`references/reviewer-notes-template.md`) with the specific reason
   it's weak and what would fix it.
3. For genuinely conventional omissions (a GPA below 3.5, a mediocre test score), surface the
   MBB convention and the reasoning to the candidate as a recommendation — don't apply it as a
   silent edit. They decide.

The only content that's cut without asking is content the formatting/content guides flag as
categorically inappropriate regardless of strength (a photo, an objective statement, a full
street address) — that's a formatting/norms rule, not a judgment call about quality.

## Workflow

### 1. Intake — accept whatever input the candidate has

Don't require a specific format. Handle whatever shows up:

- **Inline pasted text** (a rough list of jobs, a messy paragraph, bullet fragments) — read it
  directly and extract what's usable.
- **An uploaded existing resume/CV or "master CV"** (`.docx`/`.doc`/`.pdf`) — read it with the
  `docx` or `pdf`/`pdf-reading` skill's extraction approach (e.g. `pandoc -t markdown file.docx`
  for Word files) rather than asking the candidate to retype their own history.
- **A LinkedIn profile URL** — always ask for one if the candidate hasn't shared it, even if
  they've already given a full CV: LinkedIn profiles often contain detail (project descriptions,
  volunteer work, skills, recommendations) that never made it onto a formal resume, and this is
  used later to populate the reviewer-notes document's "Consider including" section. Don't block
  on it, though — proceed without it if the candidate doesn't have one or doesn't want to share.
  Try `web_fetch` first; LinkedIn frequently blocks unauthenticated scraping or returns a login
  wall, so if the fetch comes back empty or clearly incomplete, ask the candidate to paste the
  profile text directly (select-all/copy from their own browser) or upload LinkedIn's own "Save
  to PDF" export instead, rather than silently working from a partial fetch.
- **A personal website/portfolio URL** — `web_fetch` it for bio, project, and work-history
  content.

Whatever the source, extract everything usable before asking the candidate anything — only ask
about genuine gaps (missing numbers, unclear scope, no extracurriculars mentioned anywhere,
which candidate-type bucket they're in, a LinkedIn URL if none was shared) rather than
re-requesting information already supplied.

### 2. Establish candidate type, target, and font

- **Candidate type** — undergrad/early-career, MBA/graduate candidate, or experienced hire
  (5+ years)? Determines section order and space allocation — see `references/content-guide.md`,
  "The five sections."
- **Target firm(s)** — one specific firm or general MBB? Tailoring is a light touch (see
  "Tailoring" in `references/content-guide.md`), not a different resume.
- **Font family** — always ask, don't silently default. Present the comparison table in
  `references/formatting-guide.md` ("Font family choice") and state the recommendation (Times
  New Roman, unless the candidate is fighting to fit content on one page, in which case Garamond
  is worth surfacing too). If an interactive choice widget is available, this is a good fit for
  it (single-select, 4 short options); otherwise ask directly in text. If the candidate has no
  preference, proceed with the recommendation and say so rather than asking again.

### 3. Gather and shape the content

Read `references/content-guide.md` in full before drafting. Key non-negotiables while
gathering:

- Every bullet should be traceable to one of the four traits every MBB screener looks for:
  **problem-solving, personal impact, entrepreneurial drive, leadership/teamwork** — roughly
  balanced across the whole resume, not dominated by one. See
  `references/grammar-style-guide.md`, "Example bullets by trait," for calibration examples of
  each, and use the same section if the candidate asks to reframe ("mold") a specific bullet
  toward a particular trait — the technique there rewrites framing around real facts, never
  invents new ones.
- If the candidate can't immediately supply a number, ask for it directly rather than drafting
  an unquantified bullet.
- Don't invent or inflate numbers or scope the candidate didn't actually own.
- Apply the "Never silently cut weak content" policy above throughout this step.

### 4. Write the bullets

Read `references/grammar-style-guide.md` before writing or polishing any bullet. Apply the X-Y-Z
formula (**action verb + what you did/scope + quantified result**), vary the action verb every
time, match verb tense to past/current role, and cut filler phrases on sight. Run the "Final
line-edit pass" checklist against every bullet.

### 5. Structure and generate the resume files (.docx and .pdf)

Read `references/formatting-guide.md`, then build a JSON data file matching the schema
documented at the top of `scripts/generate_resume.js` (demonstrated in
`scripts/sample-data.json`) and render it:

```bash
node scripts/generate_resume.js <data.json> <output.docx>
python /mnt/skills/public/docx/scripts/office/soffice.py --headless --convert-to pdf --outdir <output-dir> <output.docx>
```

The script encodes the formatting defaults from `references/formatting-guide.md` (one page,
0.6" margins, section-heading rules, right-aligned dates that fall back to two lines rather than
collide when a name is long, hanging-indent bullets) and produces both the `.docx` (the editable
source) and, via the conversion command above, the `.pdf` (what actually gets submitted in
practice) — always deliver both. Override style values (font, paper size, margins, header
alignment, sizes) via the optional `"style"` block in the data file rather than editing the
script.

Map candidate data into the JSON like this:
- **Professional Experience / Education / Extracurricular Activities & Leadership** sections
  use "role" entries: `left` (company/institution, bold), `right` (location + dates,
  right-aligned), optional `subtitle` (role title/degree, italicized), and `bullets`.
- **Additional Information** uses "line" entries: `label` (bold) + `text`.
- Any bullet, subtitle, or "line" text may wrap a phrase in `**double asterisks**` for bold —
  see `references/formatting-guide.md`, "Bold usage within the document," before using this: it
  isn't a documented MBB rule, it's an optional, honestly-caveated enhancement, and if used it
  must be applied consistently (the quantified phrase, in every bullet) not selectively.

### 6. Verify — always render and look at it

Never hand back files without visually checking them. The PDF conversion above is also the
verification artifact:

```bash
pdfinfo output.pdf | grep Pages     # must say "Pages: 1"
pdftoppm -jpeg -r 150 output.pdf page
```

Then view `page-1.jpg`. Check for exactly one page, no collisions on any entry header line,
consistent formatting throughout, and nothing clipped at the edges. Fix the *data* and
regenerate rather than hand-patching the file.

### 7. Generate the reviewer-notes document

Write a markdown file (`FirstName_LastName_Resume_Review.md`) following the structure in
`references/reviewer-notes-template.md`: overall assessment, trait coverage (a percentage
breakdown, not just a qualitative label), a bullet-by-bullet analysis table (this is where
everything kept-but-weak from the "Never silently cut" policy actually surfaces, alongside the
strongest bullets — one table, not separate prose sections), a strengths/weaknesses summary,
what to highlight or prepare to defend in an interview, and a "Consider including" section that
cross-checks against the candidate's LinkedIn profile (if provided) and offers a few general
ideas drawn from common patterns on strong MBB resumes. This is a required deliverable, not
optional polish — it's the mechanism that replaces silently dropping weak content.

### 8. Final QA pass

Run through `references/checklist.md` end to end before presenting anything.

### 9. Deliver

Save all three files to the outputs directory:
- `FirstName_LastName_Resume.docx`
- `FirstName_LastName_Resume.pdf`
- `FirstName_LastName_Resume_Review.md`

(add a firm/version tag to the resume files if the candidate is maintaining multiple tailored
versions — see `references/formatting-guide.md`). Present all three together.

## Quick-reference non-negotiables

Fast gut-check list — for an actual draft, read the reference files:

- **One page. Always.** No exceptions for seniority or experience.
- **Every bullet has a number**, or a documented reason it's flagged instead of invented.
- **Five sections max**, order depends on candidate type.
- **No photo, no objective statement, no tables/columns/graphics, no color beyond black.**
- **Different action verb on every bullet**, matched to past/present tense correctly.
- **Weak GPA/test scores/bullets get flagged, never silently deleted** — see "Never silently
  cut weak content" above.
- **One font, one date format, one bullet style** — zero inconsistency anywhere on the page.
- **Deliver three files every time**: `.docx`, `.pdf`, and the reviewer-notes `.md`.

## Reference files

- `references/content-guide.md` — what belongs in each of the five sections, the four traits,
  and how to handle non-traditional backgrounds
- `references/formatting-guide.md` — page setup, typography, spacing, bold usage, and what
  never to do formatting-wise
- `references/grammar-style-guide.md` — the X-Y-Z bullet formula, verb tense rules, an
  action-verb bank, example bullets by trait (and how to mold one on request), and a final
  line-edit checklist
- `references/reviewer-notes-template.md` — structure for the reviewer-comments deliverable
  (trait coverage %, bullet-analysis table, Consider Including)
- `references/checklist.md` — consolidated pre-delivery QA pass summarizing the three guides
  above

## Script

- `scripts/generate_resume.js` — JSON-driven `.docx` generator encoding the formatting rules
  above, including optional inline `**bold**` support (usage and full data schema documented in
  the file's header comment)
- `scripts/sample-data.json` — a complete worked example of the data schema
