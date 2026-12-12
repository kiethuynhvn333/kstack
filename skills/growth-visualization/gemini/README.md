# growth-visualization in Gemini

Gemini can't load a skill from a GitHub link, and its Python sandbox has **no internet**, so it
can't download `quick_chart.py` either. Without the script it draws its own chart and skips the
checks (partial months, axes from 0, rates above 100%). The fix: give Gemini the files once, in a Gem.

## Set up once (about 3 minutes)
1. Download `growth-viz-gemini.zip` from this folder and unzip it.
2. In Gemini: **Explore Gems → New Gem**. Name: `Growth Viz`.
3. **Instructions:** paste the whole text of `gem-instructions.md`.
4. **Knowledge:** upload `quick_chart.py.txt`, `quick-chart.md`, `chart-guide.md`, `SKILL.md`.
5. Save.

## Use
Open the Growth Viz Gem, paste your numbers, say "visualize this" (or "combo chart", "line"…).

**How to know it used the skill:** the code output ends with `SCRIPT quick_chart v0.7.0 intact`.
If you see `CHANGED`, or no such line, Gemini retyped or skipped the script. Say "load
quick_chart.py again exactly and redraw".

## Other routes (less reliable, untested)
- **Attach the files in a normal chat**: attach `quick_chart.py.txt` + `quick-chart.md`, then
  "use growth-visualization: <numbers>". Has to be redone in every chat.
- **Import code (GitHub link)**: Gemini reads the repo as text, but must still write the 1,000-line
  script into its sandbox itself. Check for the `intact` line.

Fonts: the sandbox has no Roboto, so Gemini's charts use its default sans (Arial or DejaVu). Colors,
layout, labels and checks are the same.

Maintainers: after changing `assets/quick_chart.py` run `python3 assets/quick_chart.py --stamp`,
then `bash gemini/make_pack.sh`. `tests/run_tests.py` fails if either step was skipped.
