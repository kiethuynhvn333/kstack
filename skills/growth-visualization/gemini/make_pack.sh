#!/usr/bin/env bash
# Build the two Gemini zips: the skill (Customize > Skills > Upload) and the Gem knowledge pack (fallback).
# Usage: bash skills/growth-visualization/gemini/make_pack.sh
# Rerun after changing quick_chart.py or the references (tests/run_tests.py checks it is current).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
skill="$(dirname "$here")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp "$here/gem-instructions.md" "$tmp/"
cp "$skill/SKILL.md" "$tmp/SKILL.md"
cp "$skill/references/quick-chart.md" "$skill/references/chart-guide.md" "$tmp/"
cp "$skill/assets/quick_chart.py" "$tmp/quick_chart.py.txt"   # .txt: accepted as a knowledge file everywhere
rm -f "$here/growth-viz-gemini.zip"
(cd "$tmp" && TZ=UTC touch -t 202601010000 ./* && zip -qX -D "$here/growth-viz-gemini.zip" ./*)
echo "built $here/growth-viz-gemini.zip"

# 2. The skill itself, for Gemini's Customize > Skills > Upload. Gemini accepts only PDF, CSV, PY, TXT
#    and MD files: no fonts (the script falls back to the system sans), and the dashboard page ships
#    as .html.txt. Gemini app skills can't run scripts either, so the scripts ship as .py.txt. SKILL.md sits at the top, references/ and assets/ next to it.
sk="$(mktemp -d)/growth-visualization"
trap 'rm -rf "$tmp" "$(dirname "$sk")"' EXIT
mkdir -p "$sk/references" "$sk/assets"
cp "$skill/SKILL.md" "$sk/"
cp "$skill"/references/*.md "$sk/references/"
# Gemini app skills can't run bundled scripts: ship them as text the model copies into its Python tool
cp "$skill/assets/quick_chart.py" "$sk/assets/quick_chart.py.txt"
cp "$skill/assets/build_workbook.py" "$sk/assets/build_workbook.py.txt"
cp "$skill/assets/dashboard-template.html" "$sk/assets/dashboard-template.html.txt"
bad="$(find "$sk" -type f ! -name '*.md' ! -name '*.py' ! -name '*.txt' ! -name '*.csv' ! -name '*.pdf')"
test -z "$bad" || { echo "Gemini refuses these file types: $bad" >&2; exit 1; }
rm -f "$here/growth-visualization-skill.zip"
(cd "$sk" && find . -exec env TZ=UTC touch -t 202601010000 {} + && zip -qrX -D "$here/growth-visualization-skill.zip" .)
echo "built $here/growth-visualization-skill.zip (unzip it, then upload the folder)"
