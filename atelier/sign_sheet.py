"""Render live glyphs with RAQM; no reference images are embedded."""

from PIL import Image, ImageDraw, ImageFont

from .letterforms import OUT, SERIES, WEB


def sheet():
    img = Image.new("RGB", (1800, 2640), "#faf9f7")
    draw = ImageDraw.Draw(img)
    for i, d in enumerate(SERIES):
        x = 450 + 900 * (1 - (i // 5 if i < 10 else i - 10))
        y = 220 + 440 * (i % 5 if i < 10 else 5)
        draw.rounded_rectangle(
            (x - 439, y - 209, x + 439, y + 209), 32, fill="#" + d.paper
        )

        def text(value, dy, limit, weight, d=d, x=x, y=y):
            path = OUT / d.filename(weight)
            if not path.exists():
                return
            for size in range(limit, 8, -2):
                font = ImageFont.truetype(str(path), size)
                a, b, c, e = font.getbbox(value, language="fa", direction="rtl")
                if c - a < 775 and e - b < 225:
                    break
            draw.text(
                (x - (a + c) / 2, y + dy - (b + e) / 2),
                value,
                font=font,
                fill="#" + d.ink,
                language="fa",
                direction="rtl",
            )

        text(d.persian, -43, 218, d.weights[0 if d.latin == "Bogzar" else -1])
        text(d.phrase, 130, 62, d.weights[1])
    img.save(WEB / "specimen.png")


def pulse():
    # An editable specimen of the two text roles in the final reference.
    img = Image.new("RGB", (1220, 1360), "white")
    draw = ImageDraw.Draw(img)
    black = "#0b1020"
    blue = "#153eca"

    def put(f, w, size, text, right, y, ink=black):
        font = ImageFont.truetype(str(OUT / f.filename(w)), size)
        a, b, c, e = font.getbbox(text, language="fa", direction="rtl")
        assert c - a <= right - 64, (text, c - a)
        draw.text(
            (right - c, y - (b + e) / 2),
            text,
            font=font,
            fill=ink,
            language="fa",
            direction="rtl",
        )

    nabz, hoosha = SERIES[-2:]
    draw.rounded_rectangle((70, 58, 100, 88), 15, fill=blue)
    draw.line((70, 136, 1150, 136), fill="#d8ddea", width=2)
    put(hoosha, 500, 35, "حاجی نبض   /   حاجی هوشا", 1150, 76, blue)
    put(nabz, 900, 218, "دیگه تو", 1150, 293)
    put(nabz, 900, 218, "پاچت نره!!", 1150, 536)
    put(nabz, 800, 66, "نبض هوش", 1150, 744, blue)
    put(hoosha, 600, 47, "دیتابیس جامع ابزارها، اکانت‌ها و سرویس‌های", 1150, 834)
    put(hoosha, 600, 47, "هوش مصنوعی، ایرانی و بین‌المللی.", 1150, 907)
    put(hoosha, 500, 42, "مقایسهٔ قیمت، بررسی اعتبار فروشنده‌ها،", 1150, 1014, blue)
    put(hoosha, 500, 42, "تجربهٔ کاربران و گزینه‌های رایگان و پولی", 1150, 1085, blue)
    draw.line((70, 1176, 1150, 1176), fill="#d8ddea", width=2)
    put(nabz, 800, 76, "قبل از خرید، بررسی کن!", 1150, 1261)
    img.save(WEB / "pulse.png")


if __name__ == "__main__":
    sheet()
    pulse()
