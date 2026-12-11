# Dashboard mode (use case 2) — one page that shows what grows and what drives it

Read this only when the user asks for a **dashboard** (a full page they will keep, refresh or share).
For "visualize / chart this", use `references/quick-chart.md` instead. Paths below are relative to
the skill folder (`skills/growth-visualization/`).

> **Step 0 — read first (only inside a kstack workspace):** `rules/analysis.md` (rules 22–29).
> Outside kstack, skip it: this skill works in any AI tool that can read files.

## Hard stop — the order is fixed
**Questions → plan → yes → Checks → yes → build → deliver.** One stage per reply.
- **Do NOT build anything** (no `dashboard-data.json`, no `build_workbook.py`, no HTML) until the
  user has answered the step 1–4 questions **in this conversation**.
- **An attached data file does NOT answer steps 1–4 and does NOT skip them.** Read it, then still ask,
  and use it to *suggest* answers ("your file has Google, Meta, Email — right?").
- Ask steps 1–4 **in one message**, then **stop and wait**.
- **The plan (step 5) and the Checks (step 7) are two different messages.** Write no Checks, and
  pull no numbers, until the user has replied yes to the plan. Never send the Checks in the same
  message as the plan or as the built file.
- **The reply after the plan's yes is always the Checks message**, never a built file.
- **"Use your suggestions" answers the questions only.** It is never a yes to the plan or to the
  Checks. Each of those needs its own reply.
- **A data file in the chat means real data.** Never offer or use the sample (option D in step 3).
- Only exception: "refresh" with an existing spec file (see below).
- **Web chat (Gemini, ChatGPT or Claude in a browser) cannot save to the user's computer.** Never say
  "saved to <folder>" there: give the files to download and tell the user which folder to put them in.
- Write every reply in the language of the user's last message, from the first reply to the last.

**Who it is for:** a growth or marketing person who wants one view of (1) the few metrics they are
trying to grow, (2) which sources of growth bring them (paid ads, email, push, SEO…), and (3) the
status of each source. Assume they have never built a dashboard and don't know the words.

**How to talk:** plain words, short. Steps 1–4 go in one message; after that, one step per reply.
Every question offers numbered choices plus "something else" and "not sure — pick for me". Never ask for passwords or API keys in
chat; connecting a tool is done in the tool's own settings.

**What you produce:**
1. A dashboard plan the user approves (step 5), then a Checks message the user approves (step 7) —
   both before you build anything.
2. `dashboard-data.json`: the checked numbers in one format (described at the top of
   `assets/dashboard-template.html`). Every version of the dashboard is built from this one file.
3. The dashboard (step 8), in the version the user picks (step 5):
   - **Live page in the AI tool:** a Claude artifact, or a ChatGPT site. The same
     `assets/dashboard-template.html` with the data dropped in, shown inside the tool and shareable
     from there. Offer it only if the tool can do it.
   - **HTML file on your computer:** the same page saved as a file. Opens in any browser; works in
     every tool.
   - **Spreadsheet (Google Sheets or Excel):** an `.xlsx` workbook built by
     `assets/build_workbook.py`, laid out as in `references/spreadsheet-spec.md`. Opens in Excel, and in
     Google Sheets by importing it. Familiar, easy to share, and can refresh from a connected sheet.
   All versions follow the same chart guide and the same look (`references/ui-spec.md`).
