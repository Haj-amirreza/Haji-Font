"""Equal-size specimens and before/after advance widths, based on a single master per pair."""

import csv
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

from .audit import shape
from .builder import render_face
from .derivatives import base_face
from .letterforms import OUT, SERIES, WEB


def review():
    page = Image.new("RGB", (1620, 200 * len(SERIES) + 88), "white")
    canvas = ImageDraw.Draw(page)
    label = ImageFont.truetype(str(OUT / "HajiHoosha-Medium.ttf"), 32)
    for x, caption in [(392, "پایه"), (1188, "نسخهٔ جدید")]:
        canvas.text((x, 39), caption, font=label, fill="#183aba", anchor="mm")
    rows = []
    for i, d in enumerate(SERIES):
        w = d.weights[-1] if d.latin not in ("Bogzar", "Ravaq") else d.weights[1]
        master = render_face(d, w) if d.base == "grid" else base_face(d, w)
        original = BytesIO()
        master.save(original)
        before = original.getvalue()
        after = (OUT / d.filename(w)).read_bytes()
        line = d.persian + "   " + d.phrase
        y = 200 * i + 88
        canvas.line((32, y, 1588, y), fill="#d0d5da", width=1)
        for size in range(72, 20, -2):
            pair = [ImageFont.truetype(BytesIO(b), size) for b in (before, after)]
            bounds = [f.getbbox(line, language="fa", direction="rtl") for f in pair]
            if all(c - a < 752 and e - b < 166 for a, b, c, e in bounds):
                break
        for font, (a, b, c, e), x in zip(pair, bounds, (392, 1188), strict=True):
            canvas.text(
                (x - (a + c) / 2, y + 97 - (b + e) / 2),
                line,
                font=font,
                fill="#101620",
                language="fa",
                direction="rtl",
            )
        rows.append(
            [
                d.latin,
                w,
                line,
                size,
                *[round(f.getlength(line, language="fa"), 2) for f in pair],
            ]
        )
        for data in (before, after):
            shape(data, line)
        print(d.latin, size, flush=True)
    with (WEB / "comparison.csv").open("w", newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows(
            [["family", "weight", "sample", "px", "base_px", "new_px"], *rows]
        )
    page.save(WEB / "comparison.png")


if __name__ == "__main__":
    review()
