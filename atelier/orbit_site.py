"""Produce exact outline construction diagrams and a compact offline version picker."""

import json
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from .compass import Compass
from .construction import plan
from .letterforms import SERIES
from .letterforms import WEB as OLD
from .orbits import EDITS, NEW, WEB, edition


def details(d):
    cut = edition(d)
    secondary = edition(d, True) if d in NEW else d
    info = {
        "id": d.latin,
        "name": d.persian,
        "tag": d.use,
        "sample": d.phrase,
        "note": {
            "Nabz": "تیتر فشرده با نقطه‌های پخ‌خورده، هِ قطره‌ای و علامت تعجب قیفی",
            "Hoosha": "نقطه‌های گرد برای توضیح کوتاه و عنوان فرعی",
            "Bogzar": "نسخ با ک و گ کشیده و نقطه‌های بذری برای سطرهای کوتاه",
            "Ravaq": "نستعلیق با لوزی کوتاه برای چیدمان چندسطری",
        }.get(d.latin, d.design),
        "ink": d.ink,
        "paper": d.paper,
        "kit": cut.latin,
        "otherKit": secondary.latin,
        "optical": d in NEW,
        "change": EDITS[d.latin][-1]
        if d.latin in EDITS
        else (
            "در نسخهٔ ریز، فضای داخل حروف و فاصلهٔ کناره‌ها بیشتر و نقطه‌ها درشت‌ترند."
            if d in NEW
            else "در نسخهٔ دوم نسبت ارتفاع حروف به ضخامت، فاصلهٔ آزاد کنار الف و فضای داخل چشم‌ها بازتنظیم شده است."
        ),
    }
    if d in NEW:
        geometry = {}
        with ZipFile(WEB / f"Haji-{d.latin}.zip") as archive:
            for w in d.weights:
                t = TTFont(BytesIO(archive.read(d.filename(w))))
                gs = t.getGlyphSet()
                pen = SVGPathPen(gs)
                gs[t.getBestCmap()[ord("و")]].draw(pen)
                c = Compass(d, w)
                # The optical overshoot extends past the x origin. Read the
                # centre back from the installed outline, including bearings.
                glyph = t["glyf"][t.getBestCmap()[ord("و")]]
                center = (glyph.xMin + glyph.xMax) / 2
                geo = {
                    "path": pen.getCommands(),
                    "x": round(center, 2),
                    "y": c.H / 2,
                    "stem": c.s,
                    "alef": c.A,
                    "dot": c.diameter,
                    "over": c.over,
                }
                if d.latin == "Mahoor":
                    r = c.H / 2 + c.over
                    geo["radii"] = [r, round(max(c.clear / 2, r - 0.985 * c.s), 2)]
                geometry[w] = geo
        info["geometry"] = geometry
    with ZipFile(WEB / f"Haji-{cut.latin}.zip") as archive:
        info["plans"] = {w: plan(archive.read(cut.filename(w)), d.persian) for w in d.weights}
    return info


def main():
    data = []
    css = []
    notes = {}
    for d in (*NEW, *SERIES):
        row = details(d)
        for field, variant in [
            ("files", edition(d)),
            ("other", edition(d, True) if d in NEW else d),
        ]:
            folder = OLD if variant == d and d not in NEW else WEB
            with ZipFile(folder / f"Haji-{variant.latin}.zip") as z:
                notes[z.read("OFL.txt").decode()] = None
                row[field] = {}
                for w in d.weights:
                    ident = variant.latin + str(w)
                    code = b64encode(
                        z.read(variant.filename(w).replace(".ttf", ".woff2"))
                    ).decode()
                    css.append(
                        f"@font-face{{font-family:{ident};src:url(data:font/woff2;base64,{code})}}"
                    )
                    row[field][w] = ident
        data.append(row)
    src = Path("studio/pen")
    html = (
        (src / "orbits.html")
        .read_text()
        .replace("{{STYLE}}", (src / "orbit.css").read_text() + chr(10).join(css))
        .replace("{{CODE}}", (src / "orbit.js").read_text())
        .replace("{{DATA}}", json.dumps(data, ensure_ascii=False))
    )
    html = html.replace(
        "{{LICENSE}}",
        escape("\n".join(line.rstrip() for line in "\n\n".join(notes).splitlines())),
    )
    (WEB / "Haji-Orbits.html").write_text(html)


if __name__ == "__main__":
    main()
