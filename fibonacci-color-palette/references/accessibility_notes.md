# Accessibility notes

- Standard: WCAG 2.x contrast ratio = (L1 + 0.05) / (L2 + 0.05), using sRGB relative luminance.
- Thresholds used: 4.5:1 for normal text pairs, 3:1 for large text and UI components.
- Pairs: text/background, text/primary, accent/background, primary/background.

## Accessible variant

`make_accessible` in `scripts/contrast.py`:

1. Never touches the strict palette; it returns a new one and a change log.
2. Lowers brightness in steps of 1 (hue and saturation are kept), in this order: primary against
   background, accent against background, text against background, then text against primary.
3. Text only gets darker, so fixing one text pair cannot break the other.
4. If a pair cannot pass even at brightness 0, the log says so and the pair stays failing.

## Limits

- The text colors on the primary button rely on the dark text color; white text is not used.
- Accent is checked as a UI/large-text color (3:1). If the accent is used for small text, check it
  against 4.5:1 yourself.
- Contrast checks do not cover color-blindness or APCA (WCAG 3 draft).
