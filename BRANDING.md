# Last Word Hoops — Brand System

Last Word Hoops (LWH) is the public publication brand. **Baseline is the
prediction engine underneath it** and keeps its own name and mark everywhere
engine attribution is due ("Powered by Baseline"). Do not rename engine
artifacts, API namespaces, model documentation, or `web/public/mark.svg`
(the Baseline engine mark) to LWH.

## Naming

| Surface | Value |
| --- | --- |
| Publication | Last Word Hoops |
| Prediction engine | Baseline |
| Primary tagline | Basketball. Measured. |
| Editorial tagline | Everybody has an opinion. Let the numbers have the last word. |
| Engine attribution | Powered by Baseline |

In running text prefer "Last Word Hoops" (title case, no all-caps).
"LAST WORD HOOPS" all-caps is reserved for logo lockups and the social card.

## Color

Site tokens live in `web/style.css` (dark is default, `.light` overrides).

| Token | Dark | Light | Use |
| --- | --- | --- | --- |
| `--bg` | `#09121e` (midnight navy) | `#f2f6f8` (warm white) | page background |
| `--card` | `#111e2d` | `#ffffff` | panels, tables |
| `--line` | `#263649` | `#d9e3ea` | rules, borders |
| `--text` | `#f2f6fc` | `#102037` | primary text |
| `--muted` | `#a4b4c7` | `#496077` | secondary text |
| `--teal` | `#49e6ce` | `#006d65` | data accent, active nav |
| `--soft` | `#193a40` | `#d7f5ef` | teal tint fills |
| `--orange` | `#ffa469` | `#ae4607` | warning/negative accent, basketball warmth |

Brand asset ink (logos/rasters): navy `#102331`, brand teal `#42ebd2`,
brand orange `#ff9256`, ink `#f2f6fc`. Contrast of `--text` on `--bg` and
`--muted` on both backgrounds meets WCAG AA; light-theme teal/orange are the
darkened AA-compliant pairs.

## Typography

Display + UI face: **Archivo** (variable, wght 400–800), self-hosted from
`web/public/fonts/` (latin, latin-ext, vietnamese subsets), SIL OFL 1.1 —
see `web/public/fonts/LICENSE.txt`. Fallback stack:
`Archivo, "Segoe UI", Arial, sans-serif`. Numerals: `tabular-nums` globally.

- Wordmarks: Archivo 800, letterspaced (`+1.2` display caps).
- Taglines/labels: Archivo 600–700 with wide tracking (`+4`–`+5` caps).
- Body/UI: Archivo 400, 14px base.

No Google-hosted fonts; no font requests leave the origin (CSP-safe).

## Logo set (all original SVG, `web/public/`)

The mark is the italic **LWH** monogram — three geometric letters (skew −8°)
standing on an orange **baseline bar**: the numbers get the last word, on the
Baseline. No NBA/NBA-team marks, no licensed league assets anywhere.

| File | Lockup | Variant |
| --- | --- | --- |
| `monogram.svg` | LWH tile only (favicon, avatars) | dark tile |
| `monogram-light.svg` | LWH bare strokes, no tile | light backgrounds |
| `logo.svg` / `logo-dark.svg` | stacked: mark + wordmark + tagline | light / dark bg |
| `logo-horizontal.svg` / `logo-horizontal-dark.svg` | mark + wordmark + tagline inline | light / dark bg |
| `logo-compact.svg` / `logo-compact-dark.svg` | mark + mixed-case wordmark | light / dark bg |
| `mark.svg` | **Baseline engine mark (B)** — engine contexts only | do not rename |

Raster derivatives (regenerate with the documented geometry, see below):
`monogram.png` (512), `apple-touch-icon.png` (180), `favicon-64.png`,
`favicon-32.png`, `og-default.png` (1200×630 social card).

Rules:

- Minimum sizes: monogram 24px on screen; compact lockup 120px wide.
- Clear space: ≥ half the tile width on all sides.
- Never recolor the monogram strokes except the light variant; never add
  shadows/gradients; never place the mark on orange or teal fields.
- In-product, the engine is credited as "Powered by Baseline vN" (sidebar +
  footer). Chart legends keep "Baseline" labels.

## Regenerating raster assets

`monogram.svg` geometry: 96×96 tile, `rx 14`, navy `#102331`; letters are
round-capped strokes width 6 inside `skewX(-8)`:
`L M22 26v42h12`, `W M40 26l6 42 6-26 6 26 6-42`,
`H M76 26v42M90 26v42M76 47h14`; baseline bar `M16 78h64` width 5, `#ff9256`.
Raster PNGs were generated with Pillow from the same coordinates (script kept
by the operator; regenerate before any geometry change and re-run
`npm run build`).

## Editorial voice (for articles and page copy)

Independent, evidence-first, plain-spoken. Challenge popular narratives with
numbers, state uncertainty, cite the model version and data cutoff next to
every number. No mocking, no hot takes for engagement, no invented quotes or
stats. "The numbers have the last word" is the tone: decisive but humble about
limits.
