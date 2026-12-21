# Mood to hue

`scripts/palette.py` (`MOOD_HUES`) is the source of truth; `--mood` takes the **first** word of the
phrase that matches. Unknown moods and "surprise me" give a random hue (`--seed` makes it repeatable).

| Mood words | Hue | Feel |
|---|---|---|
| fintech, finance, bank, trust | 215 | Reliable, serious |
| calm | 210 | Quiet blue |
| corporate | 220 | Formal blue |
| tech | 200 | Modern cyan-blue |
| ocean | 195 | Fresh water |
| health | 150 | Clean green |
| nature, eco | 135 | Natural green |
| growth | 130 | Positive green |
| fresh | 160 | Mint |
| playful, energy | 25-30 | Orange |
| warm | 40 | Amber |
| sunny | 48 | Yellow-orange |
| luxury, premium | 275 | Violet |
| creative | 300 | Magenta-purple |
| romantic | 330 | Rose |
| bold, passion | 355 | Red |

Because the first match wins, "calm fintech" gives 210, while "fintech calm" gives 215. If a
mood is not listed, pick a hue by judgement and pass `--hue` explicitly.