4. `growth-dashboard-spec.md`: the answers, metric definitions, data source, queries, the chosen
   version, the save folder and how often to refresh, so the next refresh is one sentence ("refresh
   my growth dashboard").
5. **Where it is saved:** all files (spec, `dashboard-data.json`, the HTML or `.xlsx`) go together in
   the folder the user picks at step 5. Default: a `growth-dashboard` folder on the user's Desktop.
   A Claude artifact or ChatGPT site also gets an HTML copy there, so a refresh always has the files.
   In kstack, also write the full path in the project's worklog entry.

If a spec file already exists and the user says "refresh", skip to step 6 with the same spec
(steps 7 and 8 still apply: Checks, a yes, then build). Rebuild the same version in the same folder,
with `refreshedAt` set to today, which clears the "Out of date" banner.

## Step 1 — Industry
Ask: "What kind of business do you grow?" Show the list in `references/industries.md` (short
names, numbered). If they answer in their own words, map it to the closest one and say which. The
industry only picks good **suggestions** for the next steps; it never limits them.

## Step 2 — Metrics you grow
1. Show the industry's **north-star** metric and 5–8 typical metrics from `references/industries.md`,
   each with a one-line meaning. Ask them to pick (e.g. "1, 3, 4") and to add any of their own.
2. For each picked metric, confirm in one line: what is counted (people, actions, money), over what
   time (per day, per month), and whether up is good. Write it down exactly; it goes in the spec.
3. Ask whether they have **targets** for any of them (optional; shown as a target line).
4. Keep it to **8 metrics at most** on the page. More go in the table only.

Say it plainly when two metrics cannot be added up: people counted per source overlap (one person
can come from Google and email on the same day), so a total of people is never the sum of sources.

## Step 3 — Where the data is
Offer the options in `references/data-sources.md`, easiest first for them:
- **A. A live connection** their AI tool already has (BigQuery, Google Sheets, GA4, a CRM, Shopify,
  an ads platform…). Best: the dashboard can refresh by itself.
- **B. A file**: export a CSV or Excel and attach it. Fine to start; refresh means a new file.
- **C. Paste a small table** into the chat. For a first try only.
- **D. Not sure / no data yet** (only when no data is attached and the user says they have none;
  never when a file, sheet or connection is already there): show the made-up sample (`assets/dashboard-template.html` as it
  ships), clearly labelled "Sample — not your data", then come back with real data. The sample is a
  **marketplace**: if their industry is different, say so in one line. Picking D does **not** skip
  the rest: still ask step 4 (sources) and show the step 5 plan, and open or copy the sample only
  after their yes.

Then check the connection works (rule 30 in kstack: never assume it does): read a few rows, show the
column names and the date range found, and ask "is this the right data?" If a connector needs a
sign-in, tell them where to do it, then wait. If a file is already attached, read it first and put
what you found (columns, date range, guessed sources and metrics) at the top of your steps 1–4
message as suggestions to confirm.

**Partial answers:** if the user skips or half-answers anything in steps 1–4, don't ask again. Use
your own suggestion and mark it in the plan as "(my pick)" so they can change it at step 5.
Never use "(my pick)" for where to save or how often to refresh: always show those two choices.

## Step 4 — Sources of growth
1. Ask which sources bring growth today. Suggest the usual ones for their industry
   (`references/industries.md`) grouped as **Paid** (search, social, video, app ads…), **Owned**
   (email, push, in-app, SMS/chat apps, CRM), **Organic** (SEO, direct, referral, social posts,
   app store) and **Other** (partners, sales team, offline).
2. Find how the data tells sources apart (a `source`/`channel`/`utm_source` column, campaign names,
   separate files per source). Show the mapping as a short table and ask them to confirm it.
3. Anything that matches no source stays visible as **"Not linked"**. Never hide it or spread it
   over the other sources. Its size is itself a finding: big "Not linked" = tracking gap.
4. Cost: only sources with spend get unit costs (cost per user, per lead…). Ask where spend lives
   if it is in another file or table.

## Step 5 — Show the plan, get a yes
In chat, at most ~15 lines: the metrics (with definitions), the sources, the data source, the time
grain and window (default: monthly, last 6 months; weekly for a young business), which chart
shows what (from `references/chart-guide.md`), and **the version**, as numbered choices.
The four options: "a Claude artifact", "a ChatGPT site", "an Excel / Google Sheets file", "an HTML
file saved on your computer". Show only what the tool can do and number what you show (Claude:
artifact, Excel, HTML; ChatGPT: site, Excel, HTML; any other tool: Excel, HTML). Excel needs Python
or a Sheets connector; the HTML file always works. If they are not sure: the artifact or site when
it is just for them to look at, Excel when they will edit it or share it with a team, the HTML file
when nothing else fits. Add **one line of pushback** if you see a problem
(e.g. "paid is only ~8% of your users, so the total will barely move even if paid doubles").
Add a one-line sketch of the page ("You'll see: 4 tiles, bars by source, a status table").
Then copy these two blocks into the plan word for word, with the real path filled in. They are
required in every plan, even when the user said "use your suggestions":

