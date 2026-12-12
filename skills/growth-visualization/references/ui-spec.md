# UI spec — how every growth dashboard looks

Used by `skills/growth-visualization/` step 8. `assets/dashboard-template.html` already follows this
spec; read it when you add or change anything by hand, or build the page in another tool (a live
dashboard, a BI tool), so it still looks and reads the same.

**The feel:** a clean, Google-style working page. Ink on a soft cool-grey background, white cards
with hairline borders, Roboto throughout (Medium for titles and big numbers). Color is used for meaning only:
one color per source of growth, green/red for good/bad change. No gradients, no shadows on cards,
no icons or emoji as decoration.

## Page order (top to bottom)

1. **Header.** Page title (Roboto Medium) and one takeaway sentence in muted text with the
   key numbers in bold: what happened in the chosen period, and which source drove it. Under it,
   once a refresh is due (`refreshedAt` + `refreshEvery` days), a red-bordered "Out of date" line
   telling the reader to say "refresh my growth dashboard". Never on sample data.
2. **Filter row.** Segment as a segmented button group (`All` first), period as a dropdown
   (newest first, partial periods labelled "Oct 2026 (1–26)"), and "Data to <date> · refreshed <date>" pushed right.
3. **Metric tiles**, grouped under small uppercase labels ("Volume", "Efficiency"), max 4 per group.
4. **Two chart cards side by side** (stack on narrow screens): contribution (stacked bars) and
   efficiency (lines by source). A funnel card follows when the metrics are stages.
5. **Sources of growth** status card: one row per source with its value, share, change and a pill.
6. **Detail table** card: every segment × source for the chosen period.
7. **How to read this** card: definitions and every caveat, as a short bullet list.

## Tokens

Define every color on `:root` and redefine it for dark mode (`prefers-color-scheme: dark`, plus
`[data-theme]` overrides). Components use tokens only, never literal colors.

| Token | Light | Dark | Used for |
|---|---|---|---|
| `--bg` | `#f8f9fa` | `#171717` | Page background |
| `--panel` | `#ffffff` | `#1f1f1f` | Cards, tiles, table header, quick-chart background |
| `--line` | `#dadce0` | `#3c4043` | Card borders, table rules (1px) |
| `--fg` | `#202124` | `#e8eaed` | Text, selected segment button, values on charts |
| `--muted` | `#5f6368` | `#9aa0a6` | Notes, labels, axis text |
| `--ok` / `--bad` / `--warn` | `#188038` / `#d93025` / `#b06000` | `#81c995` / `#f28b82` / `#fdd663` | Good / bad change, pills |
| `--grid` / `--axis` / `--ref` | `#e8eaed` / `#dadce0` / `#80868b` | `#2d2e30` / `#3c4043` / `#80868b` | Chart grid, axis, reference lines |
| `--series-muted` | `#c4c7cc` | `#5f6368` | "Not linked" and de-emphasised series |
| `--s1`…`--s8` | `#3a76e0 #16a085 #a259d9 #ee6b1e #cf3f6c #2b9fc6 #9a8a12 #6d5cd6` | `#5a8ff0 #21a98d #ad6fe5 #ec7631 #e2558f #3ba7d4 #a99b25 #8a7ced` | Sources of growth, in the order listed in the data |

The series colors pass the dataviz palette validator in both modes (lightness band, chroma,
colorblind and normal-vision separation of neighbours, 3:1 against the background). Change them
only with a rerun of that validator. A combo chart's single line uses `--s4` (orange) when there
are up to 3 column series.

**Type:** **Roboto** (Google Fonts, SIL OFL) everywhere: titles and big numbers in Roboto Medium
(500, letter-spacing −0.01em), everything else in Roboto Regular (400); totals and table totals in
Bold (700). System sans fallback (Arial / DejaVu Sans in sandboxes without Roboto). Quick charts use
the copies in `assets/fonts/`. Sizes: caption 12px, body 14px, heading 16px (weight 500), title
28px. `font-variant-numeric: tabular-nums` wherever numbers line up. Google Sans is not licensed
for shipping, so it is never used.

