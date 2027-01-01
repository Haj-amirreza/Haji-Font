#!/bin/sh
set -eu
mkdir -p build/focus-bakery
for k in Boresh Rava Kadr Zarb Pixel; do
  file=build/focus-bakery/$k
  rm -f "$file.json"
  "${FONTBAKERY:-fontbakery}" check-universal --skip-network -J 2 --json "$file.json" -l FAIL build/focus/Haji${k}Focus-*.ttf > "$file.log" 2>&1 || test -s "$file.json"
done
python -c 'from pathlib import Path; from atelier.audit import bakery; bakery(Path("build/focus-bakery"), 5, Path("docs/desk/focus-bakery.json"))'
