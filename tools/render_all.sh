#!/usr/bin/env bash
# Render every catalogue part to out/<part>.stl.
# Usage: tools/render_all.sh [part ...]   (default: all parts in catalogue.scad PARTS)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OPENSCAD="${OPENSCAD:-openscad}"
cd "$ROOT"
[ -f local.scad ] || echo "// local overrides (git-ignored)" > local.scad
mkdir -p out
if [ "$#" -gt 0 ]; then
  parts=("$@")
else
  mapfile -t parts < <(grep -oP '^PARTS\s*=\s*\[\K[^\]]+' catalogue.scad | tr ',' '\n' | tr -d ' "')
fi
for p in "${parts[@]}"; do
  start=$(date +%s)
  "$OPENSCAD" -o "out/$p.stl" -D "part=\"$p\"" catalogue.scad 2> "out/$p.log"
  echo "rendered $p in $(( $(date +%s) - start ))s -> out/$p.stl"
done