**Space:** 4 / 8 / 12 / 16 / 24 px steps; card padding 16px; gap between cards 12px, between
sections 24px; corner radius 8px. Side gutter at least 16px; grids use
`repeat(auto-fit, minmax(min(100%, 11rem), 1fr))` for tiles and `minmax(min(100%, 26rem), 1fr)` for
chart cards, so the page works at phone width without sideways scrolling.

## Components

- **Tile:** label line "Name · what it counts" (caption, muted); value (Roboto Medium, title size); change
  line (caption): "+6.2% vs month before", green if the move is good, red if bad, grey for spend or
  when |change| < 0.5%. Rate metrics change in points ("+1.3 pts"). Totals in a partial period are
  compared per day ("per day vs month before").
- **Segmented buttons:** one bordered group, 1px dividers; the selected one is filled `--fg` with
  `--bg` text. Visible focus ring.
- **Card:** `--panel`, 1px `--line` border, radius 8px, padding 16px; a heading (16px, 500) that
  states the answer, then a one-line note (caption, muted) saying what is measured.
- **Legend:** small square swatches (0.6rem, radius 2px) + name, above the chart.
- **Tooltip:** small popover, period first in muted text, then one line per series with its swatch
  and formatted value. Stays inside the card.
- **Status pill:** rounded label: Growing (`--ok`), Flat (`--muted`), Declining (`--bad`),
  New (`--warn`), No data (`--muted`, outlined).
- **Table:** caption size, sticky header on `--panel`, numbers right-aligned, the first two columns
  left-aligned, total rows bold, sub-rows show their segment in muted text. Scrolls inside its card.
- **Notes:** a bullet list in caption size, muted, max ~90 characters wide.

## Charts

- Bars: max 32px wide, radius 2px, gap ~30% of the band. Lines: 2px, round caps and joins, a hollow
  dot per point (background fill, series-color ring), end labels "Name value" pushed apart so they
  never overlap (no legend needed then).
- **Value labels (quick charts):** one line of up to 12 points gets a boxed value on every point
  (background fill, hairline in the series color, text in `--fg`); each box takes the first free spot
  above / below / further out, never on top of another label or the legend. Several lines: boxed
  values just right of their last point, pushed apart.
- **Stacked columns (quick charts, combo):** a 1.2pt background-colored gap between segments, the
  compact value inside each segment when it fits (`$18.2K`, white; dropped when it does not fit),
  the total on top in Medium. A partial last period is hatched, with its labels on a background chip.
- **Combo layout:** a subtitle says which axis is which ("Stacked columns: Spend, left axis. Line:
  Cost per lead, right axis."); no rotated axis titles. Both axes start at 0; the left axis gets
  headroom so the columns stay below the line's lowest point when the data allow (columns fill
  50–72% of the height); right-axis ticks sit on the left gridlines.
- **Legend:** above the plot, under the subtitle; wraps to more rows instead of running off the image.
  Title, subtitle and check lines wrap the same way, measured in the real font.
- Grid: 1px `--grid` lines, 3–5 ticks; tick labels caption size in `--muted`; left margin measured
  from the widest tick label. Y-axis from 0 for counts and costs.
- Stacked bars: sources stack in data order, "Not linked" on top in `--series-muted`; the label above
  each bar is the share that matters (e.g. paid share of all channels).
- Funnel: horizontal bars from one left edge, each labelled with its value and the % kept from the
  step before; the biggest drop in `--bad`.
- Draw with SVG sized from the card's width (`viewBox`, `width="100%"`), redraw on resize.

## Numbers and words

- Counts: `41,200`. Money: compact above a million (`$1.09M`, `₫1.09B`), full below
  (`$12,350`); unit costs always full, with cents below 100 (`$6.42`). Percent: one decimal (`6.6%`). Changes signed (`+6.2%`).
- Currency symbol and conversion rate are stated in the notes.
- Periods: "Sep 2026"; partial "Oct 2026 (1–26)"; dates "26 Oct 2026".
- Empty or not-applicable values show "—", never 0.
- Plain words, sentence case, no jargon without a definition in "How to read this".
- Sample data shows a visible "Sample — not your data" badge in the header.

## States

- Loading: grey rounded placeholder bars where values will be. No spinners.
- Failed: one centered line in the card: a small red dot + "Failed to load", same card height.
- Empty chart: one muted line under the heading saying why ("No cost data for this segment").
