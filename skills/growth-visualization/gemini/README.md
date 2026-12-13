# growth-visualization in Gemini

Gemini can't load a skill from a GitHub link, and its Python sandbox has **no internet**, so it
can't download `quick_chart.py`. Without the script it draws its own chart and skips the checks
(partial months, axes from 0, rates above 100%). Give Gemini the skill once, as a file.

## Route 1 (best): upload as a Gemini Skill
1. Download `growth-visualization-skill.zip` from this folder. Don't unzip it.
2. In Gemini: **Customize → Skills → Create → Upload**, and pick the zip.
3. In any chat: paste your numbers and say "use growth-visualization to visualize this".

The zip is the skill in the Agent Skills format: `SKILL.md` at the top, `references/` and `assets/`
(the chart script and the Roboto fonts) next to it. Built by `make_pack.sh`.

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
