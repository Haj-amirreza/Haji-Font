"""Render strings at the target size with Pillow RAQM. No platform font fallback."""

import json
from PIL import Image, ImageDraw, ImageFont, features
from .audit import REPORT, PRO, OLD, BASE


def render():
    if not features.check("raqm"):
        raise RuntimeError("The specimen needs Pillow with RAQM")
    sheet = Image.new("RGB", (1250, 1410), "#0c0c10")
    draw = ImageDraw.Draw(sheet)
    ui = OLD / "HajiKadrUI-Regular.ttf"
    title = ImageFont.truetype(ui, 26)
    label = ImageFont.truetype(ui, 18)
    for x, name in [(600, "نسخهٔ پیشین  •  ۰٫۲۰۰"), (1210, "نسخهٔ تازه  •  ۰٫۳۰۰")]:
        draw.text((x, 43), name, font=title, anchor="rm", fill="white", direction="rtl")
    for row, f in enumerate(json.loads((PRO / "catalog.json").read_text())[:8]):
        original = next(d for d in BASE if d["id"] == f["origin"])
        display = f["id"] in ["Zarb", "Moj", "Boresh"]
        w = "900" if display else "400"
        y = 82 + row * 165
        for offset, entry, root in [(0, original, OLD), (610, f, PRO)]:
            x = 600 + offset
            draw.rounded_rectangle((x - 570, y, x + 10, y + 154), 13, fill="#f7f6f2")
            name = entry["label"].split(" · ")[0] + "  /  " + w
            draw.text(
                (x - 7, y + 20),
                name,
                font=label,
                anchor="rm",
                fill="#5d2ab1",
                direction="rtl",
            )
            face = ImageFont.truetype(root / entry["files"][w], 25 if display else 16)
            for i, (lang, s) in enumerate(
                [
                    ("fa", "پنج‌شنبه، پژوهشگر کوچک می‌رود. ۰. ۷۸ ۱۴۰۵"),
                    ("ar", "اللُّغَةُ العَرَبِيَّةُ، فِي بَيْتِي ٠١٢٣٤٥٦٧٨٩؟"),
                    ("en", "Editor 0O 1lI AV To 0123456789"),
                ]
            ):
                direction = "ltr" if lang == "en" else "rtl"
                draw.text(
                    (x - 7, y + 54 + i * 39),
                    s,
                    font=face,
                    anchor="rm",
                    fill="#101015",
                    language=lang,
                    direction=direction,
                )
    sheet.save(REPORT / "before-after.png")


if __name__ == "__main__":
    render()
