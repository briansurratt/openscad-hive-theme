#!/bin/sh
# Render every catalogue part to out/<part>.stl.
# Usage: tools/render_all.sh [part ...]   (default: all parts in catalogue.scad PARTS)
# Plain POSIX sh so it runs on macOS (bash 3.2, BSD grep/sed) as well as Linux.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OPENSCAD="${OPENSCAD:-openscad}"
cd "$ROOT"
[ -f local.scad ] || echo "// local overrides (git-ignored)" > local.scad
mkdir -p out
if [ "$#" -eq 0 ]; then
  # shellcheck disable=SC2046  # word-splitting the part names is intended
  set -- $(sed -n 's/^PARTS[[:space:]]*=[[:space:]]*\[\([^]]*\)\].*/\1/p' catalogue.scad | tr ',"' '  ')
  [ "$#" -gt 0 ] || { echo "no PARTS list found in catalogue.scad" >&2; exit 1; }
fi
for p in "$@"; do
  start=$(date +%s)
  if ! "$OPENSCAD" -o "out/$p.stl" -D "part=\"$p\"" catalogue.scad 2> "out/$p.log"; then
    cat "out/$p.log" >&2
    echo "FAILED to render $p (log: out/$p.log)" >&2
    exit 1
  fi
  echo "rendered $p in $(( $(date +%s) - start ))s -> out/$p.stl"
done
