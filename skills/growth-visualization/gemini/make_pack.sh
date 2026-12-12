#!/usr/bin/env bash
# Build the Gemini pack: the files a Gem needs as knowledge, in one zip.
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
