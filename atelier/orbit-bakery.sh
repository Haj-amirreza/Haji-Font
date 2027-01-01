#!/bin/sh
set -eu
mkdir -p build/orbit-bakery
for k in Parseh Mahoor Taq ParsehSmall MahoorSmall TaqSmall IranBlockV2 PaeizV2 KouroshV2 SazgarV2 PooyaV2 BazarV2 MerajV2 MahanV2 BogzarV2 HooshaV2 NabzV2 RavaqV2; do
    file=build/orbit-bakery/$k
    rm -f "$file.json"
    fontbakery check-universal --skip-network -J 3 --json "$file.json" -l FAIL build/orbits/Haji${k}-*.ttf > "$file.log" 2>&1 || test -s "$file.json"
done
python -c 'from pathlib import Path; from atelier.audit import bakery; bakery(Path("build/orbit-bakery"), 18, Path("docs/orbits/bakery.json"))'
