# The Fibonacci HSB rule

Source: an Instagram reel. Fibonacci numbers: 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144.

- 55 and 89 are the two largest Fibonacci numbers under 100, used for saturation and brightness.
- **Primary**: hue H, saturation 55, brightness 89.
- **Text**: primary with saturation and brightness flipped (89 / 55). Deep and readable.
- **Background**: same hue, saturation 5, brightness 100. A tinted near-white.
- **Accent**: primary rotated by 144 degrees (the next Fibonacci number), wrapping past 360.

## Dark theme (extension, not part of the reel)

| Role | Hue | Saturation | Brightness |
|---|---|---|---|
| Background | H | 21 | 13 |
| Text | H | 5 | 100 |
| Primary | H | 55 | 89 (unchanged) |
| Accent | (H + 144) mod 360 | 55 | 89 (unchanged) |

21 and 13 are Fibonacci numbers; text reuses the light background recipe. The label on a primary
button is the dark background color.

## Roles in plain language

- Primary: the brand color. Buttons, links, key surfaces.
- Text: body copy and headings, tinted to the brand hue instead of neutral gray.
- Background: page and card surfaces.
- Accent: the contrasting highlight for badges, secondary actions and emphasis.

## Assumptions and gaps

- Text, background keep the primary hue; accent keeps primary S and B. The reel does not say so
  explicitly. These constants sit at the top of `scripts/palette.py`.
- The rule ignores contrast. Worked example at hue 210: text on primary is 3.24:1 (needs 4.5) and
  primary on background is 2.45:1 (needs 3.0). Hence the accessible variant.
- Alternate accent offsets (89 and 233 degrees) are planned for v2.
