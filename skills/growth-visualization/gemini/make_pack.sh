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

# 2. The skill itself, for Gemini's Customize > Skills > Upload (Agent Skills format: SKILL.md at the
#    top of the zip, references/ and assets/ next to it; no tests, no Gemini extras).
sk="$(mktemp -d)"
trap 'rm -rf "$tmp" "$sk"' EXIT
mkdir -p "$sk/references" "$sk/assets/fonts"
cp "$skill/SKILL.md" "$sk/"
cp "$skill"/references/*.md "$sk/references/"
cp "$skill/assets/quick_chart.py" "$skill/assets/build_workbook.py" "$skill/assets/dashboard-template.html" "$sk/assets/"
cp "$skill"/assets/fonts/* "$sk/assets/fonts/"
rm -f "$here/growth-visualization-skill.zip"
(cd "$sk" && find . -exec env TZ=UTC touch -t 202601010000 {} + && zip -qrX -D "$here/growth-visualization-skill.zip" .)
echo "built $here/growth-visualization-skill.zip"
