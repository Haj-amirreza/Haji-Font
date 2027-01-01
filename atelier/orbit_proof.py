"""Reproducible shaping, design-unit measurements and Persian contact sheets."""

import csv
import json
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from .audit import AR, EN, FA, shape
from .bundle import pack
from .compass import Compass
from .letterforms import SERIES
from .letterforms import WEB as OLD
from .orbits import NEW, OUT, WEB, edition


def font(data, px):
    return ImageFont.truetype(BytesIO(data), px)


def label(px):
    return ImageFont.truetype(str(OUT / "HajiHooshaV2-Medium.ttf"), px)


def rtl(draw, xy, s, face, ink, anchor="mm"):
    draw.text(xy, s, font=face, fill=ink, anchor=anchor, direction="rtl", language="fa")


def fit(data, s, width, max_size):
    for size in range(max_size, 13, -2):
        f = font(data, size)
        if f.getlength(s, language="fa", direction="rtl") <= width:
            return size
    raise ValueError(s)


def proof():
    rows = []
    designs = set()
    checks = []
    kit = {}
    sizes = []
    for d in (*NEW, *SERIES):
        for small in [False, True] if d in NEW else [False]:
            spec = edition(d, small)
            rows.extend(json.loads((OUT / (spec.latin + ".json")).read_text()))
            with ZipFile(WEB / f"Haji-{spec.latin}.zip") as z:
                assert z.testzip() is None
                for entry in z.namelist():
                    kit[f"{spec.latin}/{entry}"] = z.read(entry)
            for w in d.weights:
                p = OUT / spec.filename(w)
                data = p.read_bytes()
                t = TTFont(p)
                assert t["name"].getDebugName(5) == "Version 0.600"
                designs.add(sha256(t.getTableData("glyf")).digest())
                if d.base == "grid":
                    c = Compass(d, w, small)
                    sizes.append(
                        [
                            spec.latin,
                            w,
                            c.s,
                            c.A,
                            c.H,
                            c.T,
                            c.low,
                            c.gap,
                            c.diameter,
                            c.clear,
                            c.over,
                        ]
                    )
                for text, lang in [
                    (FA, "fa"),
                    (AR, "ar"),
                    (EN, "en"),
                    ("پشتِ بامِ خانهٔ ما، می‌پرسیم ۱۴۰۵", "fa"),
                    (d.phrase, "fa"),
                ]:
                    result = shape(data, text, lang)
                    for px in (18, 32, 72):
                        f = font(data, px)
                        _x0, y0, _x1, y1 = f.getbbox(
                            text,
                            language=lang,
                            anchor="ls",
                            direction="ltr" if lang == "en" else "rtl",
                        )
                        top, bottom = f.getmetrics()
                        if -y0 > top or y1 > bottom:
                            checks.append(
                                [spec.latin, w, px, text, top, bottom, -y0, y1]
                            )
                    assert result
    assert len(rows) == len(designs) == 72
    for name, w, _, _, a, b in rows:
        for fn, digest in ((name, a), (name.replace(".ttf", ".woff2"), b)):
            assert sha256((OUT / fn).read_bytes()).hexdigest() == digest
    for path, header, records in [
        ("proof", "file weight cmap runs ttf_sha256 woff2_sha256", rows),
        (
            "metrics",
            "family weight stem alef eye teeth descent gap dot min_eye_design overshoot",
            sizes,
        ),
        ("bounds", "family weight px text ascent descent top bottom", checks),
    ]:
        with (WEB / (path + ".csv")).open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(records)
        kit[path + ".csv"] = (WEB / (path + ".csv")).read_bytes()
    print(len(rows), "files", len(checks), "out of bounds", flush=True)
    # Same weight, size and words in the two columns. The left column is the archived face.
    page = Image.new("RGB", (1200, 12 * 146 + 90), "#fffdf8")
    draw = ImageDraw.Draw(page)
    for x, title in [(300, "نسخهٔ اول"), (900, "نسخهٔ دوم")]:
        rtl(draw, (x, 40), title, label(32), "#075c50")
    for i, d in enumerate(SERIES):
        w = d.weights[-1 if d.latin not in ("Ravaq", "Bogzar") else 1]
        with ZipFile(OLD / f"Haji-{d.latin}.zip") as z:
            a = z.read(d.filename(w))
        b = (OUT / edition(d).filename(w)).read_bytes()
        text = d.persian + "   " + d.phrase
        px = min(fit(t, text, 535, 62) for t in (a, b))
        y = 88 + i * 146
        draw.line((36, y, 1164, y), fill="#d9dbd3")
        for x, data in [(300, a), (900, b)]:
            rtl(draw, (x, y + 71), text, font(data, px), "#172421")
    page.save(WEB / "versions.png")
    page = Image.new("RGB", (1080, 1320), "#faf8f1")
    draw = ImageDraw.Draw(page)
    for i, d in enumerate(NEW):
        y = i * 440
        color = "#" + d.ink
        draw.rectangle((0, y, 1080, y + 440), fill="#" + d.paper)
        draw.text(
            (55, y + 46),
            f"0{i + 1}    /    HAJI   {d.latin.upper()}",
            font=label(24),
            fill=color,
        )
        rtl(draw, (1020, y + 65), "تیتر    /    ریز", label(22), color, "rm")
        f = font((OUT / d.filename(d.weights[-1])).read_bytes(), 166)
        rtl(draw, (780, y + 218), d.persian, f, color)
        f = font((OUT / d.filename(d.weights[1])).read_bytes(), 56)
        rtl(draw, (263, y + 218), d.phrase, f, color)
        draw.line((55, y + 343, 1025, y + 343), fill=color)
        f = font((OUT / edition(d, True).filename(d.weights[0])).read_bytes(), 27)
        rtl(draw, (1020, y + 389), "پشت پنجره، صبح آرامی آغاز می‌شود.", f, color, "rm")
        rtl(draw, (55, y + 389), "۰۱۲۳۴۵۶۷۸۹", f, color, "lm")
    page.save(WEB / "series.png")
    for name in ("versions.png", "series.png"):
        kit[name] = (WEB / name).read_bytes()
    pack(WEB / "Haji-Orbits.zip", kit)


if __name__ == "__main__":
    proof()
