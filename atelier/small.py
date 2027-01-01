"""Measure grayscale raster difference on common cells, not a human preference score."""

import csv
from io import BytesIO
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFont

from .press import OUT

PAIRS = [("۰", "."), ("۷", "۸"), ("٠", "."), ("٧", "٨"), ("0", "O"), ("1", "I")]


def mask(face, text):
    cell = Image.new("L", (80, 84))
    ImageDraw.Draw(cell).text((40, 51), text, font=face, anchor="ms", fill=255)
    return cell


def pixel_differences():
    count = 0
    with (
        ZipFile(OUT / "Haji-Focus.zip") as archive,
        (OUT / "small.csv").open("w", newline="") as csvfile,
    ):
        writer = csv.writer(csvfile, lineterminator="\n")
        writer.writerow(
            [
                "file",
                "px",
                "zero_dot_fa",
                "seven_eight_fa",
                "zero_dot_ar",
                "seven_eight_ar",
                "zero_O",
                "one_I",
            ]
        )
        for name in sorted(archive.namelist()):
            if not name.endswith(".ttf"):
                continue
            for px in [12, 14, 16, 20, 32]:
                face = ImageFont.truetype(BytesIO(archive.read(name)), px)
                data = []
                for l, r in PAIRS:
                    x = mask(face, l)
                    y = mask(face, r)
                    assert x.getbbox() and y.getbbox()
                    h = ImageChops.difference(x, y).histogram()
                    diff = sum(i * v for i, v in enumerate(h)) / 255
                    data.append(round(diff, 2))
                    count += 1
                assert all(d > 0 for d in data[:4]), (name, px, data)
                writer.writerow([name, px, *data])
    print(count, "raster comparisons")


if __name__ == "__main__":
    pixel_differences()