```
Where should I save it?
1. A growth-dashboard folder on your Desktop: <real full path> (default)
2. Another folder: tell me its full path
How often should the data be refreshed? The page turns red "Out of date" after this time.
1. Every day (default)   2. Every week   3. Every month
```
In kstack, add "3. This project's deliverables folder: <real full path>" to the first block.
- **Real path only.** Find it with a command (e.g. `echo "$HOME/Desktop"`). Never write a placeholder
  (`/Users/<name>/…`) or a guess (`/Users/desktop/…`). If you cannot see the user's computer (web
  chat), write "the growth-dashboard folder on your Desktop" and say you will give files to download.
- Create the folder only after the yes, and repeat the chosen full path in your next message.
Ask what to add or remove. End the message with exactly this line and nothing after it:
`Reply yes to approve the plan.` Then **stop and wait. Build nothing before the user says yes.**

## Step 6 — Pull the numbers
1. Aggregate at the source (SQL `GROUP BY`, a pivot) into one table: `period × segment × source`,
   one column per metric, plus a total row per period and segment computed **from raw data**. Save
   the query or steps in the spec.
2. **People totals.** When the data has one row per source, the same person can appear in more than
   one source, so there is **NO de-duplicated total**. Leave people totals (signups, sellers, buyers,
   users…) **empty** (no value in the total row; the tile shows "—") and add a note: "No total:
   people overlap across sources." **Never sum people across sources.** Only exceptions: the user
   gives a de-duplicated total, or you count distinct people from user-level rows. Money and action
   counts (orders, GMV, spend, leads) do add up. Mark people metrics `"people": true` in the data file.
3. **Self-check:** if a people total equals the exact sum of its per-source values, that is an error.
   Fix it and do not build. (`build_workbook.py` refuses to build it.)

## Step 7 — Checks: send them, wait for the yes
Its own step. **Never in the same message as the built file.**
1. Run these checks and fix anything that fails (in kstack, also run `skills/verify-number/`):
   - **Freshness:** the latest date in the data; the current period is labelled partial.
   - **Parts vs total:** money and action counts across sources add up to the total (± rounding);
     people counts have no total (step 6) or one from raw data.
   - **No summed people:** no people total equals the sum of its sources.
   - **Impossible values:** people with a lead ≤ active people; leads ≥ people with a lead;
     cost ≥ 0; rates between 0 and 100% (**a rate above 100% is a bug**: fix its definition or drop
     the chart).
   - **Unit costs:** a cost per *daily-average* person uses daily cost (cost ÷ days ÷ people);
     a cost per action uses the period total (cost ÷ actions).
   - **Matches the source:** for one period, one source and one metric, compare the dashboard
     number with the raw data (the sum of the file's rows, or a fresh query). They must be equal.
   - **Two raw examples:** look at one normal and one extreme row yourself.
2. Post a short "Checks" message in chat: each check above with pass / fail / not run, the latest
   date found, and what was not checked. Writing the checks only in the spec file does not count.
   The text must match the workbook: an empty people total is "left empty, not summed", never
   "calculated" or "from distinct counts".
3. End the message with exactly this line and nothing after it: `Reply yes to build.` Then **stop and
   wait for the user's yes.** Only then go to step 8.

## Step 8 — Build the dashboard
1. Pick each chart from `references/chart-guide.md`. Default content, in this order: header with a
   one-sentence takeaway → filters (segment, period) → metric tiles with change vs the period before
   → contribution chart (stacked bars) → efficiency chart (lines by source; **only with spend data**)
   → funnel (**only** when the steps are the same people) → **status of each source** → detail table
   → "How to read this" notes. Rules:
   - **Efficiency / cost chart only when spend data exists.** No spend, no efficiency chart: leave
     `efficiency` out of the data file.
   - **Funnel only when every step counts the same people, in the same unit and period.** No mixing
     monthly totals with daily averages, no mixing sources. If unsure, leave the funnel out.
   - **A rate above 100% is a bug.** Don't show it: fix the definition or drop the chart.
   - Don't add charts this skill doesn't define.
2. Write `dashboard-data.json` (format at the top of `assets/dashboard-template.html`), with
   `refreshedAt` = today and `refreshEvery` = the days picked at step 5 (1, 7 or 30). Every caveat
   goes in its `notes`: definitions, what "Not linked" is, partial periods, overlaps and why people
   totals are empty, anything missing. Empty or not-available values show "—", never blank.
3. Build the version the user picked:
   - **Live page in the tool (Claude artifact / ChatGPT site):** use the contents of
     `assets/dashboard-template.html` with the JSON inside its `dashboard-data` block replaced, as
     the artifact or site. If the tool blocks the page's external scripts or fonts (d3, Google
     Fonts) and it renders empty, say so and offer the HTML file. Also save the same page as an
     HTML file in the folder picked at step 5.
   - **HTML file:** copy `assets/dashboard-template.html`, replace the JSON inside its
     `dashboard-data` block, and save it in the folder picked at step 5. Follow `references/ui-spec.md`
     for anything you add by hand.
   - **Spreadsheet:** run `python3 assets/build_workbook.py dashboard-data.json <folder>/growth-dashboard.xlsx`
     (needs Python with `openpyxl`; ask before installing it). No Python but a Google Sheets
     connector: build the tabs by hand as in `references/spreadsheet-spec.md`. Neither: say so and
     offer the live page or the HTML file. For Google Sheets, tell the user: upload the file to Google Drive, then
     open it with Google Sheets.
