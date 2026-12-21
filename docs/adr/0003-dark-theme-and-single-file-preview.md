# 0003: Dark theme recipe and single-file preview

## Context
Users wanted a visual page (copyable pills, contrast scores, a mock dashboard) and dark/light
variants. The source rule defines only a light palette.

## Options considered
1. Invert the light palette (swap text and background).
2. Derive a dark palette from other Fibonacci numbers; keep primary and accent.
3. Preview as a framework app or several files.

## Decision
- Dark: background (H, 21, 13), text (H, 5, 100), primary and accent unchanged. Label on primary is
  the dark background color. The accessible variant raises brightness.
- Preview: one HTML file with embedded JSON and inline JS; no network, no build step.

## Rationale and trade-offs
- Inversion makes the primary too bright against a very dark text-turned-background and loses the
  rule's numbers; option 2 keeps the brand colors stable across themes.
- The dark recipe is our extension, not from the reel; it is labelled as such in the docs.
- A single file works offline and when opened from disk, at the cost of some inline JS.
