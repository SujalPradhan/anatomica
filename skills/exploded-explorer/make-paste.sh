#!/bin/sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/PASTE.md"
{
  awk 'f>=2{print} /^---$/{f++}' "$HERE/SKILL.md"
  printf '\n## template.html\n\n```html\n'
  cat "$HERE/template.html"
  printf '```\n'
} > "$OUT"
echo "wrote $OUT ($(wc -c < "$OUT") bytes)"
