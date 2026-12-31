"""Rebuild a three-game edition of Gokhan Kurt's MIT GameFont, pinned and verified."""

from hashlib import sha256
from pathlib import Path
from subprocess import run
from urllib.request import urlopen
from zipfile import ZipFile
import sys
import shutil
from fontTools.ttLib import TTFont
from .builder import EPOCH

PIN = "7a60b9d88139799cf4772361124c05fad75d4306"
URL = "https://codeload.github.com/gkurt/gamefont/zip/" + PIN
DIGEST = "79a253f3172f14982c1d8eeb65831ed8a4dd87c439d378f35a8efca9b1472ddc"
TARGET = Path("build/arcade")


def main():
    archive = Path(".cache/gamefont/base.zip")
    archive.parent.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        with urlopen(URL, timeout=30) as resp:
            archive.write_bytes(resp.read())
    if sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError(archive)
    with ZipFile(archive) as z:
        z.extractall(archive.parent)
    folder = archive.parent / ("gamefont-" + PIN)
    src = folder / "build.py"
    s = src.read_text()
    for part in ("dino_font", "blocks_font"):
        for pattern in [
            f"import {part}\n",
            f"{part}.WORDS + ",
            f"    {part}.features(out, lookup)\n",
            f"{part}.positions(), ",
            f"{part}, ",
            f", {part}]",
        ]:
            s = s.replace(pattern, "]" if pattern.endswith("]") else "")
    src.write_text(s)
    menu = folder / "menu_font.py"
    s = menu.read_text().replace(
        '("snake", "sokoban", "blocks", "guess", "dino")', '("snake", "sokoban", "guess")'
    )
    menu.write_text(s)
    run([sys.executable, "build.py"], cwd=folder, check=True)
    TARGET.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(folder / "LICENSE", TARGET / "GameFont-MIT.txt")
    for ext in ["ttf", "woff2"]:
        t = TTFont(folder / "dist" / ("GameFont." + ext), recalcTimestamp=False)
        t["head"].created = t["head"].modified = EPOCH
        for key, value in {
            0: "Copyright 2026 Gokhan Kurt. Haji edition under MIT.",
            1: "Haji Arcade",
            3: "HajiArcade-1.6",
            4: "Haji Arcade",
            6: "HajiArcade-Regular",
            13: "MIT. See GameFont-MIT.txt.",
        }.items():
            for n in t["name"].names:
                if n.nameID == key:
                    n.string = value.encode(n.getEncoding())
            t["name"].setName(value, key, 3, 1, 0x409)
        t.save(TARGET / ("HajiArcade." + ext))


if __name__ == "__main__":
    main()