4. Open it once to check it works (a screenshot if your tool can; for a workbook, recalculate it and
   check the tiles show numbers or "—", not errors); fix what is visibly broken.

## Step 9 — Hand over
Tell the user, in a few lines: the full path of the folder and file (and the artifact or site link),
what the page shows, the 2–3 things the numbers
already say (facts with their source, not advice), what is not covered, and how to refresh
("say 'refresh my growth dashboard'", or automatic when the data is a live connection; in Google
Sheets, the `Data` tab can be fed by a connected source and everything else recalculates, see
`references/spreadsheet-spec.md`). Say: "Open the workbook in Excel or Google Sheets, not a file
previewer; previews can show empty cells until it recalculates." And: "Next time, attach
`growth-dashboard-spec.md` and the new data file, and say refresh" (chat tools don't keep files
between chats). Offer a
daily refresh only if their tool can schedule tasks, and set one up only on their yes (rule 35).

End the hand-over by copying this block word for word, every <…> filled in, then stop and wait:

```
Files in <real full path of the folder>:
- <dashboard file name>, growth-dashboard-spec.md, dashboard-data.json
Is this data up to date? The newest date in it is <asOf>. If newer data exists, say
"refresh my growth dashboard" now.
Refresh due <refreshedAt + refreshEvery>. From that day the page shows a red "Out of date"
banner. When you see it, say "refresh my growth dashboard": I will pull the new data, rerun the
checks and rebuild the <version> in <folder>.
```
In a web chat, the first line reads "Download these files and put them in <folder>:".

In kstack: end with `skills/session-close/`.

## Don'ts
- Don't build before steps 1–4 are answered, the plan is approved and the Checks are approved, and
  don't invent data. Sample data is always labelled. An attached file is not an answer.
- Don't send the Checks together with the built file, or build without sending them.
- Don't choose the save folder or the refresh frequency for the user, and don't invent a path.
- Don't add up people across sources or segments as if they were unique.
- Don't show an efficiency chart without spend, a funnel that mixes units, or a rate above 100%.
- Don't trust an ad platform's own "conversions" as the business result when the user's own data
  has the real outcome; show the platform number only as a hint.
- Don't hide "Not linked", partial periods or missing sources.
- No real company data in anything you publish or share outside the user's own workspace.
