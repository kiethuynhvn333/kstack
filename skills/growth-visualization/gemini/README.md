# growth-visualization in Gemini

Gemini can't load a skill from a GitHub link, and its Python sandbox has **no internet**, so it
can't download `quick_chart.py`. Without the script it draws its own chart and skips the checks
(partial months, axes from 0, rates above 100%). Give Gemini the skill once, as a file.

## Route 1 (best): upload as a Gemini Skill
1. Download `growth-visualization-skill.zip` from this folder and **unzip it** (double-click).
2. In Gemini: **Customize → Skills → Create → Upload**, click **folder**, and pick the unzipped
   folder (the one with `SKILL.md` directly inside).
3. In any chat: paste your numbers and say "use growth-visualization to visualize this".

Gemini app skills can't run bundled scripts, so the chart script is `assets/quick_chart.py.txt`:
Gemini copies its text into its own Python tool and runs it (the `intact` line proves the copy is exact).
Gemini accepts only PDF, CSV, PY, TXT and MD files, so this build has no font files (charts use
Gemini's system sans; colors, layout, labels and checks are the same) and the dashboard page is
`assets/dashboard-template.html.txt`. `make_pack.sh` refuses to build with any other file type.

## Route 2 (fallback): a Gem
Use this if the Skill upload fails or the skill does not run its script.
1. Download `growth-viz-gemini.zip` and unzip it.
2. **Explore Gems → New Gem**, name `Growth Viz`. Instructions: paste `gem-instructions.md`.
   Knowledge: upload `quick_chart.py.txt`, `quick-chart.md`, `chart-guide.md`, `SKILL.md`.

## How to know it used the skill
The code output ends with `SCRIPT quick_chart v0.7.0 intact`. `CHANGED`, or no such line, means
Gemini retyped or skipped the script: say "run assets/quick_chart.py from the skill exactly and redraw".

Maintainers: after changing `assets/quick_chart.py` run `python3 assets/quick_chart.py --stamp`,
then `bash gemini/make_pack.sh`. `tests/run_tests.py` fails if either step was skipped.
