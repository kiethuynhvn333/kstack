#!/usr/bin/env bash
# Build concise-skill.zip: the one file users download and plug into their AI tool.
# Usage: bash skills/concise/make_zip.sh      (rerun after editing SKILL.md)
# The zip holds one folder, concise/, with SKILL.md inside. Only .md files, so every tool accepts it.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"

# Checks: SKILL.md has the two required fields; the fallback text fits ChatGPT's 1,500-character box.
grep -q '^name: concise$' "$here/SKILL.md" || { echo "SKILL.md: missing 'name: concise'" >&2; exit 1; }
grep -q '^description: ' "$here/SKILL.md" || { echo "SKILL.md: missing description" >&2; exit 1; }
n="$(wc -c < "$here/custom-instructions.txt" | tr -d ' ')"
test "$n" -le 1500 || { echo "custom-instructions.txt is $n characters (limit 1500)" >&2; exit 1; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/concise"
cp "$here/SKILL.md" "$tmp/concise/"
rm -f "$here/concise-skill.zip"
(cd "$tmp" && find . -exec env TZ=UTC touch -t 202601010000 {} + && zip -qrX -D "$here/concise-skill.zip" concise)
echo "built $here/concise-skill.zip (fallback text: $n characters)"
