#!/usr/bin/env bash
# Render the PNG views listed in tools/previews.txt to out/previews/<name>.png.
# "head" views render from this checkout; "base" views render from BASE_DIR (a
# checkout of the base branch, for before images) and are skipped if it is unset.
# Needs a display: run under xvfb-run on headless machines.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OPENSCAD="${OPENSCAD:-openscad}"
OUTDIR="$ROOT/out/previews"
mkdir -p "$OUTDIR"
trim() { sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' <<< "$1"; }
status=0
while IFS='|' read -r name src file defs cam extra; do
  name=$(trim "$name"); src=$(trim "$src"); file=$(trim "$file"); cam=$(trim "$cam")
  dir="$ROOT"
  if [ "$src" = base ]; then
    if [ -z "${BASE_DIR:-}" ]; then echo "skip $name (no BASE_DIR)"; continue; fi
    dir="$BASE_DIR"
  fi
  [ -f "$dir/local.scad" ] || echo "// local overrides" > "$dir/local.scad"
  args=()
  IFS=';' read -ra ds <<< "$defs"
  for d in "${ds[@]}"; do d=$(trim "$d"); [ -n "$d" ] && args+=(-D "$d"); done
  # shellcheck disable=SC2086
  if (cd "$dir" && "$OPENSCAD" -o "$OUTDIR/$name.png" --imgsize=1600,1200 \
        --camera="$cam" $extra "${args[@]}" "$file" 2> "$OUTDIR/$name.log"); then
    echo "rendered $name"
  else
    echo "FAILED $name"; cat "$OUTDIR/$name.log"; status=1
  fi
done < <(grep -v '^[[:space:]]*#' "$ROOT/tools/previews.txt" | grep -v '^[[:space:]]*$')
exit $status
