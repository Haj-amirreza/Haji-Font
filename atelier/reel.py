"""Generate shaped SVG paths, then run the independent Manim scene."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont


def write_line(data, text, dest):
    face = TTFont(BytesIO(data))
    font = hb.Font(hb.Face(data))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = "fa"
    hb.shape(font, buf)
    glyphs = face.getGlyphSet()
    paths = []
    x = 0
    for glyph, pos in zip(buf.glyph_infos, buf.glyph_positions):
        assert glyph.codepoint
        pen = SVGPathPen(glyphs)
        glyphs[face.getGlyphName(glyph.codepoint)].draw(pen)
        if pen.getCommands():
            paths.append(
                f'<path fill="#ffffff" transform="translate({x + pos.x_offset} {-pos.y_offset}) scale(1 -1)" d="{pen.getCommands()}"/>'
            )
        x += pos.x_advance
    dest.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg">' + "".join(reversed(paths)) + "</svg>"
    )


if __name__ == "__main__":
    out = Path("build/paths")
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile("docs/desk/Haji-Focus.zip") as z:
        for i, (name, weight, word) in enumerate(
            [
                ("Boresh", "Black", "حاجی برش"),
                ("Rava", "Regular", "روا برای خواندن"),
                ("Kadr", "Bold", "کادر برای رابط"),
                ("Zarb", "Black", "ضرب برای تیتر"),
                ("Pixel", "Bold", "مرحلهٔ اول"),
                ("Boresh", "Black", "حاجی فونت"),
                ("Kadr", "Regular", "پنج قلم فارسی"),
                ("Kadr", "Regular", "از منحنی تا حرف"),
            ]
        ):
            write_line(z.read(f"Haji{name}Focus-{weight}.ttf"), word, out / f"{i}.svg")
