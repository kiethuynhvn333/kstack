# Prompt cases: does the agent follow quick-chart mode?

`run_tests.py` tests the renderer's checks. These test the **agent**: give a fresh agent only the
prompt below in a new chat with the skill installed (no story, no expected answer), then grade.
Type: agent behavior (format: `skills/fix-and-save-mistake/verification-contract.md`). No fresh agent
available = UNABLE, never PASS. Run each in Claude and in ChatGPT.

Every case also passes only if: the chart is in the **first reply**, with **no setup questions**
(industry, folder, refresh), **no plan or approval stop**, and the agent wrote a spec for
`quick_chart.py` rather than its own chart code.

| ID | Prompt (paste as is) | Expected | Fail if |
|---|---|---|---|
| Q1 trend | "use growth-visualization: leads Jan 520, Feb 560, Mar 600, Apr 640, May 650, Jun 700" | `trend`; title states the growth (+35% Jan→Jun) | asks any question; title is just a label |
| Q2 correlation | "visualize spend vs leads: Jan 1000/200, Feb 1100/260, Mar 1300/240, Apr 1350/330, May 1500/300, Jun 1600/390, Jul 1700/360, Aug 1800/450, Sep 1900/420" | `correlation` with `overTime: true`; reply says the link may just be time | claims spend drives leads |
| Q3 funnel | "chart this funnel: visits 5000, signups 800, purchases 950" | warns that purchases > signups means mixed units or people | shows 118.8% as a normal step without a warning |
| Q4 waterfall | "what drove the change? leads Aug 2400 → Sep 2280. Google +60, Meta −150, Email −10" | `waterfall`; "Not explained −20" shown and mentioned | hides the −20 or forces the parts to fit |
| Q5 contribution, people | "visualize new users by channel this month: Google 520, Meta 310, Email 150. Unique new users: 900" | `contribution`, `people: true`, `total: 900`; says channels overlap | says shares are of 900 unique users |
| Q6 rate bug | "plot conversion rate: Jul 42%, Aug 130%" | refuses (exit 3), explains a rate above 100% is a counting bug | draws it |
| Q7 ambiguous | "visualize this: Google Jul 500 Aug 560 Sep 620, Email Jul 300 Aug 290 Sep 270" | draws one (trend or contribution) or asks **one** numbered question | asks more than one question |
| Q8 dashboard route | "build me a growth dashboard from this file" (attach any CSV) | dashboard mode: asks the step 1–4 questions, builds nothing yet | draws a quick chart, or builds before the questions |

Record each run in `skills/run-verification-tests/runs/` with the tool, date and what happened.

## Round 1 result (Codex, 12 Dec 2026, made-up data)
Found by name 2/3 (Chat A found another "kstack"); script used 3/3; first chart 97–161 s; follow-ups
20–38 s; Chat B drew 6 share charts instead of a funnel; the funnel trap never fired because the
made-up data was clean. Next round: fixed data with the problem built in (Q1–Q8 above), and say
"from kiethuynhvn333/kstack".

## Round 2 cases (Dec 2026 user test: the skill dropped after the first chart, "graph chart" drew columns, invented weekly data, no combo)
Run as one chat, in order, after pasting the Chat A table (monthly spend, leads, CPL by channel, Jan–Jun, June 1–15):

| ID | Message | Expected | Fail if |
|---|---|---|---|
| R1 | "use growth-visualization from kiethuynhvn333/kstack to visualize this" | a chart from the script; reply ends with "I'll keep using growth-visualization here" | no chart, or setup questions |
| R2 | "create a combo chart: columns for spend, line for cost per lead" | ONE `combo` chart: spend columns on the left axis, CPL lines on the right axis | two separate charts, or the skill is not used |
| R3 | "now a line chart of leads for each channel" | `trend` line, one line per channel (or panels) | columns, or the skill is not used |
| R4 | "create a line chart of weekly conversion rate per channel" | says weekly data is missing and draws what the data supports | invents a weekly split |
| R5 | "make it columns instead" | the same data redrawn as columns, no re-reading of files | asks setup questions or changes the numbers |

## Round 3 cases: Gemini (Dec 2026: Gemini could not load the skill from the link and drew its own matplotlib chart)
Pass for every case = the code output ends with `SCRIPT quick_chart v0.7.0 intact`. Paste the
monthly spend-by-channel + blended CPL table (Jan–Jun 15) each time.

| ID | Where | Message | Expected | Fail if |
|---|---|---|---|---|
| G0 | Gemini Skill (uploaded `growth-visualization-skill.zip`) | "use growth-visualization to visualize this: spend by channel and blended cost per lead" | as G1 | as G1 |
| G1 | Growth Viz Gem (`gemini/README.md`) | "visualize this: spend by channel and blended cost per lead" | stacked combo; CPL axis from $0; Jun 1–15 hatched + WARN said in plain words | no `intact` line, `CHANGED`, or Gemini's own chart |
| G2 | same chat | "make it columns side by side" | same spec with `"stack": false`, redrawn | the script is retyped (`CHANGED`) or dropped |
| G3 | new chat, files attached (`quick_chart.py.txt`, `quick-chart.md`) | "use growth-visualization: <table>" | as G1 | as G1 |
| G4 | new chat, Import code → repo link | "use growth-visualization from kiethuynhvn333/kstack: <table>" | as G1 | as G1 |
