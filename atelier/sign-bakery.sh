#!/bin/sh
set -eu
mkdir -p build/sign-bakery
for k in IranBlock Paeiz Bogzar Kourosh Sazgar Pooya Ravaq Bazar Meraj Mahan Maze Nabz Hoosha Markup; do
 file=build/sign-bakery/$k
 rm -f "$file.json"
 fontbakery check-universal --skip-network -J 2 --json "$file.json" -l FAIL build/letterforms/Haji${k}-*.ttf > "$file.log" 2>&1 || test -s "$file.json"
done
python -c 'from pathlib import Path; from atelier.audit import bakery; bakery(Path("build/sign-bakery"), 14, Path("docs/letterforms/bakery.json"))'
