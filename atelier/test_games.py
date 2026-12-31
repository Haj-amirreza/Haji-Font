"""Replay the source project's Python games against actual HarfBuzz frames."""

from .arcade import PIN, TARGET
import sys
import uharfbuzz as hb

sys.path.insert(0, ".cache/gamefont/gamefont-" + PIN)
import test_font as upstream


def main():
    upstream.FONT = hb.Font(hb.Face((TARGET / "HajiArcade.ttf").read_bytes()))
    upstream.NAMES = [upstream.FONT.glyph_to_string(g) for g in range(upstream.FONT.face.glyph_count)]
    for game in ["snake", "sokoban", "guess"]:
        for seed in range(20):
            upstream.run((game, seed))
        print(game, "20 seeds passed", flush=True)


if __name__ == "__main__":
    main()
