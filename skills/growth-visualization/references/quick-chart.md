# Quick chart — numbers in the chat, a checked chart in one reply

For someone mid-work with numbers who wants to *see* them now. Like asking for a Mermaid diagram:
they say "visualize this", you show it. **One reply, no setup questions, no plan, no approval.**

## The rules that make it fast
1. **No questions** when the chart is clear from the numbers and the words. At most **one**
   question, with numbered choices, when it is not (e.g. "1. trend over time 2. share of total").
   Never ask about industry, saving, refresh or style.
2. **You write only the data, never chart code.** Fill the small JSON spec below and run
   `assets/quick_chart.py`. Don't write matplotlib, HTML or SVG by hand: it is slower and the look drifts.
3. **The checks come with the chart, not before it.** The script prints them. Pass every `WARN` on
   in plain words. Nothing blocks the chart except a number that cannot be right (exit 3).

## Step 1 — Find the numbers
Use the numbers already in this chat: a table, a query result, a list the user pasted, numbers you
pulled earlier. If they mean numbers from another chat, ask them to paste them (or, if your tool
can search past chats, use that and say which numbers you took). Never make numbers up. If you fill
a gap (e.g. a missing month), say so.

## Step 2 — Pick the chart (the question, not the data, decides)

| The user wants to see… | Words that point to it | `chart` | Data shape |
|---|---|---|---|
| How a number moved over time | trend, over time, by month, growing? | `trend` | periods × one or more series |
| Whether two numbers move together | correlation, linked, does X drive Y, vs | `correlation` | pairs of values (per period, campaign, city…) |
| Where people drop off | funnel, drop-off, conversion steps | `funnel` | ordered steps, one count each |
| What explains a change between two totals | what drove, why did it drop, bridge, waterfall | `waterfall` | start total, end total, change per part |
| Each part's share of a total | share, mix, contribution, split, breakdown | `contribution` | parts of one total (one moment, or per period) |

If the data fits two (e.g. sources per month: trend or contribution), pick from the user's words. If
the words don't decide it either, ask the one numbered question.

## Step 3 — Write the spec and draw
Write the spec to a file (or pipe it), then run:
```
python3 <skill folder>/assets/quick_chart.py spec.json chart.png        # --dark for dark mode
```
The full spec format is at the top of `assets/quick_chart.py`. Example:
```json
{"chart": "trend", "title": "Leads grew 18% from Jan to Jun",
 "note": "Monthly leads by source. Jun is partial (1–20).", "partialLast": true,
 "x": ["Jan","Feb","Mar","Apr","May","Jun"],
 "series": [{"name": "Google", "values": [520,560,600,640,650,700]},
            {"name": "Meta",   "values": [300,320,310,330,360,380]}]}
```
- **Title = the answer**, worked out from the numbers ("Meta explains most of the drop"), not a
  label ("Leads by source"). Check the math in the title against the spec.
- `unit`: `int`, `money` (with `currency`), `percent` (give rates as 0–1), `number`.
- Set `"people": true` when values count people (users, buyers, signups). People overlap across
  sources, so the script won't let their sum pass as unique people.
- Give `total` when you have it (contribution): the script shows the rest as "Not linked" instead of hiding it.
- `partialLast: true` when the last period is not complete.

Exit codes: `0` drawn · `2` bad spec (fix it and rerun) · `3` refused: the numbers can't be right
(e.g. a rate above 100%). Don't redraw it another way: tell the user why and what to fix.
· `4` no matplotlib: install it if allowed (`pip install matplotlib`), else use the text chart.

## Step 4 — Show it
Show the PNG in the chat the way your tool shows images (Claude: create the file in your outputs or
attach it; ChatGPT: display it from the code run). Then, in at most 4 short lines:
1. What it says: the title's answer plus one number that backs it.
2. Each `WARN` line in plain words (e.g. "June is half a month, so its drop isn't real").
3. One offer, the most useful one: switch view ("same numbers as share of total?"), add a series, or
   "add this to a growth dashboard" (switches to `references/dashboard.md`, with this metric and
   chart already picked).

## When the tool can't run Python: text chart
Draw it in a code block with block characters, scaled so the biggest value is 30 blocks. Same
title, the same checks done by hand, and say "text version: no Python here".
```
Leads grew 18% from Jan to Jun
Jan  ███████████████████████▍       520
Feb  █████████████████████████▏     560
...
Trend in one line: ▂▃▄▅▅▇  (Jan → Jun)
```
- Funnel: one bar per step, plus "62% kept" after each; mark the biggest drop with ◀.
- Waterfall: start total, then `+60 ▲` / `−150 ▼` per part, then end total; add "Not explained"
  when the parts don't add up to the change.
- Correlation: a table of the pairs sorted by x, plus `r = 0.92 over 9 points`, the period-to-period
  r when the points are periods, and the same warnings as the script (few points, time, not a cause).
- Contribution: sorted bars with share and value; the rest of the total as "Not linked", last.

## Don'ts
- Don't ask setup questions, show a plan, or wait for a yes. That is dashboard mode.
- Don't hand-write chart code or HTML for a quick chart unless the user asks for HTML.
- Don't drop a `WARN`, stack rates, sum people across sources as unique people, or show a rate above 100%.
- Don't invent or "round off" numbers to make a chart look better.
