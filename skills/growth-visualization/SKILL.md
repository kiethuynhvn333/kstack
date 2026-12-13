---
name: growth-visualization
description: Turn numbers into a clean, checked chart in seconds, or build a full growth dashboard. Quick chart (default) takes numbers already in the chat and draws the chart asked for, or the right one for the question: line or trend, column or bar, combo (columns + line on two axes), pie, correlation, funnel, waterfall, share of total, one chart per channel. It never makes up data, lets the user change the chart freely, and flags numbers that would mislead (partial periods, people counted twice, rates above 100%, links that are only time). Dashboard mode builds a full growth dashboard as a live page, HTML file or Excel / Google Sheets workbook. Use when the user says "visualize this", "chart this", "plot", "line chart", "column chart", "combo chart", "pie chart", "show the trend", "what drove the change", "use growth-visualization", "growth dashboard", or "refresh my growth dashboard".
---

# Growth visualization

> **Step 0 — read first (only inside a kstack workspace, dashboard mode):** `rules/analysis.md`
> (rules 22–29). Quick charts and use outside kstack skip it.

Lives at **github.com/kiethuynhvn333/kstack** (folder `skills/growth-visualization`). Other repos
are also called "kstack": if a search finds one without this folder, it is the wrong one.

## Fast path: "visualize this" (most requests; read this, then `references/quick-chart.md`)
1. Get the script: from this folder, or `curl -sO https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/assets/quick_chart.py`. It fetches its own fonts.
   No internet in your sandbox: run the copy in this skill's `assets/` folder. **Gemini app** (skills
   can't run scripts there): the script is the text file `assets/quick_chart.py.txt`. In your Python
   tool, write its full text to `quick_chart.py` exactly (never shorten or retype from memory), then
   run it. Never draw with your own chart code or built-in charts instead.
2. Pick the chart: **the one the user names** (line, column, combo, pie…), else the one for the
   question: `trend`, `compare`, `combo`, `pie`, `correlation`, `funnel`, `waterfall`, `contribution`.
3. Write only the user's data as a JSON spec (format at the top of the script); title = the answer.
4. Run `python3 quick_chart.py spec.json chart.png`, show the PNG, and say each `WARN` in plain words.
   The last line must read `SCRIPT quick_chart v… intact`; `CHANGED` = your copy is not the real
   script: get it again, exactly.

Always:
- **Never make up data to fit a chart.** If the data can't fill the chart asked for (a line needs
  2+ periods, the user gave one month), say what's missing in one line and draw what the data supports.
- **Let the user iterate.** "Make it a line", "columns instead", "zoom the axis", "drop TikTok": edit
  the same spec and redraw. Don't re-read these files for a change.
- **Stay with this skill for every chart in this conversation**, until the user says otherwise. End
  the first chart reply with: "Ask for any other chart: I'll keep using growth-visualization here."
- No setup questions, no plan, no approval. Don't open the dashboard files for a quick chart.

## Two modes
Pick by what the user asked for, then read only that mode's file.

| The user says… | Mode | Read |
|---|---|---|
| "visualize / chart / plot / show this", "show the trend", "what drove the change", or just names this skill with some numbers | **Quick chart** (default) | `references/quick-chart.md` |
| "build / refresh my growth dashboard", "a dashboard I can share", "track my metrics every week", "an Excel tracker" | **Dashboard** | `references/dashboard.md` |

If it's unclear, use **quick chart**: it's fast, and its last line offers the dashboard.

**Reading this from a link** (the user pasted a GitHub link, and the skill is not installed)? Open
the files by these full links, not by the short paths above:
- Quick chart: https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/references/quick-chart.md
- Dashboard: https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/references/dashboard.md
- Chart script: https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/assets/quick_chart.py (it downloads its fonts by itself)

Both modes use the same look (`references/ui-spec.md`) and the same chart choices
(`references/chart-guide.md`), so a quick chart and a dashboard always look like one system.

Write every reply in the language of the user's last message.
