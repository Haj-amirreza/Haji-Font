"""Generate a labeled before/after specimen from the actual shipped files using RAQM."""

from io import BytesIO
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont, features

from .focus import FIVE
from .press import OUT


def render():
    assert features.check("raqm")
    with (
        ZipFile(OUT / "Haji-Press.zip") as pre,
        ZipFile(OUT / "Haji-Focus.zip") as post,
    ):

        def font(z, name, size):
            return ImageFont.truetype(BytesIO(z.read(name)), size)

        ui = font(post, "HajiKadrFocus-Bold.ttf", 23)
        label = font(post, "HajiKadrFocus-Regular.ttf", 19)
        img = Image.new("RGB", (1490, 1440), "#10121a")
        d = ImageDraw.Draw(img)
        for x, t in ((716, "پیشین  /  ۰٫۳۱۰"), (1450, "پنج انتخاب حاجی  /  ۰٫۴۰۰")):
            d.text((x, 40), t, font=ui, anchor="rm", fill="white")
        samples = [
            ("برش", "همین حالا ببین!", "Black", "Barlow Condensed", "#cdc8ff"),
            ("روا", "پنج‌شنبه برای دیدن دریا می‌رویم.", "Regular", "Lora", "#eee4ce"),
            ("کادر", "پیام شما با موفقیت ثبت شد.", "Medium", "Inter", "#d2eefc"),
            ("ضرب", "یک شهر، هزار صدا", "ExtraBold", "Archivo", "#ffbd97"),
            ("پیکسل", "مرحلهٔ بعدی بازی", "Bold", "Oxanium", "#c7fcaa"),
        ]
        for i, k in enumerate(FIVE):
            title, sample, weight, companion, color = samples[i]
            small = i in (1, 2, 4)
            for x, z, edition in [(20, pre, "Press"), (754, post, "Focus")]:
                top = 78 + i * 272
                name = "Haji" + k + edition + "-" + weight + ".ttf"
                d.rounded_rectangle((x, top, x + 715, top + 256), 20, fill=color)
                d.text(
                    (x + 685, top + 30),
                    str(i + 1) + "   /   " + title,
                    font=ui,
                    anchor="rm",
                    fill="#151324",
                )
                d.text(
                    (x + 27, top + 30),
                    weight + ("   +   " + companion if z == post else ""),
                    font=label,
                    anchor="lm",
                    fill="#151324",
                    direction="ltr",
                )
                for y, text, lang, sz in [
                    (91, sample, "fa", 34 if small else 49),
                    (
                        155,
                        "گچ‌پژوهی  •  پ چ ژ گ ک ی  •  ۰. ۷۸  •  مَرْحَبًا ٠٧٨",
                        "fa",
                        21 if small else 27,
                    ),
                    (
                        211,
                        "AV Club  /  Episode 07:08  /  0O 1lI",
                        "en",
                        25 if small else 30,
                    ),
                ]:
                    f = font(z, name, sz)
                    assert d.textlength(text, font=f) < 675, (name, text)
                    d.text(
                        (x + 685, top + y),
                        text,
                        font=f,
                        anchor="rm",
                        fill="#111426",
                        language=lang,
                    )
        img.save(OUT / "focus.png")


if __name__ == "__main__":
    render()
