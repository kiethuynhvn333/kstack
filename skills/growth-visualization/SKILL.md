---
name: growth-visualization
description: Turn numbers into a clean, checked chart in seconds, or build a full growth dashboard. Quick chart (default) takes numbers already in the chat (a table, a query result, a pasted list) and draws the right chart for the question, with no setup questions: trend over time, correlation between two numbers, funnel drop-off, waterfall (what explains a change), or contribution (each part's share of a total). It shows the chart in the chat with a one-line takeaway and flags numbers that would mislead (partial periods, people counted twice, rates above 100%, links that are only time). Dashboard mode builds a full growth dashboard (key metrics, what each source contributes, whether each is growing) as a live page, HTML file or Excel / Google Sheets workbook. Use when the user says "visualize this", "chart this", "plot these numbers", "show the trend", "is X linked to Y", "show the funnel", "what drove the change", "share by channel", "use growth-visualization", "growth dashboard", or "refresh my growth dashboard".
---

# Growth visualization

> **Step 0 — read first (only inside a kstack workspace, dashboard mode):** `rules/analysis.md`
> (rules 22–29). Quick charts and use outside kstack skip it.

Two modes. Pick by what the user asked for, then read only that mode's file.

| The user says… | Mode | Read |
|---|---|---|
| "visualize / chart / plot / show this", "show the trend", "what drove the change", or just names this skill with some numbers | **Quick chart** (default) | `references/quick-chart.md` |
| "build / refresh my growth dashboard", "a dashboard I can share", "track my metrics every week", "an Excel tracker" | **Dashboard** | `references/dashboard.md` |

If it's unclear, use **quick chart**: it's fast, and its last line offers the dashboard.

**Reading this from a link** (the user pasted a GitHub link, and the skill is not installed)? Open
the files by these full links, not by the short paths above:
- Quick chart: https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/references/quick-chart.md
- Dashboard: https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/references/dashboard.md
- Chart script: https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/assets/quick_chart.py

Both modes use the same look (`references/ui-spec.md`) and the same chart choices
(`references/chart-guide.md`), so a quick chart and a dashboard always look like one system.

Write every reply in the language of the user's last message.
