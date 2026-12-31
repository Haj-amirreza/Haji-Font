#!/bin/sh
# Use a dedicated fontbakery venv, because 1.1.0 pins an older FreeType binding.
set -eu
mkdir -p build/bakery
for k in Kadr Rava Pixel Zarb Moj Boresh Pocket Code Proof SignalCode; do
  file=build/bakery/$k
  rm -f "$file.json"
  "${FONTBAKERY:-fontbakery}" check-universal --skip-network -J 3 --json "$file.json" -l FAIL build/readable/Haji${k}Next-*.ttf > "$file.log" 2>&1 || test -s "$file.json"
done
python -c 'from atelier.audit import bakery;bakery()'
