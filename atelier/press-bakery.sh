#!/bin/sh
# Use a dedicated fontbakery venv, because 1.1.0 pins an older FreeType binding.
set -eu
mkdir -p build/press-bakery
for k in Kadr Rava Pixel Zarb Moj Boresh Pocket Code Proof SignalCode; do
  file=build/press-bakery/$k
  rm -f "$file.json"
  "${FONTBAKERY:-fontbakery}" check-universal --skip-network -J 2 --json "$file.json" -l FAIL build/press/Haji${k}Press-*.ttf > "$file.log" 2>&1 || test -s "$file.json"
done
python -c 'from pathlib import Path; import atelier.audit as audit; audit.REPORT=Path("docs/desk"); audit.bakery(Path("build/press-bakery"))'
